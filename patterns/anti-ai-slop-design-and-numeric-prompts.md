---
title: "反 AI Slop 审美门禁、防收敛发牌与物理数值提示词体系（Anti-AI-Slop & Numeric Prompting）"
date: 2026-11-26
tags:
  - pattern
  - anti-slop
  - design-systems
  - prompt-engineering
  - oklch
  - gsap
  - visual-linting
summary: "用物理/摄影/版式精确数值（10-Pebble、>=170 px 主角、45-75ch、OKLCH 色偏中性色）替代空洞形容词，结合有状态主题发牌（.hallmark/log.json）与概念种子、5 步减法测试、Floor/Reflex/Finish 分级 Linter + pixelBehind 像素校验与 GSAP/Lenis 单时钟清理根除前端与视频产物的模板化 AI 味。"
sources:
  - "../repos/pbakaus__impeccable.md"
  - "../repos/Nutlope__hallmark.md"
  - "../repos/MengTo__Skills.md"
  - "../repos/google-gemini__demolab.md"
domain: "frontend"
verdict: "用物理数值契约、有状态发牌与像素验收根除 AI 模板味"
summary_en: "Eliminates templated AI slop via numeric visual contracts (OKLCH, 45-75ch), stateful theme dealing, 5-step subtraction, and pixelBehind linting."
visibility: "public"
---

# 反 AI Slop 审美门禁、防收敛发牌与物理数值提示词体系（Anti-AI-Slop & Numeric Prompting）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 由编码 Agent 生成网页、着陆页、设计系统组件、交互动效（GSAP/Lenis）或代码驱动视频分镜与排版（React/HTML/Three.js）。
  - 发现模型反复产出“紫蓝渐变 + 暗底青霓虹 + 标题上方小眉标（Eyebrow） + 三栏图标卡 + 暖米色配衬线 + 慢速推镜/发光球体”等高度趋同的“AI 味”界面或影片。
- **什么时候不该用（过度设计信号）**：
  - 内部纯 CLI/后台工具调试页面或需要高度遵循企业既有组件库规范的 CRUD 表单（强行启用 `hallmark` 全套营销页 House Rules 会与后台密度冲突，应仅保留通用无障碍、对比度、生命周期防泄漏与去装饰原则）。

## 问题本质

- 大模型在缺乏精确物理尺度、有状态历史记忆和机械阻断钩子时，会沿着训练语料均值坍缩到默认审美模板：用抽象形容词（`"modern"`、`"premium"`、`"smooth"`）触发固定套路；不同次生成互相趋同；且口头 Prompt 禁止事项在长上下文后半程极易被遗忘或通过静态假对比度逃逸。
- 本模式以**数值石子（Numeric Pebbles）规范输出空间 → 有状态发牌打破收敛 → 5 步减法剔除冗余 → 分级静态+像素渲染门禁兜底 → 框架动效单时钟防泄漏**五层闭环替代玄学调优。

## 标准解法与最小实现骨架

### 1. 用物理、摄影与版式数值取代主观形容词（Numeric Pebbles）

借鉴《Fable 5.2 Motion Playbook》（`2026-11-26`）的 **10-Pebble** 提示词结构（`SUBJECT`、`TIME`、`PALETTE`、`TYPE`、`SHOTS`、`EASING`、`HOLDS`、`BANS`、`QA`、`LOOP`）以及 [`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md)、[`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md)、`remotion-dev/skills@a3f4098` 的硬化数值底线：

| 模糊形容词 / 常见退化 | 精确数值替换与硬约束（2026-11-26 实证） | 来源锚点 |
|---|---|---|
| `"premium"`（全屏高亮反光） | 物理材质 `roughness 0.38, clearcoat 0.35`；Web 调色限制单强调色视口面积 `< 5%`（`> 8%` FAIL） | Fable 5.2 Playbook · `hallmark` `gates.md#L62` |
| `"cool"`（整画面蓝光） | 主光色温 `key 3200 K`、轮廓光 `rim 7500 K`；中性灰/纸面禁用 `#000`/`#fff`，朝主色相注入 `0.005–0.018` OKLCH 色度 | Fable 5.2 Playbook · `hallmark` `craft.md#L22-L24` |
| `"modern"`（廉价慢速推镜） | 明确焦距 `35 mm / f/2.8`（房间）、`50 mm`（动作）、`85 mm`（面部浅景深并实时跟焦）；1080p 主角实测宽 `>= 170 px`（群像 `>= 95 px`）；禁用虚假缩放推拉与甩镜 | Fable 5.2 Playbook |
| 排版与可读性底线 | Web 正文 `>= 16 px`（UI 功能字 `>= 11–12 px`）、行宽 `45–75 ch`、行高 `>= 1.3`、标题/正文比 `>= 1.25×`（`1440 px` 下 `h2 >= 40 px`）、最多 `2` 字体族/`<= 3` 字重；1080p 视频标题 `>= 84 px`、正文 `>= 44 px`、安全边距 `>= 80–100 px`、停留 `0.3 s/词 + 0.5 s`；`text-box: trim-both cap alphabetic` 须写在按钮内层 `display: block` `<span>` 上 | `hallmark` `layout.md#L5-L101` · `impeccable` `registry.rs#L514-L522` · `typeset.md#L69-L74` · `remotion-dev/skills` `video-layout.md#L4-L9` |
| 默认字体与 AI 装饰封堵 | 封禁 `Inter`/`Space Grotesk`/`Fraunces`/`Instrument Serif`/`Geist` 等泛滥默认波（除非归属官方域名）；禁标题上方眉标 Eyebrow/Kicker；禁卡片嵌套、圆角单侧彩条、渐变动效球体、渐变字与纯 `CSS` 剪裁伪有机多边形 | `impeccable` `constants.rs#L85-L162`、`registry.rs#L164-L172` · `hallmark` `gates.md#L81-L130` |

### 2. 有状态反收敛发牌与文化世界构建

- **持久化避重发牌**（[`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md)，`skills/hallmark/scripts/theme.mjs#L129-L268`）：
  - `theme.mjs deal` 结合提示词 TF/DF、持久化盐 `.hallmark/salt` 与最近 3 次记录 `.hallmark/log.json`，硬性屏蔽刚用过的主题与相同的 `paper/display/accent` 三轴组合，强制候选方案视觉拉距最大化。
  - `theme.mjs draw` 抽取 21 种宏观骨骼之一与 8 种 Hero 姿态之一，同时打印**本次显式禁用版式清单（`leave out this time`）**，确保同词二次生成必出差异结构。
- **文化世界与挑战者捐赠**（[`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md)，`skill/reference/new-work-world.md#L5-L15`, `SKILL.src.md#L35-L45`）：先按访客意图路由（`Persuade` / `Operate` / `Read` / `Experience`），推导跨越 `>= 3` 个材质家族的 7 个视觉系统，运行 `impeccable concept-seed` 抽签并令被淘汰方案向胜出方向“捐赠”一条系统纪律（如网格密度或克制配比，而非堆砌样式）。

### 3. 五步减法测试（Removal Test）与反 Slop 审计

来自 [`MengTo/Skills@8b526e8`](../repos/MengTo__Skills.md)（`no-ai-design-slop/SKILL.md#L74-L96`、`ARTICLE.md#L255-L282`），严禁猜测作品是否 AI 所写，而是针对 `Generic AI SaaS`、`Card apocalypse`、`Motion theater`、`Fake sophistication`、`Reference mismatch`、`Polish before truth` 6 类根因簇逐元素执行 **Removal Test**：
1. **精确命名模式**（如“特性卡片右上角装饰徽章”）；
2. **陈述它承担的不可替代产品职责**；
3. **在脑中或代码中暂时抹除该元素**；
4. **若信息层级与扫描清晰度反而提升，直接删除**；
5. **仅当产生实质信息损失时做最小修正——绝对禁止用新增特效去补偿删掉的装饰**。

强化与收敛同样依赖减法：[`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md) 的 `bolder.md` 要求通过无文案骨架测试而不准加新字体/新特效；`quieter.md#L50-L89` 将色彩饱和度压至 `70–85%`、字重从 `900→600`、位移幅度收窄至 `10–20 px`。

### 4. 分级静态 Linter + 无头浏览器像素实测验证

- **四级门禁与热路径降噪**：
  - [`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md) 划分 `Floor`（不可豁免硬底线，含禁 Eyebrow、每 `900px` 约 80 词上限等 House Rules）/ `Reflex`（可在 CSS 前 40 行写入 `/* Hallmark · waive <id> · <守卫证据> · <不少于24字符页面专属理由> */` 具名豁免，连豁 3 次报警）/ `Finish` / `Ledger`（`gates.md#L5-L48`）。
  - [`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md) 在 62 条 Rust 规则（`registry.rs#L14-L683`）中仅挑选 **12 条高信噪比确定性规则**放入编辑期 `PostToolUse` 钩子实时拦截（`IMMEDIATE_TIER_RULES`，含 `broken-image`、`low-contrast`、`tiny-text`、`gradient-text`、`dark-glow` 等，并配高频编辑静默熔断器，`hook.rs#L292-L420`），其余美学检查延后到回合结束的 `Stop` 钩子；并在构建期 `validateProse` 屏蔽用户向文案中的破折号与 20 条 AI 套话（`scripts/build.js#L256-L347`）。
- **像素穿透真实对比度与焦点环校验**（`hallmark` `sloplint.mjs#L87-L750` + `sloplint-render.mjs#L42-L78,#L214-L251,#L375-L536`）：
  - 静态解析器支持原生嵌套 CSS 与 `cn/clsx/twMerge/cva` JSX 扫描。
  - 无头 Chrome 在 8 个断点（`320..1920 px`）实跑：**`pixelBehind`** 在渐变/图片遮罩上临时把文字前景置 `transparent` 并采样真实像素 RGB 中位数复核 WCAG 对比度；**`pixelsAroundRing`** 连续发送 16 次 `Tab` 键抓取控件外环像素，校验 `:focus-visible` 焦点环对比度 `>= 3:1`；同时对比 `1440 px` 与 `375 px` 防止移动端悄然隐藏 `>= 40` 词或挤丢表格列，并以 `--before` / `--kept`（`.hallmark/before.json`）防止改版删丢原有表单与事件处理器。

### 5. GSAP 生命周期防泄漏 + Lenis 单时钟与屏外零空转

综合 `greensock/gsap-skills@aed9cfd` 与 [`MengTo/Skills@8b526e8`](../repos/MengTo__Skills.md)：
- **免费商用纠偏**：Webflow 收购后原 Club GSAP 全部插件（`SplitText`、`MorphSVG`、`DrawSVG`、`ScrollSmoother`、`Flip`）100% 免费，直接 `npm install gsap` 并从 `gsap/SplitText` 导入，**严禁生成带私有 Token 的 `.npmrc`**。
- **生命周期与结构红线**：React 必须用 `useGSAP(fn, { scope })` 并将交互回调包裹 `contextSafe(fn)`（`gsap-react/SKILL.md#L24-L111`）；Vue/Svelte 分别在 `onUnmounted`/`onMount` 清理 `ctx.revert()`；`ScrollTrigger` 严禁挂在 Timeline 子补间，不可混用 `scrub` 与 `toggleActions`，`pin` 容器不动画自身而动画子元素，横向 `containerAnimation` 驱动补间**必须设 `ease: "none"`**，叠加 `from()` 后继必设 `immediateRender: false`，`SplitText({ autoSplit: true })` 须在 `onSplit(self)` 中 `return` 动画实例；优先动画 `x/y/scale/rotation/autoAlpha`（归零设 `visibility: hidden`），复用 `gsap.quickTo()` 驱动指针跟随，用 `gsap.matchMedia()` 处理 `prefers-reduced-motion`（内部勿再套 `gsap.context()`）。
- **Lenis 单时钟同步与屏外暂停**：在 Lenis 与 Locomotive Scroll 间只装其一，并通过单一 GSAP 主循环驱动：

```javascript
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);

// 文本拆分无障碍保底：原文挂在父元素 aria-label，仅拆纯文本节点（绝不拆 <a>/<em>），视觉块设 aria-hidden="true"
// 屏外零空转：IntersectionObserver (threshold: 0.01) 为离开视口的区块加 .is-offscreen 暂停 CSS/WebGL RAF（offscreenRunningCount: 0）
```

### 6. 模型特性校准型纯提示词 Skill vs 机械验证门禁（2026-11-29）

针对同一问题，[`google-gemini/demolab@6a5e364`](../repos/google-gemini__demolab.md)（`skills/gemini-frontend-design/SKILL.md`，245 行 / 15,982 B，低于 `hallmark` `<= 19 KB` 压缩阈值）展示了**纯 Markdown 模型校准路径**：全仓零可执行脚本、零运行时依赖，将单文件预算全部用来打断 Gemini 4 默认审美怪癖（`README.md#L27-L29`）——点名封杀 `"artisanal"`/`"warm"` 触发的暖米白+赤陶红及暗板岩+紫霓虹（`#L30-L37`）、强制按信息形态分流首屏（新闻/文档/仪表盘/控制台/工具/极简简历禁套 `100vh` 营销 Banner，`#L84-L91`）、封杀 `50/50` 分栏与底部 KPI 条并限 `<= 25` 词辅助文案 + 1 个主 CTA（`#L92-L106`）、最多 `2` 字体族并用 `tabular-nums` 替代第 3 个等宽字体（`#L55-L58`）、正文严格 `3` 档字号且首屏禁 `< 13px`（`#L64-L73`）、`<= 65ch` 行宽（`#L79`）、`140ms–240ms` `cubic-bezier(0.22, 1, 0.36, 1)` 禁 `ease-in`/`transition: all`（`#L159-L169`）、全形状非交互徽章/胶囊与 `.eyebrow` 眉标/破折号/虚假 `"LIVE"`/`01` 编号全面禁用（`#L173-L203`），并为无生图或无浏览器工具提供内联 SVG/跳过截屏的降级路径（`#L149-L151`, `#L236`）。

对照 [`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md) 与 [`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md)，纯提示词路径存在三项结构性边界：
- **零机械门禁与无状态记忆**：无 `sloplint`/`PostToolUse` 静态拦截、`pixelBehind` 像素对比度/`375px` 防阉割实测、`OVERUSED_FONTS` 黑名单与 `.hallmark/log.json` 跨轮避重发牌；README 宣称的 `67%` / `75%` 盲测胜率在仓内无脚本/评测集可复现，长对话后半段或跨模型（Claude/GPT）迁移仍依赖末尾文字自检（`#L207-L245`）。
- **拉丁中心规则在连写/RTL/CJK 上的脆性**：社区未合入 Open PR `#3`（`@mlubbad`，明确区分于 `main@6a5e364`）实证指出 `SKILL.md#L79-L80` `-0.02em` ~ `-0.05em` 展示字距（及 `#L131-L133` `<svg><textPath>`/拆字动效）会打断阿拉伯语 OpenType 连笔成形，`#L101-L102` `0.9–1.0` 紧行高会裁切阿拉伯语/印地语/CJK 大标题升部与变音符（建议改用 `1.2–1.35`），且缺 `margin-inline`/`text-align: start` CSS 逻辑属性与 `<bdi>` 隔离。
- **推荐混合配方（Hybrid Recipe）**：在 Gemini 4 / Antigravity 轻量页面中，用 `demolab`（按 `--skill` 单选，若涉 CJK/RTL 必须先显式覆盖行高为 `1.2–1.35`、禁连写负字距并补逻辑属性）充当 **~16 KB 零成本模型先验层**；进入生产级界面，必须在其后叠加 `hallmark`（`theme.mjs deal/draw` + `sloplint.mjs` + `sloplint-render.mjs`）或 `impeccable`（`concept-seed` + `PostToolUse` 12 条即时规则 + 双代理盲审 `critique`）完成机械验收。

## 反模式与常见踩坑

- **手写 `splitWords` 清空 `textContent` 破坏富文本链接**：直接覆盖 `el.textContent = ""` 会抹掉标题里的 `<em>` 与 `<a href>`；须保留行内语义元素并仅包装文本节点。
- **堆砌 `NEVER/MUST` 与把全部 62 条规则放在每次编辑 Hook 里**：过量全大写绝对禁令令模型僵化（如 Fable 5.2 中残留 `"never retry"` 把重试率压低至 ~4/10）；高频热路径 Hook 只应拦截确定性零误报规则，避免噪声刷屏导致模型盲目回退。
- **在非品牌域硬套禁止字体、或在按钮外层错误使用 `text-box`**：`text-box: trim-both cap alphabetic` 挂在 `inline-flex` 按钮上对匿名子项无效，必须下沉至内部 `display: block` 包裹层。

## 源码锚点与参考

- 源码实例：[`pbakaus/impeccable@2fc5e14`](../repos/pbakaus__impeccable.md) · [`Nutlope/hallmark@04977e1`](../repos/Nutlope__hallmark.md) · [`MengTo/Skills@8b526e8`](../repos/MengTo__Skills.md) · `greensock/gsap-skills@aed9cfd` · `remotion-dev/skills@a3f4098`
- 2026-11-29 增补：[`google-gemini/demolab@6a5e364`](../repos/google-gemini__demolab.md)（Gemini 4 模型校准纯 Markdown Skill vs 机械门禁混合配方）
