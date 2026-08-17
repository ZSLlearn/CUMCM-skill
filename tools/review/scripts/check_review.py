#!/usr/bin/env python3
"""
CUMCM 阶段门禁自动检查脚本（可验证检查）

在 建模分析 → 代码实现 → 论文撰写 的阶段切换时，对被审产物做客观、
可验证的检查，输出 [PASS]/[WARN]/[FAIL] 报告，供独立审查 agent 与
指导教师汇总使用。任何 [FAIL] 项都必须在进入下一阶段前处理。

用法:
    python check_review.py --stage modeling    --project <项目目录>
    python check_review.py --stage programming --project <项目目录> [--rerun]
    python check_review.py --stage paper       --project <项目目录> [--json]

退出码:
    0 = 无 FAIL（WARN 可忽略，但审查 agent 需人工核验）
    1 = 存在 FAIL，不能进入下一阶段
"""

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 题型 → 推荐算法 映射（与 assets/README.md 的"按题型查找"表保持一致）
# ⚠️ 修改 assets/README.md 后必须同步更新本表，并在 PR 说明中提示。
# ---------------------------------------------------------------------------
TYPE_MODEL_MAP = {
    "资源分配": ["线性规划", "整数规划"],
    "路径规划": ["最短路径", "Dijkstra", "Floyd", "TSP"],
    "方案选优": ["AHP", "层次分析法", "TOPSIS", "熵权法", "DEA", "数据包络", "VIKOR"],
    "时间预测": ["灰色预测", "GM(1,1)", "ARIMA", "SARIMA", "Prophet", "LSTM", "指数平滑", "组合预测"],
    "数据聚类": ["K-Means", "K-means", "层次聚类", "DBSCAN", "PCA", "主成分分析"],
    "关联分析": ["关联规则", "Apriori", "FP-Growth"],
    "定价决策": ["价格弹性", "需求价格弹性", "NSGA-II", "非线性规划"],
    "系统仿真": ["蒙特卡洛", "元胞自动机"],
    "风险评估": ["蒙特卡洛", "AHP", "层次分析法"],
    "效率评价": ["DEA", "数据包络"],
    "异常检测": ["孤立森林"],
    "机器学习分类": ["随机森林", "AdaBoost", "SVM"],
}

# 常见模型/算法关键词（中英文），用于从文档中识别"所选模型"
MODEL_KEYWORDS = [
    "线性规划", "整数规划", "0-1规划", "非线性规划", "动态规划",
    "最短路径", "Dijkstra", "Floyd", "TSP",
    "遗传算法", "模拟退火", "贪心算法", "蒙特卡洛", "元胞自动机",
    "AHP", "层次分析法", "TOPSIS", "VIKOR", "熵权法", "DEA", "数据包络",
    "灰色预测", "GM(1,1)", "ARIMA", "SARIMA", "Prophet", "LSTM",
    "指数平滑", "回归", "价格弹性", "需求价格弹性", "组合预测",
    "关联规则", "Apriori", "FP-Growth", "特征工程",
    "K-Means", "K-means", "层次聚类", "DBSCAN", "PCA", "主成分分析",
    "随机森林", "AdaBoost", "SVM", "BP神经网络", "孤立森林",
    "NSGA-II", "多目标优化", "马尔可夫", "排队论", "图论", "最大流", "最小费用流",
]

# 题目分析报告的必需章节（对应 建模手说明.md 的模板）
REPORT_SECTIONS = [
    "一、问题分析", "1.3 问题类型",
    "二、模型选择", "2.1 模型选择依据", "2.2 所选模型介绍",
    "2.3 参考文献信息", "2.4 模型适用性分析",
    "三、算法设计", "四、数据要求", "4.2 数据预处理", "五、实现要求",
]

# 术语表格的必需章节
TERM_SECTIONS = [
    "一、核心概念术语", "二、数学符号术语", "三、模型相关术语",
    "四、算法相关术语", "五、评价指标术语",
]

# 脚本位于 tools/review/scripts/，仓库根在其三级父目录
REPO_ROOT = Path(__file__).resolve().parents[3]
ASSETS_DIR = REPO_ROOT / "assets"

VALID_CHARS = re.compile(r"[一-鿿]")


class CheckReport:
    """收集检查项，统一输出。"""

    def __init__(self):
        self.items = []  # (level, message)
        self.fail_count = 0

    def add(self, level, msg):
        self.items.append((level, msg))
        if level == "FAIL":
            self.fail_count += 1

    def emit(self, as_json):
        if as_json:
            print(json.dumps({
                "fail_count": self.fail_count,
                "items": [{"level": l, "message": m} for l, m in self.items],
            }, ensure_ascii=False, indent=2))
        else:
            for level, msg in self.items:
                print(f"[{level}] {msg}")
            print(f"\n== 结果：{self.fail_count} 项 FAIL ==")
        sys.exit(1 if self.fail_count else 0)


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------

def read_text(path):
    """按 utf-8 / utf-8-sig / gbk 顺序尝试读取文本。"""
    for enc in ("utf-8", "utf-8-sig", "gbk"):
        try:
            return Path(path).read_text(encoding=enc)
        except (UnicodeDecodeError, LookupError):
            continue
        except OSError:
            return ""
    return ""


def find_section(text, heading):
    """返回 heading 之后的内容，到下一个同级或更高级标题为止。

    标题层级判定：与目标同层级(#的数量<=目标层级)即结束，
    这样能包含目标的全部子节。找不到返回 ''。
    """
    lines = text.splitlines()
    out, active, active_level = [], False, None
    for line in lines:
        m = re.match(r"^\s*(#{1,6})\s+(.*)$", line)
        if m:
            level, h = len(m.group(1)), m.group(2).strip()
            if not active and heading in h:
                active, active_level = True, level
                continue
            if active and level <= active_level:
                break
        if active:
            out.append(line)
    return "\n".join(out)


def read_csv_rows(path, delim=None):
    """解析 csv/txt，返回 (header, body_rows)；失败返回 (None, None)。"""
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return None, None
    text = None
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if text is None:
        return None, None
    if delim is None:
        sample = text[:4096]
        delim = "," if "," in sample else ("\t" if "\t" in sample else None)
    if delim is None:
        return None, None
    rows = list(csv.reader(text.splitlines(), delimiter=delim))
    if not rows:
        return None, None
    return rows[0], rows[1:]


# ---------------------------------------------------------------------------
# 数据有效性
# ---------------------------------------------------------------------------

def check_data_files(report, project):
    """扫描 data/：可解析性、行数列数、缺失值、重复行、空列。"""
    data_dir = project / "data"
    if not data_dir.exists():
        report.add("WARN", "未找到 data/ 目录（若题目无附件数据可忽略）")
        return
    files = [f for f in sorted(data_dir.iterdir())
             if f.is_file() and f.suffix.lower() in (".csv", ".txt", ".xlsx", ".xls")]
    if not files:
        report.add("WARN", "data/ 目录为空（若题目无附件数据可忽略）")
        return
    for f in files:
        if f.suffix.lower() in (".xlsx", ".xls"):
            try:
                import openpyxl
            except ImportError:
                report.add("WARN", f"{f.name}：openpyxl 未安装，仅确认文件存在，跳过详细解析")
                continue
            try:
                wb = openpyxl.load_workbook(f, read_only=True)
                ws = wb.active
                nrows = sum(1 for _ in ws.iter_rows())
                ncols = ws.max_column
                report.add("PASS", f"数据文件 {f.name} 可解析（{nrows} 行 × {ncols} 列）")
                wb.close()
            except Exception as e:
                report.add("FAIL", f"数据文件 {f.name} 无法解析：{e}")
            continue
        header, body = read_csv_rows(f)
        if header is None:
            report.add("FAIL", f"数据文件 {f.name} 无法解析（编码或分隔符无法识别）")
            continue
        if len(body) < 1:
            report.add("WARN", f"数据文件 {f.name} 无数据行（疑似空数据）")
            continue
        ncol = len(header)
        missing = sum(1 for r in body for c in r if c.strip() == "")
        dup = len(body) - len({tuple(r) for r in body})
        empty_cols = [header[i] for i in range(ncol)
                      if all((i >= len(r) or r[i].strip() == "") for r in body)]
        report.add("PASS", f"数据文件 {f.name}：{len(body)} 行 × {ncol} 列")
        if missing:
            report.add("WARN", f"数据文件 {f.name}：缺失值 {missing} 个（题目数据可允许缺失，须在数据预处理中交代）")
        if dup:
            report.add("WARN", f"数据文件 {f.name}：完全重复行 {dup} 行")
        if empty_cols:
            report.add("WARN", f"数据文件 {f.name}：空列 {empty_cols}")


# ---------------------------------------------------------------------------
# 模型选型合理性
# ---------------------------------------------------------------------------

def check_model_selection(report, project):
    """识别所选模型 → 与题型推荐算法交叉核验 → 资源库存在性 → 适用性分析。"""
    report_path = project / "题目分析报告.md"
    text = read_text(report_path)
    sec_model = find_section(text, "二、模型选择") or text
    chosen = sorted({kw for kw in MODEL_KEYWORDS if kw in sec_model})
    if not chosen:
        report.add("FAIL", "模型选择区未能识别到任何已知模型/算法关键词——所选模型不明确，请写明具体模型")
        return
    report.add("PASS", f"识别到所选模型/算法：{'、'.join(chosen)}")

    # 1) 模型 ↔ 题型 交叉核验
    type_text = find_section(text, "1.3 问题类型")
    matched_types = [t for t in TYPE_MODEL_MAP if t in type_text]
    if not matched_types:
        report.add("WARN", "1.3 问题类型未映射到资源库题型分类，跳过模型-题型交叉核验（请确认问题类型已写明）")
    else:
        rec = set()
        for t in matched_types:
            rec.update(TYPE_MODEL_MAP[t])
        overlap = [c for c in chosen if any(c in r or r in c for r in rec)]
        if overlap:
            report.add("PASS", f"所选模型与题型({ '、'.join(matched_types) })推荐算法匹配：{'、'.join(overlap)}")
        else:
            report.add("WARN", f"所选模型 { '、'.join(chosen) } 不在题型({ '、'.join(matched_types) })的推荐算法中——选型依据需人工复核")

    # 2) 模型在算法资源库中存在性
    in_lib, not_in_lib = [], []
    if ASSETS_DIR.exists():
        lib_text = "\n".join(read_text(a) for a in sorted(ASSETS_DIR.glob("0*.md")))
    else:
        lib_text = ""
    for c in chosen:
        (in_lib if c in lib_text else not_in_lib).append(c)
    if in_lib:
        report.add("PASS", f"所选模型在算法资源库中：{'、'.join(in_lib)}")
    if not_in_lib:
        report.add("WARN", f"所选模型不在算法资源库中（可能为自研/扩展，须在适用性分析中说明理由）：{'、'.join(not_in_lib)}")

    # 3) 适用性分析是否有实质内容
    fit = find_section(text, "2.4 模型适用性分析").strip()
    if len(fit) > 10:
        report.add("PASS", "2.4 模型适用性分析已有实质内容")
    else:
        report.add("FAIL", "2.4 模型适用性分析缺失或只有占位符——必须说明所选模型对该题型的适用理由")

    # 4) 参考文献信息
    ref = find_section(text, "2.3 参考文献信息").strip()
    if len(ref) > 5:
        report.add("PASS", "2.3 参考文献信息已记录")
    else:
        report.add("WARN", "2.3 参考文献信息为空——需记录所选模型的文献，供论文手撰写参考文献")


# ---------------------------------------------------------------------------
# 阶段1：建模分析
# ---------------------------------------------------------------------------

def check_modeling(report, project):
    report_path = project / "题目分析报告.md"
    if not report_path.exists():
        report.add("FAIL", "缺少 题目分析报告.md —— 建模手未完成必产出物")
    else:
        text = read_text(report_path)
        missing_sec = [s for s in REPORT_SECTIONS if s not in text]
        if missing_sec:
            report.add("FAIL", f"题目分析报告缺少必需章节：{'、'.join(missing_sec)}")
        else:
            report.add("PASS", "题目分析报告包含全部必需章节")

    term_path = project / "术语表格.md"
    if not term_path.exists():
        report.add("FAIL", "缺少 术语表格.md —— 建模手未完成必产出物")
    else:
        ttext = read_text(term_path)
        missing = [s for s in TERM_SECTIONS if s not in ttext]
        if missing:
            report.add("FAIL", f"术语表格缺少必需章节：{'、'.join(missing)}")
        else:
            report.add("PASS", "术语表格包含全部必需章节")

    check_data_files(report, project)
    if report_path.exists():
        check_model_selection(report, project)


# ---------------------------------------------------------------------------
# 阶段2：代码实现
# ---------------------------------------------------------------------------

def check_programming(report, project):
    results_dir = project / "results"
    if not results_dir.exists():
        report.add("FAIL", "缺少 results/ 目录")
    else:
        csvs = sorted(results_dir.glob("*.csv"))
        if not csvs:
            report.add("FAIL", "results/ 下没有 *.csv 结果文件")
        for f in csvs:
            header, body = read_csv_rows(f)
            if header is None:
                report.add("FAIL", f"结果文件 {f.name} 无法解析")
                continue
            if not body:
                report.add("FAIL", f"结果文件 {f.name} 为空")
                continue
            numeric, bad = 0, 0
            for r in body:
                for v in r:
                    s = (v or "").strip().replace(",", "")
                    if not s:
                        continue
                    try:
                        fv = float(s)
                    except ValueError:
                        continue
                    numeric += 1
                    if fv != fv or fv in (float("inf"), float("-inf")):
                        bad += 1
            if bad:
                report.add("FAIL", f"结果文件 {f.name} 含 NaN/Inf 值 {bad} 个")
            elif numeric == 0:
                report.add("WARN", f"结果文件 {f.name} 未检测到数值（全为文本列？）")
            else:
                report.add("PASS", f"结果文件 {f.name} 可解析：{len(body)} 行，数值 {numeric} 个")

    # 每个求解脚本应有对应结果
    scripts = sorted(project.glob("问题*_求解.py"))
    for py in scripts:
        stem = py.stem.replace("_求解", "")
        matched = list(results_dir.glob(f"{stem}*")) if results_dir.exists() else []
        if matched:
            report.add("PASS", f"{py.name} → 有对应结果文件")
        else:
            report.add("WARN", f"{py.name} 未找到对应结果文件（需在 results/ 中输出）")

    figures_dir = project / "figures"
    if not figures_dir.exists():
        report.add("FAIL", "缺少 figures/ 目录")
    else:
        pngs = sorted(figures_dir.glob("*.png"))
        if not pngs:
            report.add("FAIL", "figures/ 下没有 PNG 图表（每问至少 1 张）")
        else:
            report.add("PASS", f"figures/ 含 {len(pngs)} 张 PNG 图表")
            if len(pngs) < 2:
                report.add("WARN", "图表数量偏少（<2），请确认覆盖所有子问题")

    if not (project / "README.md").exists():
        report.add("FAIL", "缺少 README.md（编程手须写明运行方式与参数说明）")
    else:
        report.add("PASS", "README.md 存在")


def rerun_scripts(report, project):
    """可选(--rerun)：重跑求解脚本，验证可复现性（退出码=0 视为通过）。

    不做数值相等性比对——非确定性算法可能给出合理但不相同的输出；
    数值相等性由审查 agent 结合代码设定判断。
    """
    scripts = sorted(project.glob("问题*_求解.py"))
    if not scripts:
        report.add("WARN", "--rerun：未找到 问题*_求解.py，跳过重跑")
        return
    for py in scripts:
        try:
            proc = subprocess.run(
                [sys.executable, str(py)], cwd=str(project),
                timeout=300, capture_output=True, text=True)
            if proc.returncode == 0:
                report.add("PASS", f"--rerun：{py.name} 可运行（退出码 0）")
            else:
                report.add("FAIL", f"--rerun：{py.name} 运行失败（退出码 {proc.returncode}）\n"
                                   f"        stderr 前 3 行：{proc.stderr.strip().splitlines()[:3]}")
        except subprocess.TimeoutExpired:
            report.add("WARN", f"--rerun：{py.name} 运行超时（300s），跳过（结果可追溯性未验证）")
        except Exception as e:
            report.add("WARN", f"--rerun：{py.name} 无法运行：{e}")


# ---------------------------------------------------------------------------
# 阶段3：论文终稿
# ---------------------------------------------------------------------------

def strip_code_and_math(text):
    """去掉代码块、行内代码、LaTeX 数学，避免把代码/公式误判为正文标点或数值。"""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"\$[^$]*\$", " ", text)
    return text


def check_paper(report, project):
    paper = project / "论文.md"
    if not paper.exists():
        report.add("FAIL", "缺少 论文.md")
        return
    text = read_text(paper)
    clean = strip_code_and_math(text)

    # 1) 摘要字数（300~1000）
    abstract = find_section(clean, "摘要") or ""
    abstract = re.split(r"关键词|Abstract|Keywords", abstract)[0]
    cn_chars = len(VALID_CHARS.findall(abstract))
    if 300 <= cn_chars <= 1000:
        report.add("PASS", f"摘要中文字数 {cn_chars}（300~1000）")
    else:
        report.add("FAIL", f"摘要中文字数 {cn_chars}，不在 300~1000 区间")

    # 2) 参考文献数量（≥5）
    ref_sec = find_section(clean, "参考文献") or ""
    ref_count = len(re.findall(r"^\s*(?:\[|\d+\.)", ref_sec, flags=re.M))
    if ref_count >= 5:
        report.add("PASS", f"参考文献 {ref_count} 篇（≥5）")
    else:
        report.add("FAIL", f"参考文献 {ref_count} 篇（需 ≥5）")

    # 3) 全角标点：中文相邻处的半角标点
    bad_punct = re.findall(r"[一-鿿][,.;:()!?]", clean)
    bad_punct += re.findall(r"[,.;:()!?][一-鿿]", clean)
    if bad_punct:
        report.add("FAIL", f"中文相邻处出现 {len(bad_punct)} 处半角标点，应改为全角（示例：{bad_punct[:5]}）")
    else:
        report.add("PASS", "未发现中文相邻处的半角标点")

    # 4) 反AI味：首先/其次/然后
    cnt = len(re.findall(r"首先|其次|然后", clean))
    if cnt <= 2:
        report.add("PASS", f"“首先/其次/然后”出现 {cnt} 次（≤2）")
    else:
        report.add("WARN", f"“首先/其次/然后”出现 {cnt} 次（>2），存在AI味风险")

    # 5) 图表引用完整性
    figures_dir = project / "figures"
    img_refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
    missing_img = [f for f in img_refs if not (project / f).exists()]
    if missing_img:
        report.add("FAIL", f"论文引用的图片文件不存在：{missing_img}")
    else:
        report.add("PASS", f"论文引用的 {len(img_refs)} 张图片文件均存在")
    if figures_dir.exists():
        exist = {p.name for p in figures_dir.iterdir() if p.is_file()}
        fig_mentions = re.findall(r"图\s*(\d+)", clean)
        used = {p for p in exist if any(n in p for n in fig_mentions)}
        unused = len(exist) - len(used)
        if unused > 0:
            report.add("WARN", f"figures/ 中 {unused} 个文件未被论文引用（可能遗漏引用或多余产出）")
    else:
        report.add("WARN", "未找到 figures/ 目录或为空")

    # 6) 数值可追溯：论文数据型数值应能在 results/ 或 data/ 中找到
    nums = set(re.findall(r"\d+(?:\.\d+)?%?", clean))
    data_nums = {n for n in nums if "." in n or n.endswith("%")
                 or len(n.rstrip("%").replace(".", "")) >= 3}
    # 排除明显非数据数值：参考文献年份、章节编号（如 1.1/6.1）
    data_nums = {n for n in data_nums
                 if not re.fullmatch(r"(?:19|20)\d{2}", n.rstrip("%"))
                 and not re.fullmatch(r"[1-9]\.\d", n)}
    pool_text = ""
    for d in [project / "results", project / "data"]:
        if d.exists():
            pool_text += "\n".join(read_text(p) for p in d.iterdir() if p.is_file())
    untrace = [n for n in sorted(data_nums)
               if n not in pool_text and n.rstrip("%") not in pool_text]
    if untrace:
        report.add("WARN", f"论文中 {len(untrace)} 个数据型数值在 results/ 与 data/ 中找不到（疑似无法追溯，需人工核验）：{untrace[:8]}")
    else:
        report.add("PASS", "论文中数据型数值均可在 results/ 或 data/ 中找到")

    # 7) 符号一致性（轻量）：术语表符号是否被论文使用
    term_path = project / "术语表格.md"
    if term_path.exists():
        ttext = read_text(term_path)
        sym_sec = find_section(ttext, "二、数学符号术语")
        symbols = [m.strip("| ").strip() for m in re.findall(r"^\s*\|?([^|]+?)\s*\|", sym_sec, flags=re.M)]
        # 过滤表头/分隔行/纯中文说明词，只保留符号类 token
        symbols = [s for s in symbols
                   if re.search(r"[A-Za-z0-9$\\]", s)
                   and not re.fullmatch(r"[-:|=]+", s)]
        unused = [s for s in symbols if s and s not in clean]
        if unused:
            report.add("WARN", f"术语表中 {len(unused)} 个符号未在论文中出现（可能未用到或符号书写不一致）：{unused[:6]}")

    # 8) 模型一致性：论文中出现的模型应在建模阶段记录
    analysis_path = project / "题目分析报告.md"
    if analysis_path.exists():
        analysis_text = read_text(analysis_path)
        paper_models = [k for k in MODEL_KEYWORDS if k in text]
        new_models = [m for m in paper_models if m not in analysis_text]
        if new_models:
            report.add("WARN", f"论文中出现但建模阶段未记录的模型：{new_models}（需回补分析文档的选型依据）")


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="CUMCM 阶段门禁自动检查")
    parser.add_argument("--stage", choices=["modeling", "programming", "paper"],
                        required=True, help="审查阶段")
    parser.add_argument("--project", default=".",
                        help="项目目录（含 题目分析报告.md / data / results / 论文.md 等）")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    parser.add_argument("--rerun", action="store_true",
                        help="重跑求解脚本验证可运行性（仅 programming 阶段有意义）")
    args = parser.parse_args()

    project = Path(args.project)
    if not project.exists():
        print(f"[FAIL] 项目目录不存在：{args.project}")
        sys.exit(1)

    report = CheckReport()
    if args.stage == "modeling":
        check_modeling(report, project)
    elif args.stage == "programming":
        check_programming(report, project)
        if args.rerun:
            rerun_scripts(report, project)
    else:
        check_paper(report, project)
    report.emit(args.json)


if __name__ == "__main__":
    main()
