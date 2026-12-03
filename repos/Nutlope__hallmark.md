---
title: "Nutlope/hallmark"
date: 2026-11-26
repo: "Nutlope/hallmark"
commit: "04977e1"
tags:
  - agent-skills
  - css-architecture
  - design-linter
  - anti-slop
  - oklch
  - visual-regression
summary: "零第三方依赖的前端设计技能与双层反 Slop 门禁系统，通过主题发牌防收敛、OKLCH 令牌脚手架、静态+像素级渲染检查器与冷启动子智能体评审消除生成感。"
domain: "frontend"
verdict: "前端反套路双层门禁：主题发牌防趋同配像素级冷审"
summary_en: "Zero-dependency frontend anti-slop system pairing anti-convergence theme dealing and OKLCH scaffolds with pixel linting and cold subagent review."
visibility: "public"
---

# Nutlope/hallmark

> 仓库地址：https://github.com/Nutlope/hallmark · 审计版本：`Nutlope/hallmark@04977e1` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Claude Code、Codex CLI、Cursor、OpenCode 等编码智能体的零依赖前端设计技能与质量门禁体系（Together AI 出品）。
- **相比常规做法解决的关键痛点**：
  1. **破解大模型“默认审美收敛”**：相同模型面对相似需求总会收敛出“紫蓝渐变 + 居中堆叠 + 眉标 + 三栏图标卡 + 暖米色配衬线”的套路；Hallmark 通过带历史构建日志回避的发牌算法强制每一轮产出结构、配色、排版各异的作品。
  2. **把抽象“好看/不糊弄”变成可机器判定的静动态门禁**：自研零依赖 CSS/JSX/Vue/Svelte/Astro 静态 Linter 与 8 视口像素级 Chrome 渲染检验器，并在重设计场景下提供不可悄然丢功能的前后快照防退化锁。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 Node.js 18+ 原生 ESM（`package.json#L1-L38` 无任何运行时 `dependencies`，无构建打包步骤）；渲染级门禁按需动态加载宿主机 `puppeteer-core` 与 Chrome；评测矩阵由 Python 3.12+ 驱动。
- **关键目录树与职责划分**（`Nutlope/hallmark@04977e1`，版本 `2.0.0`）：
  - `skills/hallmark/SKILL.md`：核心入口（被校验严格 `<= 19,000` 字节），包含 16 条不可豁免的 Floor 与 0–7 步建造流程。
  - `skills/hallmark/references/`：
    - `gates.md`：全量编号门禁字典与分级规则（Floor / Reflex / Finish / Ledger）。
    - `craft.md`、`layout.md`、`fonts.md`、`scroll-choreography.md`、`imagery.md`、`anatomy.md`：数值化排版、OKLCH 色彩、12 列网格、Hero 8 种姿态、17 种区块版式与行业页面解剖。
    - `themes/`（50 套主题 `.md` + 预览图 + `index.json`）与 `macrostructures/`（`01-bento-grid.md` 至 `21-component-playground.md` 共 21 套宏观页面骨架）。
    - `review-hero.md` & `review-finish.md`：专供无历史上下文子智能体读取的独立冷启动评审提示词。
  - `skills/hallmark/scripts/`：
    - `theme.mjs`：主题发牌（`deal`）、结构抽签（`draw`）、令牌脚手架生成（`scaffold`）、轴线冲突校验（`check`）与 Wikimedia 图库检索（`photos`）。
    - `sloplint.mjs`（4,426 行）：多框架静态反 Slop 检查器与 `--before` / `--kept` 重设计防丢锁。
    - `sloplint-render.mjs`（1,283 行）：无头 Chrome 多视口像素级渲染审计、真实背景像素对比度与 Tab 焦点环实测。
    - `refcheck.mjs` / `install.mjs` / `lint-hook.mjs`：自举一致性校验、多宿主安装器与 `PostToolUse` 实时 Floor 门禁钩子。
  - `eval/`：`judge.py` 等自动化视觉盲审评估管线。

## 核心实现源码级剖析（附文件路径与行号）

1. **四级门禁架构（Floor / Reflex / Finish / Ledger）与 CSS Stamp 契约**（`skills/hallmark/SKILL.md#L16-L38`, `skills/hallmark/references/gates.md#L5-L48`）：
   - Hallmark 将 70+ 条编号规则（退役编号如 `5, 13, 14, 21, 31, 35, 36, 43, 45, 51, 52, 57, 60, 61` 永久保留不复用以确保旧印章可追溯，`gates.md#L18`）划分为 4 个约束等级：
     - **Floor（硬底线，不可豁免）**：所有正确性/无障碍/真实性红线及 4 条严于行业平均的 **House Rules**——Gate `54`（禁用任何标题上方眉标 Eyebrow）、Gate `58`（每 `900px` 视窗约 80 词上限）、Gate `63`（禁用中点连接 `A · B · C` 与粘连箭头 `Learn more →`）及 Gate `67`（禁用 `<= 15px` 大写加字距标签，仅允许 `<= 0.04em` 追踪大写标志或配套大标题控件，`gates.md#L9`, `#L81`, `#L129-L130`）。
     - **Reflex（惯性默认，可具名豁免）**：模型最爱偷懒的模板行为（如过时字体、发光背景、固定三卡片栅格）。允许在 CSS 前 40 行头部注释写入 `/* Hallmark · waive 47b · <守卫证据> · <不少于 24 字符的页面专属理由> */` 豁免，但套话、字数不足或连续 3 次豁免同一规则将被 `sloplint` 拒绝或警告（`gates.md#L20-L31`）。
     - **Finish（`F1–F26` 精修项）**与 **Ledger（Gate `32` 跨构建防雷同记账）**：需在头部声明应答（`answered` / `dismissed`），不直接阻塞构建（`#L11-L16`, `#L177-L180`）。
   - **Pre-emit 六轴自评印章**：在真正生成与扫盘前，要求模型先在 CSS 头部填报 `P/H/E/S/R/V`（Philosophy / Hierarchy / Execution / Specificity / Restraint / Variety）1–5 分自评及最弱项修正方案（`gates.md#L34-L48`）。

2. **防同质化发牌引擎（`theme.mjs`）与 OKLCH CSS 令牌系统**（`skills/hallmark/scripts/theme.mjs#L129-L268`, `#L320-L500`, `skills/hallmark/references/craft.md#L5-L58`, `skills/hallmark/references/layout.md#L5-L101`, `skills/hallmark/references/scroll-choreography.md#L5-L94`）：
   - **双层随机发牌打破收敛**：
     - `theme.mjs deal`（`#L221-L268`）结合提示词词干 TF/DF 权重、项目本地持久盐值 `.hallmark/salt` 与最近 3 次构建记录 `.hallmark/log.json`，屏蔽近期使用过的主题名称及完全相同的 `paper/display/accent` 三轴组合（`#L245`），保证选出的 3 张备选卡视觉差异最大化（`pickFrom`，`#L129-L146`）。
     - `theme.mjs draw`（`#L158-L219`）依据内容材质（`photo|product|words`）与 10 种访客任务（`subscribe/book/visit/attend/buy/try/sign up/hire/join/listen`），为页面抽取 21 种宏观结构之一、8 种 Hero 姿态之一、导航/页脚形态，并强制输出本次**禁用**的两个版式（`leave out this time`），确保“同一提示词在同一主题下构建两次仍产出两张不同页面”。
   - **OKLCH 色彩四层与版式精确数值**：
     - `theme.mjs scaffold` 自动落地 `tokens.css` 与 `base.css`（`#L456-L500`）。禁止在 token 块外写死色值与字体（Gate `48`）；禁用纯黑 `#000` 与纯白 `#fff`（Gate `7a/7b`），中性灰与纸面必须朝主色相带有 `0.005–0.018` 色度偏置（`craft.md#L22-L24`）；默认 `Restrained` 姿态下强调色视口面积占比低于 `5%`（渲染层超过 `8%` 判 FAIL，Gate `23`，`gates.md#L62`）。
     - 页面宽度锁定 `--container: 1440px`、`--gutter: 64px`、12 列 `--gap-columns: 32px`，在 `1920px` 屏幕仅放大外侧留白而不撑大内容与列数（Gate `44d`，`layout.md#L5-L9`）；字体最多 2 家族 + 1 个单职责 Outlier 家族，全页字重 `<= 3` 个，正文 `>= 16px`（行宽 `45–75ch`），`1440px` 下副标题 `h2` 中位数 `>= 40px`（Gate `78`），禁止标题中单字斜体或局部高亮变色（Gate `38i/38iii`）。
     - `theme.mjs photos`（`#L348-L448`）基于 IDF 检索内置 Wikimedia Commons 摄影库 `photos.json`，按主题色调自动附加双色调叠加规则（`isolation: isolate` + `mix-blend-mode: multiply/lighten`，`#L320-L338`）与强制页脚署名（Gate `76`）；滚动交互每页限 1 个纯 CSS `@supports (animation-timeline: view())` 线性动画，默认必须可见（Gate `62`, `scroll-choreography.md#L5-L94`）。

3. **静态多语法解析与无头 Chrome 像素级渲染校验（`sloplint.mjs` + `sloplint-render.mjs`）**（`skills/hallmark/scripts/sloplint.mjs#L87-L750`, `#L3968-L4385`, `skills/hallmark/scripts/sloplint-render.mjs#L42-L78`, `#L170-L254`, `#L375-L651`）：
   - **静态引擎 `sloplint.mjs`**：在零依赖条件下自研嵌套 CSS 解析器（`parseCss`，`#L87-L176`）、Vue/Svelte/Astro 模板掩码器（`templateMask`，`#L245-L284`）及 JSX/TSX 伪 DOM 与 Tailwind 类名提取器（`jsxPseudo` + `classCalls`，支持静态追踪 `cn/clsx/classNames/twMerge/twJoin/cva/cx/tv` 调用中的字符串与模板字面量，`#L330-L560`）。内置 OKLCH↔sRGB 色彩转换与 WCAG 相对亮度计算（`#L640-L750`），单次遍历运行 70+ 项 `CHECKS`（`#L3968-L3976`）。
   - **渲染引擎 `sloplint-render.mjs`**：在 `[320, 375, 414, 768, 1024, 1280, 1440, 1920]` 8 个断点驱动无头 Chrome 并截取 `1280x800`、`1440x900`、`1920x1080` 首屏及 `1440`/`375` 全页长图（`#L6`, `#L170-L204`）：
     - **真实像素穿透对比度实测**：遇到透明背景、渐变或照片遮罩导致 DOM 计算对比度低于阈值时，调用 `pixelBehind`（`#L42-L78`）暂时将文字前景置为 `transparent`、截取节点矩形区域画入 Canvas 计算真实背景像素 RGB 中位数，再复核真实对比度。
     - **键盘焦点环像素比实测**：自动发送 16 次 `Tab` 键，通过 `pixelsAroundRing`（`#L214-L225`, `#L375-L446`）隐藏控件外轮廓采样环周像素，校验 `:focus-visible` 焦点环对比度 `>= 3:1`（Gate `26a`）。
     - **首屏完整性与移动端防阉割**：检查 `1280x800` 下 `h1` 与主 CTA 是否跌出首屏（Gate `44b`，`#L515-L536`）、按钮/导航文本是否意外折成多行（Gate `49a/49b`，`#L484-L513`），并对比 `1440px` 与 `375px` 文本可见性，捕获在手机端悄然隐藏 `>= 40` 词正文或横向挤出 `>= 2` 列表格列的缺陷（`F25`，`#L226-L251`）。
   - **重设计防丢功能锁（`--before` / `--kept`）**：重设计前运行 `--before` 将原站点链接、表单 `name`、事件处理器、`data-testid`、JS `querySelector` 钩子、标题、数字与截图存入 `.hallmark/before.json`；重设计后运行 `--kept` 逐一比对，凡未在 CSS Stamp 中通过 `dropped` / `reworded` 记录理由的丢失元素一律判 `FAIL`，并生成双栏并排对比页面 `.hallmark/compare.html`（`sloplint.mjs#L4173-L4330`, `sloplint-render.mjs#L278-L327`）。

4. **冷启动双阶段子智能体评审与自举一致性保障**（`skills/hallmark/references/gates.md#L237-L243`, `skills/hallmark/references/review-hero.md#L1-L20`, `skills/hallmark/references/review-finish.md#L1-L19`, `skills/hallmark/scripts/refcheck.mjs#L37-L405`, `skills/hallmark/scripts/lint-hook.mjs#L9-L48`, `eval/judge.py#L49-L70`）：
   - **先首屏、再整页的隔离评审**：Step 6 仅在写出导航和 Hero 后先跑 `--stage hero` 并启动无构建历史的子智能体读取 `review-hero.md` 评审首屏（防后文掩盖首屏软弱）；Step 7 全页建成后再由冷启动子智能体按 `review-finish.md` 逐屏滚动排查（`gates.md#L237-L243`）。
   - **知识自举与 Hook 防护**：`refcheck.mjs` 在 CI 校验 `SKILL.md <= 19,000` 字节（防止上下文压缩重挂载丢失 Step 7 指令，`#L258-L264`）、核对 `gates.md` 与 `sloplint.mjs` `TIERS` 字典完全一致（`#L220-L226`）、拦截全仓破折号（`#L190`）与幽灵 CSS Token 名（`PHANTOM`，`#L163-L185`）。`lint-hook.mjs` 则在 `PostToolUse` 4 秒超时内以 `--tier floor` 拦截硬底线违规（`#L27-L47`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **把“禁止趋同”做成带状态持久化（`log.json` + `salt`）的工程问题**：不再依赖 LLM “记住换个风格”，而是用命令行工具根据历史轴线强制屏蔽重复方案、明确给出“本次禁用版式清单”。
  - **零依赖静态 + 真实像素回填验证**：静态 JSX 伪解析能穿透 `cn()/clsx()`，而渲染层的 `pixelBehind` 与 `pixelsAroundRing` 用像素级中位数解决了渐变/图片背景对比度不可静态计算的死角。
  - **`--before` / `--kept` 重设计契约**：极其适合旧项目改版场景，确保 AI 改完颜值后不会把原有表单提交、`id`/事件绑定或重要文案删丢。
- **局限、隐含假设与潜在坑点**：
  - **严格偏向特定设计美学观点**：4 条 House Rules（彻底封杀一切 Eyebrow 眉标、禁止中点串联与箭头后缀、强制 80 词每屏、默认限制使用 Tailwind 默认色板）在营销页表现出色，但在后台密排仪表盘或特定风格客户站点上可能偏严苛（需通过 `--scope app` 或 Stamp 显式声明豁免）。
  - **仅靠静态启发式估算 JSX 动态逻辑**：`jsxPseudo` 与 `classCalls` 是轻量词法扫描而非完整 Babel/TS AST，遇到高度动态拼接的类名或跨文件 CSS 变量时仍需依赖 `--render --url` 实跑无头 Chrome 才能完全捕获。
  - **多步流水线耗时与 Chrome 依赖**：完整流程包含 pre-flight、一次提问、deal/draw、hero 独立评审、整页 render 扫盘与 finish 独立评审，在缺少本地 Chrome 或 Subagent 工具的轻量环境中渲染层与冷启动评审会跳过或降级。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. 将 `sloplint.mjs` 的 `--before` / `--kept` DOM 与事件指纹守卫机制移植到任何前端重构/改版流水线，作为“保功能改版”的 CI 卡点。
  2. 复用 `sloplint-render.mjs` 中的 `pixelBehind` 背景隐藏采样与 `Tab` 焦点环四周像素对比度实测法，补足常规 axe-core 对渐变/图上文字与自定义焦点样式的盲区。
  3. 参考 `theme.mjs deal/draw`（历史日志滑窗回避 + 显式禁用清单）与 `refcheck.mjs`（文档与代码规则表零漂移校验）管理大型 Prompt 规则系统。
- **关联 Pattern**：[anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md) · automated-motion-and-loudness-qa · [agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md)
