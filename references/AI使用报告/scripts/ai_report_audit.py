"""AI 使用报告一致性审计（Markdown 版 · 提交前门禁）。

本 skill 的产物全部为 Markdown（论文.md / AI使用报告.md / ai_usage_log.md），
本脚本直接核验 Markdown，不再依赖 python-docx 与任何 Word 排版步骤。

用法:
    python ai_report_audit.py <PROJECT_ROOT> [--report <AI使用报告.md>] [--paper <论文.md>]

检查:
   1. 论文「AI 工具使用声明」位于参考文献之前;
   2. 声明二选一且存在; 若 ai_usage_log.md 有使用记录则必须为"使用了 AI 工具";
   3. AI使用报告四大部分结构齐全, 与论文声明勾选一致;
   4. 报告"未使用任何 AI 工具"而留痕/工具清单显示使用 -> FAIL;
   5. AI工具使用详情.pdf 存在(若用户已按官方手动排版生成);
   6. 典型前后不一致只提示 WARN, 需人工确认。

退出码: 0=全部 PASS(允许 WARN), 1=存在 FAIL。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEADINGS_REPORT = [
    "AI 工具使用声明",
    "所用 AI 工具清单",
    "使用概述",
    "分环节使用记录",
    "提示词",
    "人工贡献与核验",
]


def norm(s: str) -> str:
    return re.sub(r"\s+", "", s or "")


def _cell(text: str) -> str:
    return text.strip()


def md_texts(md_path: Path) -> tuple[list[str], str]:
    """把 Markdown 读成条目序列 + 全文规整串（用于跨行扫描）。

    条目：去 # 的标题行 / 普通内容行 / 表格行（单元格以 " | " 连接）。
    表格分隔行（|---|---|）自动跳过。
    """
    text = md_path.read_text(encoding="utf-8", errors="replace")
    texts: list[str] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.lstrip().startswith("|"):
            body = line.strip().strip("|")
            cells = [_cell(c) for c in body.split("|")]
            # 跳过表格分隔行（只含 - / : 的列）
            if cells and all(re.fullmatch(r":?-+:?", c or "") for c in cells):
                continue
            texts.append(" | ".join([c for c in cells if c]))
            continue
        if line.lstrip().startswith("#"):
            texts.append(line.lstrip().lstrip("#").strip())
            continue
        texts.append(line.strip())
    return texts, norm(text)


def first_index(texts: list[str], key: str) -> int:
    k = norm(key)
    for i, t in enumerate(texts):
        if k and k in norm(t):
            return i
    return -1


def md_tables(md_path: Path) -> list[list[list[str]]]:
    """把 Markdown 里的表格拆成 [表][行][格]；相邻 | 行视为同一表。"""
    text = md_path.read_text(encoding="utf-8", errors="replace")
    tables: list[list[list[str]]] = []
    cur: list[list[str]] | None = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("|"):
            body = line.strip("|")
            cells = [_cell(c) for c in body.split("|")]
            if all(re.fullmatch(r":?-+:?", c or "") for c in cells):
                continue
            if cur is None:
                cur = []
                tables.append(cur)
            cur.append(cells)
        else:
            cur = None
    return tables


def selected_declaration(report_md: Path) -> str | None:
    """读报告声明表中被勾选行的完整文本；找不到返回 None。"""
    for tbl in md_tables(report_md):
        header_idx = None
        for i, row in enumerate(tbl):
            joined = " ".join(row)
            if "声明原文" in joined:
                header_idx = i
                break
        if header_idx is None:
            continue
        for row in tbl[header_idx + 1:]:
            if not row:
                continue
            first = norm(row[0])
            if any(m in first for m in ("√", "☑", "是", "✓", "使用", "勾选", "×")):
                return " | ".join(row)
    return None


def count_log_usage(log_path: Path) -> tuple[int, list[str]]:
    """统计留痕中的实质使用行（含论文部分编号/环节且有对应内容）。"""
    if not log_path.exists():
        return 0, []
    lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    used = []
    for ln in lines:
        if not ln.strip().startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if re.match(r"^(S\d+|Q\d+)", norm(cells[0])):
            body = norm(" ".join(cells[1:]))
            if any(k in body for k in ("AI", "工具", "脚本", "模型", "代码", "绘图", "草稿")):
                used.append(cells[0])
    return len(used), used


def audit(project: Path, report_md: Path | None, paper_md: Path | None) -> int:
    fails: list[str] = []
    warns: list[str] = []
    passes: list[str] = []

    # ---- 0. 输入 ----
    if not project.is_dir():
        print(f"[FAIL] PROJECT_ROOT 不存在: {project}")
        return 1
    paper = paper_md or (project / "论文.md")
    if not paper.exists():
        print(f"[FAIL] 找不到论文 Markdown（默认 {project / '论文.md'}）: {paper}")
        return 1

    p_texts, p_whole = md_texts(paper)

    # ---- 1. 声明位于参考文献之前 ----
    decl_idx = first_index(p_texts, "AI 工具使用声明")
    ref_idx = first_index(p_texts, "参考文献")
    if decl_idx < 0:
        fails.append("论文中未找到「AI 工具使用声明」标题")
    elif ref_idx < 0:
        fails.append("论文中未找到「参考文献」标题，无法核对声明位置")
    elif decl_idx > ref_idx:
        fails.append("「AI 工具使用声明」位于参考文献之后，官方要求位于参考文献之前")
    else:
        passes.append(f"声明位于参考文献之前（声明@{decl_idx} < 参考文献@{ref_idx}）")

    # ---- 2. 声明二选一与使用留痕一致性 ----
    used_key = norm("使用了 AI 工具")
    unused_key = norm("未使用任何 AI 工具")
    used_decl = used_key in p_whole
    unused_decl = unused_key in p_whole
    if not used_decl and not unused_decl:
        fails.append("论文 AI 使用声明未命中官方二选一文案（使用/未使用）")
    else:
        passes.append(f"声明文案: {'使用了 AI 工具' if used_decl else '未使用任何 AI 工具'}")

    log_path = project / "ai_usage_log.md"
    log_count, log_ids = count_log_usage(log_path)
    if log_count == 0:
        warns.append("ai_usage_log.md 缺失或无实质使用行——报告前需补留痕")
    else:
        passes.append(f"ai_usage_log.md 有 {log_count} 条使用记录（{', '.join(log_ids[:8])}）")
        if unused_decl and not used_decl:
            fails.append("论文声明『未使用任何 AI 工具』，但 ai_usage_log.md 存在使用记录——前后矛盾")

    # ---- 3. 报告结构（Markdown 版）----
    report = report_md or (project / "AI使用报告.md")
    if report is None or not report.exists():
        warns.append("未提供 AI使用报告.md（生成报告后再审计其结构）")
    else:
        rep_texts, rep_whole = md_texts(report)
        for key in HEADINGS_REPORT:
            if not any(norm(key) in norm(t) for t in rep_texts):
                fails.append(f"AI 使用报告缺少结构部分: {key}")
            else:
                passes.append(f"AI 使用报告包含: {key}")

        sel = selected_declaration(report)
        if sel:
            s = norm(sel)
            if unused_key in s:
                if log_count > 0:
                    fails.append("报告勾选『未使用任何 AI 工具』，但留痕有使用记录")
                elif used_decl:
                    fails.append("报告勾选『未使用任何 AI 工具』，但论文声明为『使用了 AI 工具』")
                else:
                    passes.append("报告勾选『未使用任何 AI 工具』且无使用留痕")
            elif used_key in s:
                if unused_decl and not used_decl:
                    fails.append("报告勾选『使用了 AI 工具』，但论文声明为『未使用任何 AI 工具』")
                else:
                    passes.append("报告勾选『使用了 AI 工具』，与论文声明一致")
            else:
                warns.append("报告声明勾选行未命中官方文案，需人工核对")
        else:
            warns.append("未能从报告声明表解析勾选行，需人工核对声明选择")

        # 典型矛盾：报告某环节写"未使用"但留痕有该环节对应记录
        domain_map = {
            "模型建立": ("Q", "建模"),
            "问题理解": ("S1", "问题重述"),
            "编程实现": ("代码", "脚本", "py"),
            "数据处理": ("S2", "preprocess", "清洗"),
        }
        for keyword, clue in domain_map.items():
            for t in rep_texts:
                if keyword in t and "未使用" in t:
                    if any(k in norm(t) for k in clue if isinstance(k, str)):
                        warns.append(
                            f"报告中「{keyword}…未使用」与留痕线索({clue})冲突或口径需人工确认"
                        )

    # ---- 4. 导出 PDF 文件名（用户手动收尾产物，此处只提醒）----
    pdf = project / "AI工具使用详情.pdf"
    if pdf.exists():
        passes.append("AI工具使用详情.pdf 已存在（用户手动排版产物）")
    else:
        warns.append("AI工具使用详情.pdf 尚未生成——如当届要求，由用户按官方手动排版后放入支撑材料")

    # ---- 5. 输出 ----
    for p in passes:
        print(f"[PASS] {p}")
    for w in warns:
        print(f"[WARN] {w}")
    for f in fails:
        print(f"[FAIL] {f}")
    print(f"RESULT: PASS={len(passes)} WARN={len(warns)} FAIL={len(fails)}")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="AI 使用报告一致性审计（Markdown 版）")
    ap.add_argument("project", type=Path, help="PROJECT_ROOT")
    ap.add_argument("--report", type=Path, default=None, help="AI使用报告.md 路径（默认 <PROJECT_ROOT>/AI使用报告.md）")
    ap.add_argument("--paper", type=Path, default=None, help="论文 Markdown 路径（默认 <PROJECT_ROOT>/论文.md）")
    args = ap.parse_args()
    return audit(args.project, args.report, args.paper)


if __name__ == "__main__":
    raise SystemExit(main())
