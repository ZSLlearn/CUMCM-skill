# 🎯 Math Modeling Skill

<div align="center">

**为全国大学生数学建模竞赛（CUMCM）提供的结构化三阶段工作流程**

[![Claude](https://img.shields.io/badge/Claude-Skill-blue)](https://claude.com/claude-code)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-ZSLlearn%2FCUMCM--skill-181717?logo=github)](https://github.com/ZSLlearn/CUMCM-skill)

<br/>

> 📌 **本项目 Fork 自 [XiaoMaColtAI/math-modeling-skill](https://github.com/XiaoMaColtAI/math-modeling-skill)，在此基础上进行改进和优化，并专用于全国大学生数学建模竞赛（CUMCM）。**

</div>

---

## 📖 简介

本技能为全国大学生数学建模竞赛（CUMCM）提供**建模分析 → 代码实现 → 论文撰写**三阶段协作工作流程，配合**指导教师**阶段门禁审查，确保建模、编程、论文撰写三个环节紧密衔接，产出高质量的数学建模成果。

## 💡 创新指南

本技能鼓励创新和灵活性：

### 🔗 算法组合

- 可组合多个算法：如"灰色预测+神经网络"
- 参考不同类别的算法：如图论算法用于优化

### 🔍 题目特殊分析

- 当常规方法不适用时，灵活调整
- 分析题目独特性，选择或设计专门方法

### 📝 创新记录

- 在分析文档中说明选择理由
- 在论文中突出创新点

## ✨ 特性

- 🔄 **三阶段协作**：建模分析、代码实现、论文撰写，各司其职
- 🎓 **指导教师把关**：赛前思路启发 + 三阶段门禁审查 + 终稿全面审查，不通过不放行
- 📚 **算法资源库**：涵盖优化、预测、评价、图论、统计、综合、机器学习7大类60+算法
- 💻 **代码模板**：Python 代码模板，符合 SCI/Nature 可视化标准
- 📄 **论文规范**：国赛专用模板，包含模型检验、灵敏度分析等必写章节，符合竞赛格式要求（≤20页，摘要 ≤1000字）
- 🛠️ **附带子skill**：`tools/` 附带 docx、pdf、xlsx、paper_search、review 五个子skill 目录（含各自 SKILL.md 与脚本），支持：
  - 📑 **pdf skill**：读取PDF题目、提取文本和表格数据
  - 📊 **xlsx skill**：处理Excel表格数据、结果输出，使用公式而非硬编码
  - 🔎 **paper_search skill**：通过OpenAlex API搜索学术论文，提供参考文献支持
  - 📋 **review skill**：阶段门禁自动检查（`check_review.py`）
  - 📝 **docx skill**：仅用于**读取** Word 输入（本 skill 不产出 docx，论文与报告均为 Markdown）
- 📝 **Markdown 撰写**：论文输出为 Markdown 格式，支持 LaTeX 公式，可直接转换 PDF
- 🏆 **国赛适配**：建模策略、论文格式、检验要求全面适配 CUMCM 评审标准
- ⚠️ **避坑指南**：整理了20个竞赛常见错误、时间管理建议、提交前终极检查清单

## 🔄 工作流程

```mermaid
flowchart TB
    subgraph Modeling[建模分析 建模手]
        A[阅读题目] --> B[问题分析] --> C[选择算法模型] --> D[算法设计] --> E[术语规范]
        E --> F[分析报告]
        E --> G[术语表格]
    end

    Modeling -.->|分析报告+术语表| Coding

    subgraph Coding[代码实现 编程手]
        H[理解需求] --> I[代码设计] --> J[编写代码] --> K[运行求解] --> L[结果验证]
        L --> M[数据可视化]
        M --> N[结果输出]
        M --> O[README文档]
    end

    Coding -.->|代码+结果+图表| Writing

    subgraph Writing[论文撰写 论文手]
        P[收集资料] --> Q[论文规划] --> R[撰写论文] --> S[完整论文]
    end

    style Modeling fill:#e1f5ff,stroke:#0288d1
    style Coding fill:#fff4e1,stroke:#f57c00
    style Writing fill:#ffe1f5,stroke:#c2185b
```

### 各阶段详细任务

|        阶段        | 任务                                                                                 | 产出                        |
| :----------------: | ------------------------------------------------------------------------------------ | --------------------------- |
| **建模分析** | 题目分析、模型选择、算法设计、术语规范，使用pdf/xlsx skill读取题目和数据             | 分析报告 + 术语表           |
| **代码实现** | 代码编写、结果求解、结果验证、迭代改进、数据可视化、文档说明，使用xlsx skill处理表格 | 代码 + 结果 + 图表 + README |
| **论文撰写** | 资料收集、论文规划、内容撰写，使用 Markdown 格式撰写论文                             | 完整论文（.md）  |

### 四角色介绍

本技能采用**三角色（建模/编程/论文）+ 一指导**的四角色协作模式：

|        角色        | 定位 | 核心能力                 | 介入时机                        |
| :----------------: | ---- | ------------------------ | ------------------------------- |
|  **建模手**  | 大脑 | 数学建模、算法设计       | 第一阶段：建模分析              |
|  **编程手**  | 双手 | 代码实现、数据可视化     | 第二阶段：代码实现              |
|  **论文手**  | 喉舌 | 学术写作、成果整理       | 第三阶段：论文撰写              |
| **指导教师** | 舵手 | 方向把关、质量审查、答疑 | 赛前 + 三阶段门禁 + 终审 + 全程 |

**📘 建模手** - 团队的大脑

建模手负责将实际问题转化为数学模型，是整个建模过程的起点。主要工作包括：深入理解题目背景、判断问题类型、选择合适的数学模型和算法、设计求解思路、建立术语规范确保全文一致性。

**💻 编程手** - 团队的双手

编程手负责将建模手的理论设计转化为可运行的代码。主要工作包括：严格按照建模分析的思路编写代码、求解问题并验证结果、生成符合 SCI/Nature 标准的可视化图表、撰写项目说明文档。

**📝 论文手** - 团队的发言人

论文手负责将前两个阶段的工作成果整理成规范的学术论文。主要工作包括：收集分析建模文档和代码结果、规划论文章节结构、撰写符合国赛规范的完整论文、确保图表引用正确、格式规范。

**🎓 指导教师** - 团队的舵手

指导教师负责在三个阶段的切换点进行质量门禁审查，不通过则退回修正。赛前给出思路启发和避坑提醒，建模完成后审查分析文档，编程完成后检查结果完整性，论文完成后进行终审和反AI味专项检查。全程可答疑，但不替代建模手/编程手/论文手做具体决策。

## 🚀 快速开始

### 📦 安装

#### 方法一：通过 npx 一键安装（推荐）

```bash
npx skills add https://github.com/ZSLlearn/CUMCM-skill.git
```

这是最简单的安装方式，会自动将技能安装到正确的目录。

#### 方法二：通过 Git 克隆

```bash
# 克隆到 Claude Code 的 skills 目录
git clone https://github.com/ZSLlearn/CUMCM-skill.git ~/.claude/skills/CUMCM-skill
```

#### 方法三：手动安装

1. 下载本项目的 [ZIP 文件](https://github.com/ZSLlearn/CUMCM-skill/archive/refs/heads/main.zip) 或克隆到本地
2. 将文件夹复制到对应工具的 skills 目录：

   **Claude Code:**

   - **macOS/Linux**: `~/.claude/skills/`
   - **Windows**: `%USERPROFILE%\.claude\skills\`
3. 确保文件夹结构如下：

```
CUMCM-skill/
├── SKILL.md              # 技能主文档
├── README.md             # 本说明文件
├── .claude/              # 独立审查 agent（math-reviewer）
├── scripts/              # 绘图工具箱（plot_style / figure_audit）
├── assets/               # 算法资源库 + 期刊配色 + 绘图模板
├── references/           # 角色/模板/避坑/优秀论文/摘要写作/AI使用报告
└── tools/                # 附带的子skill（docx/pdf/xlsx/paper_search/review）
```

#### ✅ 验证安装

重启 Claude Code 或重新加载 skills 后，在对话中输入：

```
/math-modeling
```

如果安装成功，该技能将被激活。

---

### ⚠️ 使用提醒（重要）

1. **两个目录**：技能目录 `SKILL_ROOT`（安装后含 `SKILL.md` 的本目录）与解题目录 `PROJECT_ROOT` 不同。技能内所有 `references/`、`tools/`、`assets/`、`scripts/` 的**读取与脚本命令均以 `SKILL_ROOT` 为基准**，运行脚本时写成 `python <SKILL_ROOT>/tools/...`（详见 `SKILL.md` 顶部「资源路径约定」）。
2. **独立审查 agent**：门禁使用的 `math-reviewer`（`subagent_type: math-reviewer`）定义在本库 [.claude/agents/math-reviewer.md](.claude/agents/math-reviewer.md)。在**其它解题目录**运行时需先把该文件复制到解题目录的 `.claude/agents/`；或直接将该文件路径作为审查 prompt 交给 Agent 工具。
3. **pdf/xlsx/paper_search 等子skill**：本库在 `tools/` 附带各子skill 的完整副本（`SKILL.md` + 脚本）。若你的 Claude Code 环境未单独注册同名官方 skill，按其目录内 `SKILL.md` 用 Bash 调用脚本即可，无需额外安装。

### ▶️ 使用

#### 基础用法

在 Claude Code 中，你可以通过以下方式使用 Math Modeling Skill：

**1. 直接调用技能**

```
/math-modeling 帮我做这道数学建模题
```

**2. 在对话中使用**

```
用户: "帮我分析这道数模题目用什么模型"

Claude:
1. 📋 建模分析：分析题目，选择模型
2. 💻 代码实现：编写代码，求解结果
3. 📝 论文撰写：撰写完整论文
```

**3. 分阶段使用**

```
/math-modeling 进行建模分析
/math-modeling 进行代码实现
/math-modeling 进行论文撰写
```

> **⚠️ 重要提示**
>
> AI 生成的论文具有明显的"AI 味道"，容易被检测工具识别为 AI 生成内容。**请勿直接使用 AI 生成的全文**，建议：
>
> - 将 AI 生成的内容作为参考和框架
> - 结合自己的理解和分析进行修改润色
> - 添加个人见解和创新点
> - 调整表述风格，使其更符合个人写作习惯

---

## ⚙️ 配置说明

> **运行时依赖（按需）**：求解与脚本基于 Python 3。基础解题需 `numpy pandas scipy scikit-learn matplotlib openpyxl`；`tools/pdf` 需 `pdfplumber`/`pypdf`，`tools/docx` 需 `python-docx`（仅读取 Word 输入用），`tools/xlsx` 公式重算需本机 LibreOffice，`paper_search` 需联网并按下方配置邮箱。未装对应库时，对应子skill 的自动能力不可用，其余功能不受影响。

### 🔎 Paper Search 邮箱配置

`paper_search` skill 使用 **OpenAlex API** 搜索学术论文，需要提供邮箱地址以使用礼貌池（Polite Pool）提高API访问限制。

#### API 信息

| 项目               | 说明                       |
| ------------------ | -------------------------- |
| **API 地址** | https://api.openalex.org   |
| **文档**     | https://docs.openalex.org/ |
| **认证方式** | 无需API Key，仅需提供邮箱  |
| **费用**     | 完全免费                   |

#### 邮箱配置方法

**1. 命令行运行脚本时传入**

```bash
python tools/paper_search/scripts/openalex_scholar.py \
  --query "grey prediction model" \
  --email "your-email@example.com"
```

**2. 代码中调用时传入**

```python
from openalex_scholar import OpenAlexScholar

# 初始化时传入邮箱
scholar = OpenAlexScholar(email="your-email@example.com")
papers = scholar.search_papers("linear programming optimization")
```

**3. 在各角色文档中使用**

建模手和论文手在使用 `paper_search skill` 时，需要按上述方式提供邮箱地址。建议在建模分析阶段统一配置好邮箱，后续搜索时自动使用。

#### 注意事项

- 📧 邮箱必须是有效的邮箱地址格式
- 🚀 使用礼貌池可提高API访问速率和限制
- 🔒 OpenAlex 仅将邮箱用于速率限制管理，不会发送垃圾邮件

---

## 📂 目录结构

```
CUMCM-skill/
├── SKILL.md                    # 技能主文档（工作流 + 资源索引）
├── README.md                   # 本文件
├── .claude/                    # 独立审查 agent
│   └── agents/math-reviewer.md # 门禁独立审查员（subagent_type: math-reviewer）
├── scripts/                    # 绘图工具箱（顶层）
│   ├── plot_style.py           # 期刊风格统一样式（7 套配色）
│   └── figure_audit.py         # 图表自检（子问题覆盖/空文件）
├── assets/                     # 算法资源库 + 绘图模板
│   ├── README.md              # 算法快速索引（7 大类，按题型匹配）
│   ├── 01-优化算法说明.md
│   ├── 02-预测类算法说明.md
│   ├── 03-评价类算法说明.md
│   ├── 04-图论与网络分析算法说明.md
│   ├── 05-统计分析与数据处理算法说明.md
│   ├── 06-综合类算法说明.md
│   ├── 07-机器学习算法说明.md
│   ├── 期刊配色方案.md        # 7 套期刊配色使用规则
│   └── figure-templates/       # 11 个论文级科研绘图模板（render_template.py）
├── references/                  # 各阶段说明文档
│   ├── roles/                 # 角色说明文件夹
│   │   ├── 指导教师说明.md    # 指导教师工作细则（全程答疑+阶段门禁审查）
│   │   ├── 建模手说明.md      # 建模分析阶段工作细则
│   │   ├── 编程手说明.md      # 代码实现阶段工作细则
│   │   └── 论文手说明.md      # 论文撰写阶段工作细则
│   ├── Outstanding Thesis/    # 优秀论文资源库
│   │   ├── CUMCM/             # 国赛优秀论文（20 篇）
│   │   │   └── 标签索引.md    # 按题型/算法/年份/写作检索
│   │   └── README.md          # 论文索引
│   ├── 国赛论文模板.md       # 国赛（CUMCM）专用论文模板（中文，≤20页，摘要≥300字 ≤1000字）
│   ├── 常见错误与避坑指南.md   # 竞赛常见错误与避坑指南
│   ├── 论文模板.docx          # Word 版模板（只读参考；论文产出用 Markdown）
│   ├── 摘要写作/               # 摘要写作方法学（93 篇语料 + 方法论/模板/误区/清单/案例）
│   │   └── 摘要写作方法论.md   # 入口：两阶段闭环 + 9 条原则
│   └── AI使用报告/            # AI 工具使用声明与 AI 使用报告（Markdown 产物）
│       └── README.md          # 模块入口（触发/流程/红线/门禁）
└── tools/                      # 附带的子skill 目录（含各自 SKILL.md 与脚本）
    ├── docx/                   # Word 读取（只读；本 skill 不产出 docx）
    ├── pdf/                    # PDF 文档读取/处理
    ├── xlsx/                   # Excel 表格读取/处理
    ├── paper_search/           # OpenAlex 学术论文搜索
    └── review/                 # 门禁自动检查脚本（check_review.py）
```

## 🧮 算法覆盖

| 类别          | 算法数量 | 代表算法                                                                                     |
| ------------- | -------- | -------------------------------------------------------------------------------------------- |
| ⚙️ 优化算法 | 15       | 线性规划、遗传算法、PSO、模拟退火、鲸鱼优化、麻雀搜索、多目标优化                            |
| 📈 预测算法   | 11       | 灰色预测、ARIMA、神经网络、Prophet、LSTM、XGBoost/LightGBM、时空预测                         |
| ⭐ 评价算法   | 11       | AHP、TOPSIS、熵权法、灰色关联、DEA、区间数评价、改进TOPSIS                                   |
| 🕸️ 图论网络 | 6        | 最短路径、最大流、MST、匹配问题                                                              |
| 📊 统计分析   | 9        | K-Means、层次聚类、DBSCAN、SOM、GMM、PCA、因子分析、CCA、NMF                                 |
| 🎲 综合算法   | 6        | 蒙特卡洛、排队论、博弈论、马尔科夫链、微分方程                                               |
| 🤖 机器学习   | 10       | 随机森林、AdaBoost、孤立森林、CNN、RNN/LSTM、Transformer、GNN、强化学习、集成学习、SHAP/LIME |

## 🏆 适用竞赛

- 🇨🇳 全国大学生数学建模竞赛 (CUMCM)
- 🎓 研究生数学建模竞赛
- 📚 其他数学建模竞赛和项目

---

## 📋 更新日志

### 🍴 Fork 版本 (2026-05)

> 本项目 Fork 自 [XiaoMaColtAI/math-modeling-skill](https://github.com/XiaoMaColtAI/math-modeling-skill)，在此基础上进行改进和优化。

- 🔄 迁移至独立仓库 [ZSLlearn/CUMCM-skill](https://github.com/ZSLlearn/CUMCM-skill)
- 🏆 专用于全国大学生数学建模竞赛（CUMCM），移除美赛（MCM/ICM）相关内容
- 🛠️ 持续改进和功能增强

---

### v2.0 (2025-02)

#### ✨ 重大更新：论文AI味去除系统

针对AI生成论文容易被检测工具识别的问题，本次更新在 `references/roles/论文手说明.md` 中加入了完整的**去AI味写作指南**，基于Wikipedia的"Signs of AI writing"研究整理：

**七大类AI痕迹识别与去除：**

1. **内容模式去AI化**

   - 消除"标志着/重要的是/关键作用"等过度强调词汇
   - 去除"独立报道/专家认为"等模糊归因
   - 避免"不仅...而且..."等公式化平行结构
   - 删除"突破性的/令人惊叹的"等广告式宣传语
2. **语言语法规范化**

   - 控制"此外/关键的/深入探讨"等AI高频词汇使用
   - 避免"拥有/具有"等复杂结构替代简单系动词
   - 破除强行分组的"三法则"套路
   - 消除同义词过度替换（"模型/算法/方法/方案"循环）
3. **写作风格真实化**

   - 减少破折号和粗体的过度使用
   - 避免内联标题垂直列表（**准确性：** 95%）
   - 删除表情符号和装饰性元素
   - 用具体数据替代模糊积极结论
4. **数学建模论文专用规范**

   - 禁用"深入探讨/充分展示/具有重要意义"等空泛表达
   - 用"准确率达到95.6%，比基准方法高8.2%"替代"结果令人振奋"
   - 要求每句话都有具体数据或信息支撑
   - 承认复杂性和局限性，注入真实分析思考

**完整自查清单**（论文手必须遵守）：

- [ ] 是否使用了AI高频词汇？
- [ ] 是否过度使用破折号、粗体？
- [ ] 是否有"不仅...而且..."结构？
- [ ] 是否强行将内容分成三组？
- [ ] 是否有模糊的"专家认为"？
- [ ] 是否有公式化的"挑战与展望"？
- [ ] 每句话是否都有具体数据支撑？

---

#### 🛠️ 专业子 Skill 概览

| 子Skill                  | 功能                      | 使用场景                       |
| ------------------------ | ------------------------- | ------------------------------ |
| 📑`tools/pdf`          | PDF文档读取、文本表格提取 | 读取比赛题目、学习优秀论文     |
| 📊`tools/xlsx`         | Excel表格处理、公式计算   | 处理题目数据、输出结果表格     |
| 🔎`tools/paper_search` | OpenAlex学术文献搜索      | 自动生成参考文献（需配置邮箱） |
| 📋`tools/review`       | 阶段门禁自动检查（可验证项） | 模型选型/数据有效性/结果可追溯/格式检查 |
| 📝`tools/docx`         | Word 文档**读取**（只读） | 读取用户提供的 .docx 输入；本 skill 不产出 docx |

**⚠️ Paper Search 配置提醒**：使用 `paper_search skill` 前需配置邮箱，详见上方【⚙️ 配置说明】部分。

**🕵️ 独立审查机制**：阶段门禁不再由指导教师"自己写、自己审"——先运行 `tools/review` 自动检查脚本获得客观报告，再由独立审查 agent（`.claude/agents/math-reviewer.md`）基于证据做对抗性审查。详见 `references/roles/指导教师说明.md` 的【🔀 门禁执行方式】。

**各角色必须正确使用对应skill：**

- 🧠 **建模手**：使用 `pdf skill` 读题目、`xlsx skill` 分析数据、`paper_search skill` 搜索文献
- 💻 **编程手**：使用 `xlsx skill` 处理Excel数据、使用公式而非硬编码
- ✍️ **论文手**：使用 Markdown 格式撰写论文、使用 `paper_search skill` 交叉验证文献
