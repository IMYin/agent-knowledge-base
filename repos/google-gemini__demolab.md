---
title: "google-gemini/demolab"
date: 2026-11-29
repo: "google-gemini/demolab"
commit: "6a5e364"
tags:
  - agent-skills
  - multi-host-plugin
  - deep-research
  - frontend-design
  - anti-slop
  - gemini-4
  - prompt-engineering
summary: "Google Gemini 团队发布的 13 文件轻量级多宿主技能插件仓（v1.1.0，Apache-2.0），仅包含 deep-research 与 gemini-frontend-design 两个纯 Markdown Skill 及 6 份跨端清单，通过单文件紧凑预算（~16 KB）与硬数值约束专门校准 Gemini 4 的并行研究与前端反模板化输出，但零可执行脚本、零静态/渲染 Linter 且未公开宣称的评测基准。"
domain: "agent"
verdict: "13 文件紧凑纯文档技能，以硬数值约束反模板但缺脚本校验"
summary_en: "13-file Apache-2.0 multi-host plugin tuning Gemini 4 research and anti-slop UI via 16KB Markdown budgets, without scripts or linters."
visibility: "public"
---

# google-gemini/demolab

> 仓库地址：https://github.com/google-gemini/demolab · 审计版本：`google-gemini/demolab@6a5e364`（`v1.1.0`） · 审计日期：2026-11-29

## 定位与解决的真问题

- **核心定位与目标用户**：Google Gemini 团队面向编码 Agent（Claude Code、OpenAI Codex、Cursor、Antigravity 以及 Vercel `skills` / Context7 `ctx7` 生态）开源的创意、前端设计与实验性技能库（`README.md#L1-L13`, `#L33-L94`；`plugin.json#L3-L5`）。与聚焦 API/SDK 正确性的 `google-gemini/gemini-skills@c4d0c62` 互补（`README.md#L98-L100`），`demolab` 专注于“把 Gemini 4 模型在通用演示与界面构建中的能力压榨到极致”。
- **相比常规做法解决的关键痛点**：
  1. **对抗 Gemini 4 模型特定的前端审美惯性（Model Quirks）**：`README.md#L27-L29` 直言“每个模型都有其独特的设计怪癖”。`gemini-frontend-design` 针对模型高频坍缩出的暖米色配陶土红、暗板岩配紫霓虹、左文右图 `50/50` 分栏 Hero、标题上方眉标（Eyebrow）、装饰性胶囊标签与底部 KPI 数据条给出逐条数值化阻断规则（`skills/gemini-frontend-design/SKILL.md#L30-L37`, `#L92-L106`, `#L173-L195`）。
  2. **规范并行子智能体的深度研究收敛行为**：`deep-research` 为主研究 Agent 设定分型扇出规模（窄题 `<= 2`、宽题 `3–5`、高思考/慢速模型压至 `2–3`）、单路搜索步数上限（`8–12` 步）、原始信源核查要求与掉队 Worker 取消策略，避免子代理无限检索或直接转述搜索摘要（`skills/deep-research/SKILL.md#L17-L21`）。
  3. **多宿主插件清单零构建直接分发**：以同一目录结构同时适配 6 大分发/安装通道，免去额外编译或运行时依赖（`README.md#L38-L94`）。

## 技术栈与核心目录结构

- **语言 / 规范 / 许可**：纯 Markdown（`agentskills.io` 规范 `SKILL.md`）+ JSON 多宿主插件清单；**零**可执行代码（无 Python/Node/Rust 脚本、无测试用例、无 CI 工作流）。全仓采用 Apache-2.0 协议（`LICENSE#L1-L202`、`plugin.json#L10`），声明非官方支持产品且不纳入 Google 开源漏洞奖励计划（`README.md#L106-L110`）。
- **完整 13 文件目录树与字节体量**（`google-gemini/demolab@6a5e364`，全仓共 13 个文件 / 777 行 / 38,728 字节）：

```text
demolab/
├── plugin.json                              # 474 B / 22 行：根插件清单（含独有 displayName）
├── .claude-plugin/
│   ├── plugin.json                          # 439 B / 21 行：Claude Code 插件清单
│   └── marketplace.json                     # 427 B / 18 行：Claude Code Marketplace 索引
├── .agents/plugins/
│   └── marketplace.json                     # 488 B / 22 行：Codex / .agents 本地插件市场索引
├── .codex-plugin/plugin.json                # 463 B / 22 行：OpenAI Codex 清单（显式声明 skills 路径）
├── .cursor-plugin/plugin.json               # 463 B / 22 行：Cursor 清单（与 Codex 清单逐字节一致）
├── .github/CODEOWNERS                       #  90 B /  2 行：默认代码所有者（4 名 Gemini 团队成员）
├── .gitignore                               # 206 B / 22 行：Python/Node/.env/OS 常规忽略规则
├── CONTRIBUTING.md                          # 2,522 B / 48 行：CLA 要求、Skill 新增模板与版权头规范
├── LICENSE                                  # 11,358 B / 202 行：Apache License 2.0 原文
├── README.md                                # 3,616 B / 110 行：评测声明与 6 通道安装指南
└── skills/
    ├── deep-research/SKILL.md               # 2,200 B / 21 行：并行多代理深度研究流程规范
    └── gemini-frontend-design/SKILL.md      # 15,982 B / 245 行：Gemini 4 前端视觉与排版全栈约束
```

## 核心实现源码级剖析（附文件路径与行号）

### 1. 6 清单跨宿主打包矩阵与同生态对照

全仓通过 6 份手写 JSON 清单与 `.github/CODEOWNERS`（`#L1-L2` 指定 `* @philschmid @osanseviero @fofr @markmcd`）完成多端注册，全部同步声明 `version: "1.1.0"`（但注意两份 `SKILL.md#L8` 内嵌的 `metadata.version` 仍为 `"1.0.0"`，存在 1 个小版本差异）：

| 清单路径 | 对应宿主 / 通道 | `version` 声明 | `skills` 路径绑定 | 独有 / 差异化 Schema 字段 | 证据锚点 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `plugin.json` | 根目录通用 / Antigravity (`agy plugin install`) | `"1.1.0"` | 隐式默认 `skills/` | 顶层 `"displayName": "Gemini DemoLab"`、`author`/`repository`/`license`/9 项 `keywords` | `plugin.json#L1-L22` |
| `.claude-plugin/plugin.json` | Claude Code 插件本体 | `"1.1.0"` | 隐式默认 `skills/` | 结构同根清单，**剔除** `displayName` | `.claude-plugin/plugin.json#L1-L21` |
| `.claude-plugin/marketplace.json` | Claude Code `/plugin marketplace add` | 顶层 `metadata.version` 与 `plugins[0].version` 均为 `"1.1.0"` | 由 `"source": "./"` 指向根包 | 使用 `"owner": { "name": "Google" }` 替代 `"author"` | `.claude-plugin/marketplace.json#L1-L18` |
| `.agents/plugins/marketplace.json` | OpenAI Codex `codex plugin marketplace add` | `plugins[0].version` 为 `"1.1.0"` | `"source": { "source": "local", "path": "./" }` | 顶层 `"interface": { "displayName" }`；插件项含 `"policy": { "installation": "AVAILABLE", "authentication": "ON_INSTALL" }` 与 `"category": "Developer Tools"` | `.agents/plugins/marketplace.json#L1-L22` |
| `.codex-plugin/plugin.json` | OpenAI Codex 插件本体 | `"1.1.0"` | 显式 `"skills": "./skills"` | 含 `author`/`repository`/`license`/`keywords`，无 `interface` 与权限声明块 | `.codex-plugin/plugin.json#L1-L22` |
| `.cursor-plugin/plugin.json` | Cursor `/add-plugin` | `"1.1.0"` | 显式 `"skills": "./skills"` | 与 `.codex-plugin/plugin.json` **463 字节逐字节完全一致** | `.cursor-plugin/plugin.json#L1-L22` |

- **与 `google-gemini/gemini-skills@c4d0c62` 及 `Unity-Technologies/unity-agent-plugin@70acf73` 的工程架构对照**：
  1. **同门孪生清单模板**：`demolab` 复用了与 `gemini-skills` 完全相同的 6 清单布局（根 `plugin.json` + `.claude-plugin/` + `.agents/plugins/` + `.codex-plugin/` + `.cursor-plugin/`），比 `gemini-skills`（`v2.8.0`，18 文件）更轻，甚至没有 `references/` 与 `scripts/`。
  2. **缺少 Unity 仓的清单防漂移与宿主校验裁剪**：`Unity-Technologies/unity-agent-plugin` 通过 `scripts/plugin-metadata.json` + `scripts/sync-manifests.mts` + CI 工作流保障多清单同步，并显式在 `.claude-plugin/marketplace.json` 中删除 `entry.version` 以消除告警、为 Antigravity 单独维护 `.antigravity-plugin/plugin.json` 并删除 `category` 字段以通过 `agy 1.4 validate --strict`；而 `demolab` 的 6 份清单全靠手工同步，在 `.claude-plugin/marketplace.json#L8,#L14` 仍保留双处 `version`，且 `.codex-plugin/plugin.json` 未携带 Unity 仓的 `interface.logo`/`requires_local_executor`/`capabilities`。

### 2. `skills/deep-research/SKILL.md` 逐行解剖（21 行 / 2,200 字节）

1. **极简 Frontmatter 与元信息**（`skills/deep-research/SKILL.md#L1-L9`）：
   - 仅定义 `name`、`description`（明确正向触发“广度调研、多角度调查、穷尽对比”与负向边界 `Do not use for simple factual lookups`）、`license: Apache-2.0` 与 `metadata`（`author: Google Gemini`、`origin: gemini-original`、`version: "1.0.0"`）。未声明 `allowed-tools` 或 `hooks`，以换取最大跨宿主兼容性。
2. **五步研究状态机与并发控制**（`skills/deep-research/SKILL.md#L11-L21`）：
   - **Step 1 定向与自适应扇出**（`#L17`）：仅在范围真正歧义时澄清；陌生主题先跑 1 次快速摸底搜索；窄问题/单事实直接作答或最多 `2` 个子代理；宽题拆解为 **`3–5` 个互不重叠的子问题**，并针对**慢速或高思考模型（slow or high-thinking models）显式收紧至 `2–3` 个**。
   - **Step 2 并行采集与降级回退**（`#L18`）：并发派生 `research` 子代理（需整页读取实时或登录态页面时启用 `browser`）；若宿主无子代理工具则退化为当前 Agent 串行执行各检索轨道。每个子代理须分配独立视角、时间范围、信源边界，以及 **`8–12` 次 Web 搜索或工具步数的预算上限**。
   - **Step 3 原始信源核验与防空转退出**（`#L19`）：要求子代理回溯一次信源而非摘抄搜索引擎 snippet；关键数字须附精确原句引文或原始输出；触及搜索预算时须直接返回“已核实的部分发现 + 剩余缺口”，严禁死循环重试。
   - **Step 4 掉队熔断与有界补漏**（`#L20`）：增量读取返回结果；当大多数子代理完成而单轨卡死时，**取消卡住的 Worker 并继续推进（straggler cancellation）**；仅当存在关键信息缺口时允许执行**最多 1 轮**定向补查，仅在“高风险或数据密集型报告”场景才再派发 1 个全新的独立验证子代理（fresh verification subagent）。
   - **Step 5 报告合成与上下文隔离**（`#L21`）：若运行期提供会话 **Artifact Directory Path**（明显贴合 Antigravity / Gemini 运行时约定），将完整报告写入该路径并在聊天窗只留简短指针与关键决策；无头运行则直接回复。文体硬编码为 **Simplified Technical English**、文内可点击行内引用、开头 **2 句话顶行摘要（2-sentence top-line summary）**，以及在信源冲突或数据缺失时必须追加 **Unresolved** 章节。
3. **宿主能力假设与缺失的运行时护栏**：
   - **隐含宿主能力假设**：假设宿主机具备可并行派发且支持中途取消的 `research` / `browser` 逻辑子代理、联网搜索/真机浏览器读取能力，以及 Artifact 目录路径注入（在仅支持单轮问答或无 `cancel` 原语的 Agent 运行时上需自行映射或降级）。
   - **缺失的确定性护栏**：① `8–12` 步搜索预算与 `3–5` / `2–3` 扇出上限完全依赖子代理自觉遵守，无运行期硬计数截断；② 无工具名绑定（未映射到具体 `search_web`/`invoke_subagent` schema）；③ **零引文校验脚本或原始出处比对器**，无法确定性核查子代理宣称的引文与 URL 是否真实存在；④ 未提供子代理标准 Prompt 模板或结构化返回 Schema。

### 3. `skills/gemini-frontend-design/SKILL.md` 逐行解剖（245 行 / 15,982 字节）

1. **体量预算与压缩安全性**（`skills/gemini-frontend-design/SKILL.md#L1-L18`）：
   - 全文件 **245 行 / 15,982 字节（~15.6 KiB）**，将所有审美方向、数值底线、禁用清单与视觉自检压缩在单文件内而不拆 `references/`。对照 [`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md) 通过 `refcheck.mjs` 强制锁定的 `<= 19,000` 字节防上下文压缩丢失线，该体积恰好留有 ~3 KB 缓冲；但略高于 [`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md) 的 `SKILL.src.md <= 12,750` 字节主入口预算。
2. **五大章节核心数值约束与 Gemini 4 怪癖校准**：
   - **§1 视觉方向、配色与排版数值铁律**（`#L20-L80`）：
     - **反模型默认色偏**（`#L30-L37`）：专门点破模型看到 *"artisanal" / "craft" / "food" / "warm"* 或复古年代词就反射性输出“暖米色/奶油底 + 铁锈红/陶土色”，以及“暗板岩 + 紫霓虹发光”的习惯。
     - **导航与令牌**（`#L38-L51`）：桌面端导航单行紧凑，品牌字标显著强于导航链；Hero 页首屏必须顶穿至 `y = 0` 的无边框顶栏之后；`:root` 或 Tailwind `@theme` 中次级文字需满足 **WCAG AA `4.5:1`** 对比度，仅设 1 个主强调色。
     - **字体数量、3 档正文字号与 `< 13px` 下限**（`#L52-L80`）：最多 **2 个字体族**，禁止为价格/倒计时/数字单独引入第 3 个等宽字体（改用 `font-variant-numeric: tabular-nums`，仅代码/文档/终端工具例外，`#L55-L58`）；明确反对“创意/消费类需求一律用衬线标题 + 通用无衬线正文”的模型反射（`#L59-L63`）；正文区严守 **最多 3 个字号层级**（仅在用户明确要求高密度仪表盘或多列表格时才放宽至第 4 档，`#L64-L69`），仅首屏 `<h1>` 与导航品牌词豁免此限制，且**首屏绝对禁止出现 `< 13px`（`0.8125rem`）字号**（`#L70-L73`）；正文与列表同字号（禁超大 `.lead` 段或缩小列表）、UI 标签用句首大写（Sentence case，禁宽字距 `ALL CAPS` 微标签）、行宽 **`<= 65ch`**、展示标题字距收紧至 **`-0.02em` ~ `-0.05em`**（`#L74-L80`）。
   - **§2 首屏形式匹配与破除 `50/50` 模板**（`#L82-L140`）：
     - **非 Hero 类场景禁止营销横幅**（`#L84-L91`）：新闻首页、博客、仪表盘、控制台、文档、目录索引、工具站、极简简历必须开屏直接进内容或工作区，绝不塞入 `100vh` 营销 Banner。
     - **封杀 `50/50` 分栏 Hero**（`#L92-L99`）：禁用“左栏 H1 + 长段落 + 按钮 + 下划线链接 + 横线 + 3–4 栏数据指标 + 右侧媒体盒”的经典 AI 模板；提供 4 种参考空间构图（居中巨型字 + 70%–92%/80%–100% 交互舞台；全屏摄影/Shader 画布 `100dvh` 顶到 `top: 0`；前景色块/抠图人物遮挡大字的 `z-index` 景深；满版海报与对角构图，`#L107-L129`）。
     - **Hero 文案与动效约束**（`#L100-L106`, `#L130-L140`）：展示大字 `clamp(3.5rem, 7.5vw, 8rem)` 配 **`0.9–1.0` 行高**，辅助说明限 **1–2 短行（`<= 25` 词）** + 1 个主行动按钮（禁底部 `3–4` 项 KPI/规格条）；动态排版（错峰、`svg textPath`、可变字重）静止态必须可见（**禁卡在 `opacity: 0`**）且响应 `prefers-reduced-motion`；第二屏以后禁止退化回“三栏卡片行”。
   - **§3 定制视觉与校准动效**（`#L142-L169`）：
     - **生图协议（`generate_image`）**（`#L144-L158`）：工具可用时每项生成 1 张独立项目相对路径资产（无工具则手写内联 SVG 或 CSS/Canvas，禁猜外部 URL 或写死本机绝对路径）；严格匹配容器比例（`16:9`/`4:5`/`3:2`/`1:1`），用 `1–3` 句朴实领域描述生成，并在构图预留负空间以替代全屏深色泥泞蒙版。
     - **交互与滚动时长**（`#L159-L169`）：交互过渡锁定 **`140ms–240ms`** 与 `cubic-bezier(0.22, 1, 0.36, 1)`，**禁用 `ease-in` 与 `transition: all`**；仅动画 `transform`/`opacity`/`clip-path`，禁止空闲上下浮动循环动画。
   - **§4 禁用 UI 与文案模式**（`#L171-L203`）：
     - **全面封杀装饰性 Chrome**（`#L173-L195`）：禁用标题上方 `.eyebrow`/`.kicker`、`ALL CAPS` 眉标、`"Location · Batch · Status"` 点分元数据行；**禁用任何形状（圆角胶囊或方框边框）的非交互式徽章/Chips/分类标签**（仅交互控件与表格/API 状态单元格除外）；禁用按钮墙（每区至多 1 个主 CTA，选项改用分段开关/Tabs/Radio/Select）与卡片套卡片；禁用非真步骤的 `01`/`02`/罗马数字编号与假 `"LIVE"` 红点/`"SCROLL"` 提示/侧边旋转字。
     - **直白用户向文案**（`#L196-L203`）：删掉 *"seamless"* / *"elevate"* / *"reimagined"* 与哲理宣言；标题以用户收益而非冷参数开头（`"Lightweight shell"` 而非 `"2.6 kg Cabin Mass"`）；禁用 `<br><em>` 拆行斜体；生成文案禁用全角破折号（em-dash）与带空格短横（spaced en-dash）。
   - **§5 交付前自检与跨视口视觉评审**（`#L205-L245`）：
     - 4 组 Checkbox 清单（`#L207-L233`）+ 浏览器闭环：启动本地 dev/HTTP server 确保 Web 字体与相对资源加载，截取**桌面端首屏 + 向下滚动后的非首屏完整视口 + `390x844` 移动端**截图，核查单行导航、滚动吸顶分离、零文本碰撞、到底部的 3 字号层级与零横向溢出后“单轮聚焦修复”（`#L235-L245`）。
3. **未合并社区 PR #3 揭示的多语种 / RTL 脆弱性**（明确区分：`main@6a5e364` **尚未合并**该 PR）：
   - 通过 `gh api repos/google-gemini/demolab/pulls/3` 核实，2026-11-27 社区提交的 Open PR `#3`（`mlubbad`，`state: open`、`merged_at: null`）指出 `main@6a5e364` 中三条以拉丁字母为中心的设计规则在阿拉伯语（`dir="rtl"`）、印度语系或 CJK 下会导致 Chromium/WebKit 渲染破损：
     1. `skills/gemini-frontend-design/SKILL.md#L80` 笼统要求展示字距 `-0.02em` ~ `-0.05em`（及 `#L132` 的 `<svg><textPath>` / tracking 动效），在阿拉伯语等连写（cursive）字体上施加非零 `letter-spacing` 会打断 OpenType 上下文连字（`init`/`medi`/`fina`）导致字母断裂；
     2. `skills/gemini-frontend-design/SKILL.md#L101-L102` 的 `0.9–1.0` 超紧行高未限定拉丁语，直接应用到阿拉伯语/印度语/CJK 大标题会裁切高升部、变音符/Hamza 与深降部（PR #3 建议对此类文字改用 `1.2–1.35`）；
     3. 当前规范未约束 RTL 逻辑属性（`margin-inline`/`padding-inline`/`inset-inline`/`border-inline-start`/`text-align: start`）与双向文本 `<bdi>`/`unicode-bidi: isolate` 隔离。

4. **与 KB 已入库前端反 Slop 标杆的四维横向对照**：

| 维度 | `google-gemini/demolab@6a5e364` | [`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md) | [`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md) | [`MengTo/Skills@8b526e8`](../repos/MengTo__Skills.md) |
| :--- | :--- | :--- | :--- | :--- |
| **实现形态与体量** | **纯 Prompt**（1 个 245 行 / 16 KB `SKILL.md`，零脚本） | Node ESM 零依赖脚手架 + `sloplint.mjs`（4,426 行）+ 无头 Chrome `sloplint-render.mjs`（1,283 行） | **20 个 Rust Crate** + WASM + 22 宿主编译器 + `token-budget.json`（`SKILL.src.md <= 12.75 KB`） | **223 个** Markdown 技能包 + `validate-skill-demos.mjs`（仅校验仓库自备 Demo） |
| **反审美趋同机制** | 仅给出 4 个示例空间方向（`#L107-L129`）+ 禁用 `50/50`/米色/暗霓虹，**无状态记忆** | `theme.mjs deal/draw` 结合 `.hallmark/{salt,log.json}` 硬避重，输出“本次禁用版式清单” | `concept-seed` 随机指派主方向与挑战者并强制原则“捐赠”（`new-work-world.md`） | `no-ai-design-slop` 5 步减法 **Removal Test** + `design-first-ui-prompting` |
| **规则强制与验证闭环** | 靠模型自觉自查（§5）与条件性截图审阅；**无静态/AST/DOM 检查器** | 70+ 编号规则（Floor/Reflex/Finish/Ledger）+ `PostToolUse` 钩子 + `pixelBehind` 像素级对比度/`Tab` 焦点环实测 + `--before`/`--kept` 防丢锁 | 62 条 Rust 规则（12 条高频进 `PostToolUse`，其余进 `Stop`）+ 双子代理隔离盲审 `critique` + `validateProse` 文案拦截 | 仅对自身 `demo/` 做分辨率/单 `h1`/`vm.Script` 检验，项目代码靠 SOP |
| **排版与字体护栏差异** | `<= 2` 字体（禁第 3 个等宽字，用 `tabular-nums`）、正文 `<= 3` 字号、首屏 `>= 13px`、行宽 `<= 65ch`、字距 `-0.02em~-0.05em`；**无禁用字体黑名单** | `>= 16px` 正文、`1440px` 下 `h2 >= 40px`、`45–75ch`、OKLCH 色偏中性灰（禁 `#000`/`#fff`）、强调色 `< 5%` 视口面积 | `OVERUSED_FONTS` 硬封 Inter/Geist/Fraunces/Space Grotesk（仅自有域名豁免）、`>= 1.25x` 阶比、功能字 `>= 11px`、`text-box: trim-both` 内层 `<span>` 坑点 | `animation-systems` 5 档动效时长、`GSAP + Lenis` 单时钟同步、`.is-offscreen` 停帧归零 |

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  1. **用 16 KB 单文件打出极高“数值信噪比”**：不堆砌多层级 `references/`，在 `15,982` 字节内把 Gemini 4 最易踩坑的具体维度（`<= 2` 字体禁用等宽价格字、正文严格 3 字号、`>= 13px` 首屏底线、`<= 25` 词 Hero、`<= 65ch` 行宽、`140ms–240ms` 动效、全形状无交互 Chip 封杀、`opacity: 0` 动效卡死防线）精确量化，完美控制在 `19 KB` 上下文压缩临界线以下。
  2. **按页面真实类型切换开屏契约**：明确划出新闻、文档、仪表盘、控制台、目录、工具、极简简历必须“开屏即内容/工作区”，从根源制止编码 Agent 无论做什么站点都先塞一张 `100vh` 巨型营销 Banner 的通病（`skills/gemini-frontend-design/SKILL.md#L84-L91`）。
  3. **多源盲审友好的降级设计**：无论 `deep-research` 的“无子代理退化为串行检索”（`#L18`）还是 `gemini-frontend-design` 的“无 `generate_image` 改手写 SVG/Canvas、无浏览器工具则跳过截屏”（`#L149-L151`, `#L236`），均显式规定无工具时的安全退路而非硬报错卡死。
- **局限、隐含假设与潜在坑点**：
  1. **仓库描述与 README 评测数据缺乏仓内实证代码支撑**：GitHub Repo 描述宣称 *"Skills, prompts, and scripts used to build and reproduce Gemini model demos"*，且 `CONTRIBUTING.md#L33` 预留了各 Skill 独立 `README.md`、精确复现 Prompt 与 `scripts/` 目录；`README.md#L23-L31` 更声称 `deep-research` 在数百次盲评获 **>90%** 偏好胜率、`gemini-frontend-design` 相比无技能获 **67%**、相比第三方前端技能获 **75%** 胜率。但截至 `main@6a5e364`，**全仓没有任何脚本、评测数据集、盲审 Prompt、对照组名称（未指明“第三方技能”是谁）或可复现 Demo**，外界无法独立复核该基准。
  2. **Gemini 4 专属调校对跨模型迁移有隐含偏差，且缺少静态兜底与防趋同**：`README.md#L27-L29` 明确指出 `gemini-frontend-design` 针对 Gemini 4 设计怪癖起草；在 Claude/GPT 或长上下文对话后半程，由于缺乏 `hallmark`/`impeccable` 式的 `PostToolUse` 钩子、`.hallmark/log.json` 历史避重发牌、`OVERUSED_FONTS` 禁用列表及双代理隔离盲审，模型仍可能悄悄退回 `Inter`/`Fraunces` 或重复生成相似版式；同时拉丁字体紧缩规则在多语种/RTL 场景下存在缺陷（待合入的 PR #3）。
  3. **未锁版本安装命令的供应链风险与清单小版本漂移**：`README.md#L42-L94` 提供的 `npx skills add`、`npx ctx7 skills install` 及各类 `marketplace add` 命令均未锁定 Commit SHA 或包版本哈希，直连拉取可变 `main` 分支（且目前尚无 CI 校验 `plugin.json` `1.1.0` 与 `SKILL.md` `metadata.version: "1.0.0"` 的版本不一致）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **Gemini 4 前端“低开销基础底线包”**：在轻量项目或无权挂载 Rust/Node Hook 的工作流中，直接引入 `skills/gemini-frontend-design/SKILL.md#L52-L80`, `#L171-L203` 的“3 档正文字号 + `tabular-nums` 禁第 3 字体 + 全形状 Chip 封杀 + 无 `50/50` 分栏”约束；若涉及多语种/阿拉伯语/CJK，务必先手工补齐 PR #3 的逻辑属性（`margin-inline`/`text-align: start`）与行高分段（`1.2–1.35`）。生产级项目则建议在此 Prompt 底线上叠加 `hallmark` `sloplint` 或 `impeccable` 钩子与发牌器。
  2. **`deep-research` 掉队熔断与步数预算协议**：将其中的“窄题 `<= 2` / 宽题 `3–5` / 高思考模型 `2–3` 分型扇出 + 单代理 `8–12` 步硬上限 + 预算耗尽交半成品不死循环 + 多数完成即取消掉队 Worker + 仅高风险再派独立核验员”直接移植到任意多代理研究编排模板，并补全工具绑定与 URL/引文核验脚本。
  3. **跨宿主 6 清单最小发布基线**：快速公开开源 1–3 个纯 Prompt 技能时，直接复用 `demolab` 的 6 份 JSON 目录布局；一旦进入多版本迭代或扩展到 `> 5` 个技能，立即升级为 `Unity-Technologies/unity-agent-plugin` 的 `plugin-metadata.json` + `sync-manifests.mts` + `Index-shape` 单一真源管线。
- **关联 Pattern**：[anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md) · google-agent-stack-protocols-and-runtimes
