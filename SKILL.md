---
name: math-modeling
description: 本技能应在用户要求"数学建模"、"建模比赛"、"数模论文"、"数学建模竞赛"、"建模分析"、"建模求解"、"国赛"、"CUMCM"或提及数学建模相关任务时使用。专用于全国大学生数学建模竞赛(CUMCM)。
---
# 数学建模技能 - Math Modeling (CUMCM 专用)

本技能为全国大学生数学建模竞赛（CUMCM）提供**三角色 + 一指导**协作模式的三阶段工作流程：建模分析 → 代码实现 → 论文撰写，阶段切换时由指导教师质量门禁审查。

## 工作流程

```
┌──────────────────────────────────────────────────────────────────────────┐
│  建模分析            代码实现            论文撰写                         │
│  (建模手)    ──→    (编程手)    ──→    (论文手)                          │
│       │   审查通过        │   审查通过        │  终审通过                  │
│       ▼                  ▼                  ▼                            │
│  ┌─────────┐       ┌─────────┐       ┌─────────┐                        │
│  │ 指导教师 │       │ 指导教师 │       │ 指导教师 │                        │
│  │ 思路启发 │       │ 建模审查 │       │ 结果检查 │                        │
│  │ 避坑提醒 │       │ 编码提醒 │       │ 写作提醒 │                        │
│  └─────────┘       └─────────┘       └─────────┘                        │
│       ↑                  ↑                  ↑          ┌─────────┐      │
│       │                  │                  │          │ 指导教师 │      │
│       │                  │                  │          │ 终稿审查 │      │
│       └──────────────────┴──────────────────┴──────────┴─────────┘      │
│                          全程答疑                                         │
└──────────────────────────────────────────────────────────────────────────┘
```

|        角色        | 定位 | 阶段        | 核心职责                               |
| :----------------: | ---- | ----------- | -------------------------------------- |
|  **建模手**  | 大脑 | 第一阶段    | 题目分析、模型选择、算法设计、术语规范 |
|  **编程手**  | 双手 | 第二阶段    | 代码编写、模型求解、数据可视化         |
|  **论文手**  | 喉舌 | 第三阶段    | 论文撰写、成果整理、摘要打磨           |
| **指导教师** | 舵手 | 全程 + 门禁 | 方向把关、阶段审查、终审、答疑         |

## 国赛核心要求

本技能专为全国大学生数学建模竞赛（CUMCM）设计。国赛的核心评审特点：

- **模型选择**：优先成熟、被验证的经典模型；每个模型需有明确选择理由；拒绝"为复杂而复杂"
- **检验要求**：灵敏度分析 + 误差分析 + 稳定性分析缺一不可
- **数据要求**：强调数据真实性与预处理可追溯，禁止造假
- **论文格式**：严格硬性约束（页边距、页码、≤20页、摘要 ≤1000字）
- **语言风格**：简洁精准，段落式自然陈述，拒绝死板罗列
- **附录**：源代码、数据文件、详细计算过程必须包含
- **参考文献**：GB/T 7714格式，引用不少于5篇高质量文献
- **AI 使用合规**：2026 起官方试行 AI 工具使用规定——使用 AI 须公开透明、**核心建模与分析由参赛队主导**并逐项人工审查核验；论文参考文献前须有「AI 工具使用声明」，隐瞒/虚假声明取消评奖资格（详见 `references/AI使用报告/README.md`）
- **关键底线**：格式硬约束违规直接降档

## 执行顺序

> **产物位置约定**：本技能所有文档/代码产物默认放在解题工作目录（`PROJECT_ROOT`，即你解题所在文件夹）下——`题目分析报告.md`、`术语表格.md`、`优秀论文调研笔记.md`、求解代码（`问题N_求解.py`）、`results/`、`figures/`、`README.md`、`论文.md`、`ai_usage_log.md`、`AI使用报告.md`。`data/` 只读存放题目数据。门禁命令里的 `<项目目录>` 即 `PROJECT_ROOT`。

> **资源路径约定（SKILL_ROOT，务必先读）**：本 skill 的文档与脚本存放在**技能根目录** `SKILL_ROOT`（即本文件 `SKILL.md` 所在目录，内含 `references/`、`assets/`、`scripts/`、`tools/`、`.claude/`），它与解题目录 `PROJECT_ROOT` 是**两个不同目录**。
> 1. 下文所有形如 `references/…`、`assets/…`、`scripts/…`、`tools/…` 的**读取路径均以 `SKILL_ROOT` 为基准**（按绝对路径打开，不相对当前工作目录）；
> 2. 运行脚本的命令统一写成 `python <SKILL_ROOT>/tools/review/scripts/check_review.py …`（把 `<SKILL_ROOT>` 替换为技能根绝对路径；命令一律不在 `PROJECT_ROOT` 下裸跑相对路径）；
> 3. 文中"pdf/xlsx/paper_search skill"指 `tools/<名>` 下附带的子 skill（各含 `SKILL.md` 与脚本）。若你的环境未单独注册同名官方 skill，按其目录内 `SKILL.md` 用 Bash 调用脚本即可，无需先安装同名 skill。

### 第零步：赛前准备

1. 读取 `references/roles/指导教师说明.md`，执行"时机1"——思路启发与避坑提醒。
2. **优秀论文调研（必做）**：浏览 `references/Outstanding Thesis/CUMCM/标签索引.md`，按题型检索出 1-2 篇同题型优秀论文，快速读一遍，提炼结构、方法、表述上的可借鉴点。**只学思路，不照抄**。详见 `references/roles/建模手说明.md` 与 `references/roles/论文手说明.md` 中的调研流程。可借鉴点整理到 `PROJECT_ROOT/优秀论文调研笔记.md`（建模手记模型向、论文手补写作向，供撰写与终审参考）。

### 第一步：建模分析（建模手）

**先读取** `references/roles/建模手说明.md`。
**先调研**：用 `references/Outstanding Thesis/CUMCM/标签索引.md` 定位同题型优秀论文，参考其模型组合与算法求解思路（参考不照搬，详见建模手说明"优秀论文调研流程"）。
**产出**：`题目分析报告.md` + `术语表格.md`。不写代码。
**门禁**：按 `references/roles/指导教师说明.md` 执行"时机2"门禁——先运行自动检查（`python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage modeling --project <项目目录>`），再用 Agent 工具启动独立审查 agent（`subagent_type: math-reviewer`）审查产物，汇总结论通过后方可进入下一阶段。

### 第二步：代码实现（编程手）

**先读取** `references/roles/编程手说明.md`。
**产出**：`问题N_求解.py` 求解代码 + `results/` 结果 + `figures/` 可视化图表 + `README.md`（位置见上方"产物位置约定"）。
**门禁**：按 `references/roles/指导教师说明.md` 执行"时机3"门禁——先运行自动检查（`python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage programming --project <项目目录> [--rerun]`），再用 Agent 工具启动独立审查 agent（`subagent_type: math-reviewer`）审查产物，汇总结论通过后方可进入下一阶段。

### 第三步：论文撰写（论文手）

**先读取** `references/roles/论文手说明.md` + `references/国赛论文模板.md`。
**产出**：`论文.md`（Markdown 格式）。
**注意**：摘要为最后写，用总时间约 20% 打磨；写/改/评摘要按 `references/摘要写作/摘要写作方法论.md` 的"起草 → 二次验证 → 定稿"两阶段闭环执行（≥300 且 ≤1000 字、关键词 4~6 个与正文一致、摘要不放公式），并对照反AI味检查清单自查。
**终审**：按 `references/roles/指导教师说明.md` 执行"时机4"终审——先运行自动检查（`python <SKILL_ROOT>/tools/review/scripts/check_review.py --stage paper --project <项目目录>`），再用 Agent 工具启动独立审查 agent（`subagent_type: math-reviewer`）审查论文，汇总结论通过后论文完成。

### 第四步：AI 工具使用声明与 AI 使用报告（提交前 · 条件触发）

当届官方要求 AI 声明/报告、且本队解题过程使用了 AI 工具时，正式提交前按 `references/roles/指导教师说明.md` 的"时机5"执行，并读取 `references/AI使用报告/README.md`。
产出（保持 Markdown）：`PROJECT_ROOT/ai_usage_log.md`（留痕，各阶段门禁冻结时已同步追加）、`论文.md` 参考文献前的「AI 工具使用声明」、`PROJECT_ROOT/AI使用报告.md`（单一 md 文件）。
一致性核验用 Markdown 版 `ai_report_audit.py`（见 AI使用报告/README.md），不需 docx；官方要求的 Word/PDF 排版与支撑材料 `AI工具使用详情.pdf` 由用户在提交前按官方要求**本地手动完成**——本 skill 全程只产出 Markdown，不引入 docx 产出步骤（docx 仅用于读取 Word 输入）。

## 资源索引

所有详细内容均按需读取，不在本文件中展开：

| 资源                | 路径                                            | 用途                                         |
| ------------------- | ----------------------------------------------- | -------------------------------------------- |
| **算法库**    | `assets/README.md`                              | 7大类60+算法速查索引，按题型匹配算法         |
| **角色指南**  | `references/roles/指导教师说明.md / 建模手说明.md / 编程手说明.md / 论文手说明.md` | 四个角色的详细工作流程和规范                 |
| **论文模板**  | `references/国赛论文模板.md`                    | 国赛论文结构模板，含格式硬约束               |
| **避坑指南**  | `references/常见错误与避坑指南.md`              | 20个常见错误 + 时间管理 + 检查清单           |
| **优秀论文**  | `references/Outstanding Thesis/README.md`、`CUMCM/标签索引.md` | 国赛优秀论文索引 + 按题型/算法/年份的检索标签索引 |
| **PDF处理**   | `tools/pdf/SKILL.md`                            | 读取题目PDF、提取文本表格                    |
| **Excel处理** | `tools/xlsx/SKILL.md`                           | 处理数据表格、结果输出                       |
| **论文搜索**  | `tools/paper_search/SKILL.md`                   | OpenAlex API 学术论文搜索                    |
| **Word处理**  | `tools/docx/SKILL.md`                           | 只读 Word 输入（如用户给的 .docx）；本 skill 不产出 docx，论文与报告均为 Markdown |
| **门禁审查**  | `tools/review/SKILL.md` + `.claude/agents/math-reviewer.md` | 阶段切换自动检查（可验证项）+ 独立 agent 审查 |
| **摘要写作方法学** | `references/摘要写作/摘要写作方法论.md`（入口）+ 同目录 `analysis.md / templates.md / mistakes.md / checklist.md / example.md / 摘要汇总.md`（93 篇语料） | 写/改/评摘要必读：两阶段闭环 + 句式/误区/清单 + 语料 |
| **AI使用报告** | `references/AI使用报告/README.md` + `ai_report_audit.py`（Markdown 一致性审计） | 使用了 AI 且当届要求时，提交前：声明 + 留痕 + AI使用报告（单 md 文件；不产出 docx） |
| **绘图工具箱** | `scripts/plot_style.py`、`scripts/figure_audit.py`、`assets/期刊配色方案.md`、`assets/figure-templates/README.md` | 期刊风格绘图（7 套配色）+ 图表自检 + 11 个论文级科研绘图模板 |

## 关键原则

1. **国赛标准贯穿始终**：模型选择、检验要求、论文格式严格按国赛标准执行
2. **严格按序执行**：建模 → 编程 → 论文，每次阶段切换必须通过指导教师门禁审查
3. **术语统一**：建模阶段创建的术语表，后续阶段必须沿用
4. **必写核心不可省**：论文必须含模型检验和灵敏度分析，缺一不可
5. **摘要决定生死**：写完正文后回头打磨摘要，≥300 字 ≤1000 字、不超一页、含具体数据；写/改/评摘要按 `references/摘要写作/摘要写作方法论.md` 两阶段闭环执行
6. **避免AI味**：论文完成后用 `references/roles/论文手说明.md` 中的反AI味检查清单逐项自查
7. **AI 合规留痕**：使用了 AI 工具时，各阶段门禁冻结即向 `PROJECT_ROOT/ai_usage_log.md` 留痕；提交前按官方落定论文声明与 `AI使用报告.md`，不得隐瞒或虚假声明
8. **图表统一期刊风**：绘图用 `scripts/plot_style.py`（7 套期刊配色）统一风格、`figure_audit.py` 自检；高级科研图可套用 `assets/figure-templates/` 模板

## 典型使用场景

- "帮我做这道数学建模题"
- "分析这道数模题目用什么模型"
- "帮我写数模论文"
- "这道建模题怎么用Python求解"
- "帮我完善数学建模竞赛论文"
