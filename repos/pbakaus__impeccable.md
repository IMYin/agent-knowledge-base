---
title: "pbakaus/impeccable"
date: 2026-11-26
repo: "pbakaus/impeccable"
commit: "2fc5e14"
tags:
  - agent-skills
  - rust-cli
  - design-linter
  - anti-slop
  - multi-harness
  - ux-critique
summary: "由 20 个 Rust Crate 单体引擎驱动的跨 22 种 Agent 平台设计系统与反模式检测框架，融合 62 条确定性规则、双智能体隔离评审与实时编辑钩子。"
domain: "agent"
verdict: "Rust多包引擎跨22端反AI味校验，配双Agent互审"
summary_en: "20-crate Rust engine delivering cross-22-harness design linting with 62 deterministic anti-slop rules, dual-agent critique, and live edit hooks."
visibility: "public"
---

# pbakaus/impeccable

> 仓库地址：https://github.com/pbakaus/impeccable · 审计版本：`pbakaus/impeccable@2fc5e14` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向跨终端 AI 编码助手（Claude Code、Cursor、Codex、Antigravity、Gemini CLI、GitHub Copilot、OpenCode、Devin 等 22 种宿主）的全栈前端设计品味引擎与确定性质量护栏系统。
- **相比常规做法解决的关键痛点**：
  1. **用确定性代码引擎 + 编辑期实时钩子消除“口头约束失效”**：大模型在长对话中极易遗忘 Prompt 里的反 Slop 要求，`impeccable` 将 62 条反模式与设计系统偏离检测下沉到 Rust 原生二进制与 WASM 扩展，在 `PostToolUse` / `Stop` 钩子自动拦截。
  2. **用“概念种子抽签 + 双智能体盲评”打破模型审美趋同与锚定偏见**：强制通过 `concept-seed` 从受众文化世界随机指派视觉方向与挑战者，并在 `critique` 时隔离主观设计与机械扫描上下文，避免规则命中结果主导设计判断。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Rust（Cargo Workspace 20 个 Crate，引擎 `v0.1.31`）+ JavaScript/TypeScript（Bun + Node 技能编译器、浏览器端注入脚本与测试套件，技能包 `v4.11.1`）+ WASM（共享检测规则至浏览器扩展与页内遮罩）。
- **关键目录树与职责划分**（`pbakaus/impeccable@2fc5e14`）：
  - `skill/`：单一真源技能目录，包含 `SKILL.src.md`、24+ 个子命令参考文档 `reference/*.md`、5 个独立评审/制作子智能体定义 `agents/*.md`、跨平台 Shell 启动器 `scripts/impeccable` 与页内实时模式脚本 `scripts/live-browser*.js`。
  - `crates/`（共 20 个 Rust Crate）：
    - `foundation/`：62 条内置反模式注册表 `ANTIPATTERNS`、12 条即时拦截清单 `IMMEDIATE_TIER_RULES` 与泛滥字体/阈值常量。
    - `core/`、`html/`、`browser/`、`detect/`：手写 CSS 级联解析、静态 HTML 检测、无头 Chrome CDP 像素对比度与动效胶片抓取引擎。
    - `hook/`：跨宿主 `PostToolUse` / `Stop` / Cursor `preToolUse` 钩子、编辑频次防抖缓存与未落地补丁投影扫描器。
    - `context/`、`live/`、`comp/`、`comp-verbs/`：上下文加载、`DESIGN.md` 索引、实时变体热插拔服务器、视觉稿像素/字体一致性比对。
    - `cli/`、`skills/`、`agents/`、`mcp/`、`wasm/`、`xtask/`：统一 CLI 路由器、跨宿主安装器、MCP stdio 服务与 WASM 打包任务。
  - `scripts/`：单源多端编译系统（`build.js`、`lib/transformers/providers.js`、`lib/transformers/factory.js`、`token-budget.json`）。
  - `.claude/`、`.cursor/`、`.agents/`、`.gemini/`、`plugin/` 等：由 `bun run build:release` 自动生成的 22 宿主分发产物（`AGENTS.md#L28-L33`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **零 Node 依赖启动器与单二进制 CLI 路由架构**（`Cargo.toml#L1-L55`, `skill/scripts/impeccable#L1-L182`, `#L252-L323`, `crates/cli/src/main.rs#L14-L35`, `crates/cli/src/router.rs#L66-L348`）：
   - 全仓库 20 个 Rust Crate 统一编译为单个 `impeccable` 原生二进制（`Cargo.toml#L1-L35`）。技能脚本 `skill/scripts/impeccable` 采用纯 POSIX `sh` 内建字符串操作以规避 Windows/高频 Hook 下的子进程开销（`#L35-L45`），按 `$IMPECCABLE_BIN` → 同目录 `bin/<os>-<arch>/impeccable` → `~/.impeccable/bin/impeccable` → 版本固定缓存 → `PATH` 顺序探测（`#L109-L181`）。
   - 为避免与已退役的 3.x npm CLI 冲突，启动器调用 `engine-probe` 握手验证返回 `"impeccable-engine <version>"`（`skill/scripts/impeccable#L27-L33`, `crates/cli/src/router.rs#L142-L145`）；首次下载二进制前强制核验 `engine-checksums.txt` SHA-256（无匹配校验和直接 fail-closed 拒绝下载），验证通过后写入 `<cached>.verified` 摘要+字节数印章，使后续编辑 Hook 热路径无需重复哈希（`skill/scripts/impeccable#L163-L178`, `#L256-L322`）。
   - `crates/cli/src/router.rs#L123-L348` 在单一进程内路由 `context`、`detect`、`foundations`、`critique-storage`、`audit-storage`、`concept-seed`、`serve-question`、`motion-capture`、`comp-spec`、`comp-diff`、`font-match`、`hook`、`hook-before-edit`、`live*` 与 `mcp` 等全部指令。

2. **单源 22 宿主编译管线、Token 硬预算与 AI 文案拦截**（`scripts/lib/transformers/providers.js#L18-L264`, `scripts/lib/transformers/factory.js#L17-L320`, `crates/skills/src/providers.rs#L10-L82`, `scripts/token-budget.json#L1-L103`, `scripts/build.js#L46-L126`, `#L256-L347`）：
   - `providers.js` 精确建模 22 个宿主的差异化元信息与目录契约（与 Rust 侧 `crates/skills/src/providers.rs#L10-L82` 对齐）：例如 Claude Code 受限于上下文技能清单 1% 字符预算且 `allowed-tools` 会阻塞非交互会话，故单独启用精简 `claudeCodeDescription` 并省略 `allowed-tools`（`providers.js#L38-L45`）；Antigravity 的技能在 `.agent/skills/` 但 Hook 清单必须放在 `.agents/hooks.json`（`hooksManifestDir: '.agents'`，`#L204-L218`）；Muse 仅支持用户级 `workspace/custom-skills/`（`#L233-L249`）。
   - `factory.js` 将同一份 `skill/agents/*.md` 编译为 4 种原生子智能体格式（Codex `.toml`、Claude/Grok `.md`、GitHub Copilot `.agent.md`、Cursor 带 `readonly` 与 `is_background: false` 的 `.md`），并为无子智能体能力的宿主拼接 `DEGRADED_PREAMBLE` 生成 `reference/degraded/*.md` 内联回退文件（`factory.js#L20-L22`, `#L108-L237`）。
   - `token-budget.json` 在构建期对每个单文件与典型工作流设定硬字节上限（`SKILL.src.md <= 12,750B`、`polish` 组合加载 `<= 27,250B`、`critique` `<= 43,250B`、`hook-clean <= 400B`）；`scripts/build.js#L46-L126` 校验全仓文档中的命令与规则计数防止漂移，`validateProse`（`#L256-L347`）在构建期拦截用户向文案中的破折号（`—` / ` -- `）以及 `load-bearing`、`seamless`、`robust`、`delve`、`elevate`、`empower`、`tapestry` 等 20 条 AI 套话。

3. **4 种访客模式、防趋同视觉世界生成与核心子命令协同**（`skill/SKILL.src.md#L35-L93`, `skill/reference/routing.md#L7-L24`, `skill/reference/new-work-world.md#L5-L15`, `skill/reference/critique.md#L6-L120`, `#L235-L276`, `skill/reference/critique-rubric.md#L43-L496`, `skill/reference/polish.md#L29-L105`, `skill/reference/audit.md#L7-L157`, `skill/reference/bolder.md#L5-L33`, `skill/reference/quieter.md#L15-L89`）：
   - **表面模式路由（Modes）**：按访客意图而非产品类型划分 4 类模式——`Persuade`（营销/着陆页，强调强烈主张）、`Operate`（应用界面/控制台，扫描效率与克制优先）、`Read`（文档/长文，理解优先）、`Experience`（画廊/作品集，作品退居前台界面退后，`SKILL.src.md#L35-L45`）。无参调用 `/impeccable` 时，`routing.md#L11-L23` 先调用 `impeccable signals` 与 `impeccable detect --json`，依据有无 `DESIGN.md`、近期 `critique` 评分与 Git 脏文件动态推荐 2–3 个命令。
   - **视觉世界构建与随机发牌防收敛**：`new-work-world.md#L7-L15` 要求在写代码前先排除品类惯性套路（the rut），从受众文化世界中推导跨越至少 3 个材质家族的 7 个视觉系统，再强制运行 `impeccable concept-seed --scope direction --mode <mode>` 抽签选定主方向与目录挑战者（Challengers）。被淘汰的挑战者需向主方向“捐赠”一条系统纪律（donation，如网格密度或克制调色原则，而非搬运局部样式），随后通过 `serve-question` 启动本地 HTTP 决策面板供用户拍板或按 `safer`/`bolder` 寄存器重抽（`#L11-L15`）。
   - **双智能体反锚定 `critique` + 指纹联动 `polish`**：
     - `critique.md#L6-L43` 规定必须将 **Assessment A**（基于 `critique-rubric.md` 中的 Cowan `<= 4` 项工作记忆法则、8 项认知负荷检查表、Nielsen 10 项启发式 `0–4` 分制及 `Alex`/`Jordan`/`Sam`/`Riley`/`Casey` 5 类真实走查画像）与 **Assessment B**（`impeccable detect --json` + `live-server` 页内注入或 Electron CDP 9222 采样）交给**两个互不可见的独立子智能体**执行，防止确定性扫描结果先入为主地锚定主观设计判断；若无子智能体工具，必须显式在首行打印 `⚠️ DEGRADED: single-context (<reason>)`（`#L9`, `#L137`）。
     - 报告输出到对话后，调用 `critique-storage write` 连同文件精确字节指纹与趋势读数存入 `.impeccable/critique/`（`#L235-L275`）；后续 `polish` 通过 `critique-storage latest --json` 读取尚未过期的 P0/P1 待办列表，按“阻塞任务 → 缺失状态 → 信息架构漂移 → 视觉动效一致 → 代码清理”五步精修，清零后调用 `critique-storage close` 闭环（`polish.md#L29-L48`, `#L99-L105`）。
   - **`audit` 与 `bolder` / `quieter` 双向校准**：`audit.md#L11-L87` 侧重代码与标准可验证度（无障碍、性能、令牌化、响应式含 `dir="rtl"` 逻辑属性与 WCAG 2.5.8 触控热区、实现完整性五维共 20 分）；`bolder.md#L7-L25` 严禁通过叠加特效或新字体/新色变大胆，要求复用原有系统最强特征并通过“去文案骨架测试（Skeleton Test）”；`quieter.md#L50-L89` 则给出量化收敛手段——色彩饱和度降至 `70–85%`、强调色限 `10%`、彩色背景上的灰字改为背景同色系深色、字重降级 `900→600`、位移幅度收窄 `40px→10–20px` 并改用 `ease-out-quart`。

4. **62 条确定性反模式引擎、数值设计底线与双阶段 Hook**（`crates/foundation/src/registry.rs#L14-L683`, `#L850-L890`, `crates/foundation/src/constants.rs#L84-L246`, `skill/reference/craft-floor.md#L9-L50`, `skill/reference/typeset.md#L44-L74`, `skill/reference/animate.md#L50-L97`, `crates/hook/src/hook.rs#L61-L540`, `crates/hook/src/before_edit.rs#L45-L259`）：
   - **内置 62 条规则注册表**（`registry.rs#L852` 单元测试断言 `ANTIPATTERNS.len() == 62`）：涵盖 4 层检测引擎（`regex`、`static-html`、`browser`、`visual`，`#L685-L690`）并支持第三方 `RulePack` 扩展（ID 冲突即 panic 拒绝，`#L725-L762`）。关键机械规则与阈值包括：
     - **排版与字体**：`OVERUSED_FONTS` 同时封堵旧世代（Inter/Roboto/Open Sans/Lato/Montserrat）与新世代 AI 默认波（Fraunces/Instrument Sans/Instrument Serif/Geist/Geist Mono/Mona Sans/Plus Jakarta Sans/Space Grotesk/Recoleta），并通过 `is_brand_font_on_own_domain` 仅对所属官方域名豁免（`constants.rs#L85-L162`）；主标题与正文比低于 `1.25×` 报 `flat-type-hierarchy`；正文行宽须在 `45–75ch`（超 ~80 字符报 `line-length`）、行高 `< 1.3x` 报 `tight-leading`、正文 `< 12px` 报 `tiny-text`；功能性 UI 文字 `< 11px` 报 `undersized-ui-text`（即使写进 `DESIGN.md` 字号表也不豁免，`registry.rs#L514-L522`）；全面禁止标题上方眉标（`kicker-above-heading` / `hero-eyebrow-chip`）；破折号仅在单页达到 `>= 8` 个且密度约 `1/500` 字符时作为 advisory 触发（`constants.rs#L205-L209`）。此外 `typeset.md#L69-L74` 指出必须在按钮内层 `display: block` `<span>` 上设 `text-box: trim-both cap alphabetic`（直接设在 `inline-flex` 按钮上对匿名弹性子项无效）。
     - **色彩、容器与动效**：拦截紫蓝/暗底青霓虹（`ai-color-palette`）、渐变字（`gradient-text`）、无主见米白底（`cream-palette`）、零偏移彩色发光阴影与径向聚光灯（`dark-glow` / `radial-halo` / `radial-spotlight-glow`）、圆角卡片单侧色条（`side-tab` / `border-accent-on-rounded`）、嵌套卡片（`nested-cards`）、细边框加宽柔阴影的幽灵卡片（`gpt-thin-border-wide-shadow`）以及多顶点 `clip-path` 假造有机轮廓（`organic-clip-path`，提示改用真实透明通道图片，`registry.rs#L164-L172`）。动效遵循四档时长（`100–150` / `150–300` / `300–500` / `500–800ms`），悬停位移施加于子元素防指针边缘闪烁（`.card:hover .card-surface`，`animate.md#L63-L66`），并通过 `impeccable motion-capture` 采样正常态与 `--reduced-motion` 胶片条交由冷启动 `impeccable-motion-reviewer` 验收（`#L85-L97`）。
   - **分级实时 Hook 降噪架构**：`hook.rs#L292-L420` 在 `PostToolUse` 阶段只实时报告 `IMMEDIATE_TIER_RULES` 中的 **12 条**低误报高价值规则（`broken-image`、`text-overflow`、`body-text-viewport-edge`、`low-contrast`、`gray-on-color`、`tiny-text`、`gradient-text`、`dark-glow` 及 4 条 `design-system-*` 漂移检查，`registry.rs#L665-L682`），其余规则延后至回合结束的 `Stop` 钩子深度扫描；当单文件连续编辑次数超过 `EDIT_COUNT_THRESHOLD` 或带有实时变体标记时自动静默（`hook.rs#L277-L308`），并针对 Cursor 强制裁剪超 `10,000` 字符的反馈（`#L61`, `#L163-L168`）；兼容旧版 Cursor `preToolUse` 的 `before_edit.rs#L120-L259` 甚至能把尚未落盘的 `old_string/new_string`、`tee`、heredoc 与 Python `write_text` 投影成完整虚拟文件后再跑静态 HTML 检测。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **上下文预算工程化**：通过 `token-budget.json` 把常用子命令组合加载的总字节数锁死（如 `polish` 组合 `<= 27.25 KB`），防止技能文档膨胀挤爆模型工作记忆。
  - **严格的反锚定与防刷屏机制**：`critique` 隔离评审与静态扫描双代理；Hook 仅在写时阻断 12 条确定性规则并做会话去重与次数熔断，兼顾防走偏与开发流畅度。
  - **真实指纹追踪**：`critique-storage` 与文件精确字节指纹绑定，实现“重改即自动关闭过期积压、未改可无缝续修”的无 Git 依赖状态管理。
- **局限、隐含假设与潜在坑点**：
  - **原生二进制体积与跨宿主维护成本**：维护 20 个 Rust Crate、WASM 与 22 份宿主适配需要复杂的版本校验与发布流水线，若用户环境无网络或离线沙箱未预装二进制，`impeccable` 启动器将受限于下载校验步骤（需预先配置 `IMPECCABLE_BIN`）。
  - **复杂视觉世界流程的交互开销**：`new-work-world.md` + `serve-question` + 决策预览图生成（`visualize.md`）链路较长，对于只需要快速修一个组件的轻量任务如果不走 `routing.md` 窄路径容易引入过重流程。
  - **Tauri 等无 CDP 桌面容器的盲区**：`critique.md#L107` 明确指出 macOS WKWebView / Linux WebKitGTK Tauri 应用无法暴露 DevTools CDP 9222 端口，此时视觉与像素对比度评估会退化为纯静态源码检查。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. 复用 `registry.rs` 的规则分层思路：把 `IMMEDIATE_TIER_RULES` 类确定性、低误报规则放入编辑期 `PostToolUse` 钩子即时纠偏，将启发式/审美争议规则保留给回合末 `Stop` 审计或人工审校。
  2. 在内部设计评审 Agent 中直接移植 `critique.md` 的双上下文隔离模式（盲审体验 + 静态扫描分离）与 `token-budget.json` 字节预算门禁。
  3. 移植 `providers.js` + `factory.js` 的单源多宿主编译架构，解决同时向 Claude Code、Codex、Cursor、Antigravity 与 Copilot 分发技能和 Hook 清单时的格式差异。
- **关联 Pattern**：[anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md) · [agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md) · automated-motion-and-loudness-qa
