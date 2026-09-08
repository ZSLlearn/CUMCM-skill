---
name: review
description: 阶段门禁自动检查工具。在 CUMCM 建模流程的阶段切换（建模分析→代码实现→论文终稿）时，对被审产物做客观、可验证的检查（模型选型合理性、数据有效性、结果可追溯性与合理性、格式与一致性），输出 PASS/FAIL 报告。供独立审查 agent 与指导教师使用。
---

# 门禁自动检查工具（可验证检查）

在阶段门禁中，先把"判断项"交给客观检查脚本：脚本只做可验证的核对（文件是否存在、结构是否完整、数值是否可追溯、格式是否达标），产出的 `[PASS]/[WARN]/[FAIL]` 报告作为独立审查 agent 与指导教师的**证据基础**。凡是脚本能证伪的，不再依赖主观印象。

## 用法

```bash
# 建模分析门禁：检查 题目分析报告.md / 术语表格.md / data/
python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage modeling --project <项目目录>

# 代码实现门禁：检查 results/ / figures/ / README.md
python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage programming --project <项目目录>

# 论文终稿门禁：检查 论文.md 摘要/参考文献/标点/图表/数值可追溯
python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage paper --project <项目目录>

# JSON 输出（供审查 agent / 程序化汇总）
python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage paper --project <项目目录> --json

# 可选：重跑求解脚本验证可运行性（仅 programming 阶段；不做数值相等比对）
python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage programming --project <项目目录> --rerun
```

`--project` 缺省为当前目录。

## 检查内容

| 维度 | 检查项（全部可验证） | 输出级别 |
|------|--------------------|---------|
| **模型选型合理性** | 识别所选模型/算法；与题型推荐算法交叉核验；模型是否在算法资源库(`assets/`)中；适用性分析是否有实质内容；参考文献信息是否记录 | FAIL / WARN |
| **数据有效性** | data/ 文件可解析；行数列数；缺失值；重复行；空列；预处理是否文档化 | FAIL / WARN |
| **结果正确性/合理性** | results/*.csv 可解析、非空、数值有限（无 NaN/Inf）；每个求解脚本有对应结果；图表齐全；`--rerun` 可重跑 | FAIL / WARN |
| **结果可追溯** | 论文中的数据型数值能在 results/ 或 data/ 中找到 | WARN（需人工复核） |
| **格式与一致性** | 摘要 300~1000 字；参考文献 ≥5；中文相邻处无半角标点；反AI味（首先/其次/然后 ≤2）；图表引用完整性；符号一致性；模型与建模阶段一致 | FAIL / WARN |

## 输出与退出码

- 每项一行：`[PASS] / [WARN] / [FAIL]`。
- **退出码 0**：无 FAIL（WARN 项仍需人工/审查 agent 复核）。
- **退出码 1**：存在 FAIL，**不得进入下一阶段**，退回产出方修正。
- `--json`：结构化输出 `{fail_count, items:[{level, message}]}`。

## 与独立审查 agent 配合

1. 指导教师先运行本脚本，得到自动检查报告。
2. 启动独立审查 agent（`subagent_type: math-reviewer`），把**自动检查报告**与其**无法覆盖的判断项**一并交给它做证据化审查。
3. 自动检查负责"证伪硬伤"，审查 agent 负责"证据化判断"——两者互补，任何一条结论都必须能引用到证据。

## 已知边界（诚实说明）

- **数值量级合理性**只能做启发式（有限、非全零、非极端量级），无法知道题目真实合理区间——由审查 agent 结合题意判断。
- **非确定性算法**的结果重跑可能不同，`--rerun` 只验证"可运行"，不验证"数值相等"。
- **题型→推荐算法映射**内嵌于脚本，与 `assets/README.md` 的"按题型查找"表保持同步；更新资源库时须同步更新脚本。
- 脚本覆盖不了语义类问题（如结果解读是否自洽、模型推导是否正确）——这些必须由独立审查 agent 基于证据判断。
