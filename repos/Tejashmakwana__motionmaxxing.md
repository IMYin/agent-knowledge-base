---
title: "Tejashmakwana/motionmaxxing"
date: 2026-11-27
repo: "Tejashmakwana/motionmaxxing"
commit: "8c8ec0f"
tags:
  - agent-skills
  - motion-graphics
  - gsap
  - threejs
  - anti-slop
  - video-generation
  - design-linter
summary: "基于 53 个逐帧人类商业样片（4,288 个实测动作）提炼的第四代反 Slop 动态图形导演技能，集成 12 条实测缓动曲线、寻帧安全 GSAP/Three.js 运行时与不可辩解的 MP4/DOM 自动化门禁体系。"
domain: "frontend"
verdict: "拆解53条商业样片提炼12条曲线，配寻帧安全GSAP硬门禁"
summary_en: "Motion-director skill distilling 4,288 ad moves into 12 easing curves, a seek-safe GSAP/Three.js runtime, and automated MP4/DOM gates."
visibility: "public"
---

# Tejashmakwana/motionmaxxing

> 仓库地址：https://github.com/Tejashmakwana/motionmaxxing · 审计版本：`Tejashmakwana/motionmaxxing@8c8ec0f` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向编码智能体（搭配 HyperFrames 或原生 HTML）的商业级动态图形（Launch Films、产品宣传片、功能演示、动态排印与品牌片）全栈导演与工程技能库（`SKILL.md#L1-L163`、`docs/HOW-IT-WAS-BUILT.md#L1-L196`）。
- **相比常规做法解决的关键痛点**：
  1. **破解大模型“PPT 幻灯片式视频”与“第二阶自造套路”**：作者在复盘前代失败实验时发现，仅靠“禁止清单”会产出空洞无物的极简黑屏，而提供精选参考图画廊又会让模型把 8 个不同品牌拍成同一种个人风格作品集（`docs/HOW-IT-WAS-BUILT.md#L16-L21`, `#L118-L139`）；为此确立「创意判断（Judgment）决定拍什么，实测规律（Craft Laws）决定怎么动」的双层架构，并引入真实品牌资产采集与“遮标/换竞品即失效”测试。
  2. **用不可辩解的脚本算力杜绝“AI 自证合格”**：针对曾有小模型对一条 15 秒全黑渲染打出 `VERIFIED / CLEAN` 的严重事故（`SKILL.md#L41`, `docs/HOW-IT-WAS-BUILT.md#L134`），彻底禁止 Agent 自评“好看/通过”，要求由 `look.py`（视音频信号门禁 `G0/G2/G3`）与 `lint.mjs`（DOM 几何门禁 `G5`）输出硬指标，Agent 必须在强制交付的 `NOTE.md` 中原样引用脚本读数与逐格画面句述。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：原生 HTML/CSS + 零构建打包 GSAP 寻帧安全运行时（`runtime/motion.js`）+ 免 `importmap` 内置 Three.js r186 3D 引擎（`runtime/hero3d/hero3d.js`）+ `runtime/native-ui/`；Node.js ESM CDP 浏览器控制脚本（仅依赖本地 Google Chrome/Chromium）与 Python 3 标准库 + `ffmpeg`/`ffprobe` 审片混音管线（可选 `codex` 生图与 ElevenLabs 配音/音效/配乐）。
- **关键目录树与职责划分**（`Tejashmakwana/motionmaxxing@8c8ec0f`，共 105 个受控文件）：
  - `SKILL.md`：总控导演规范、8 条创意判断、12 条零豁免 `Never ship` 清单、12 条实测运动法则、6 道门禁表与 0–9 步生产流水线。
  - `references/`（14 份专精手册）：`judgment.md`、`idea.md`、`brand.md`、`director.md`、`world.md`、`layout.md`、`motion.md`、`transitions.md`、`type.md`、`ui-demo.md`、`close.md`、`sound-sync.md`、`slop.md`（Part 0–3 全量对抗与审片表）、`tools.md`。
  - `runtime/`：`motion.js`（纯时间函数动画内核 + `selfTest`）、`hero3d/`（Three.js 物理材质、法线波浪扰动、倒角挤出字/Logo、PMREM 柔光箱扫光与限幅 Bloom）、`native-ui/`（真比例手机与通知组件）、`vendor/gsap.min.js`、`fonts/`。
  - `library/moments.jsonl` & `scripts/precedent.py`：包含 716 条仅含规则不含第三方素材的先例数据库（156 条 `PR-*` 实测规则、53 个 `PM*` 研究片段、507 条来自 39 部人类片子的 `PL*` 规则）与轻量 TF-IDF 检索器。
  - `scripts/`：`brand.mjs`、`fetch_logo.mjs`、`render.mjs`（含 `180°` 快门多子帧平均模糊）、`lint.mjs`（`G5` 门禁）、`look.py`（`G0/G2/G3` 与音频/动作能量审计）、`mix.py`（语音包络闪避 + `-14 LUFS` 双遍归一）、`voice.py`、`sync.mjs`、`imagegen.py`（带否定词感知正则守卫的材质底板生成）、`blind_review.py`（双盲洗牌评审页）、`providers.sh`。
  - `taste/{verdicts,edits}.md`、`studies/`、`examples/{demo,3d-hero,phone,selftest}/`。

## 核心实现源码级剖析（附文件路径与行号）

1. **反 Slop 判断系统、二阶 House-Style 防范与 `precedent.py` 先例检索**（`SKILL.md#L14-L94`、`references/slop.md#L17-L121`, `#L242-L267`、`docs/HOW-IT-WAS-BUILT.md#L91-L139`、`scripts/precedent.py#L12-L182`）：
   - **一线否决的 `Never ship` 红线与第二阶套路警觉**：`SKILL.md#L28-L41` 与 `slop.md#L17-L33` 列出 12 条发现即删的缺陷——包含角落/边缘 HUD 标签与章节计数器（`"02 / SPEAK"`、`1920x1080`、角标框）、PPT 式左文右机版式、AI 味组件卡片（`"Good morning"`、`label · $value"`、Tailwind Zinc 灰、状态圆点）、名称字面联想（名称带星就画星星）、编造统计墙与三词排比营销腔、平涂纯色背景板及超过 `1.4s` 的网页页脚式尾卡。同时 `slop.md#L59-L73` 专门警示 **二阶“设计感”套路**（模型被禁止做 PPT 后往往过度纠偏为“每部片都用裁切巨字开场、每镜必用圆圈擦除、固定悬浮胶囊、`X 变 Y 变 Logo` 变形链”），并用 `Works when` 条件表（`#L242-L267`）界定仅在服务品牌核心叙事时方可破例（但 Page Chrome 永无例外）。
   - **非同质化先例检索**：`precedent.py#L112-L181` 针对镜头角色 `beat`（`hook/turn/proof/cta`）与内容载体 `content`（`ui/type/logo/number/3d`）结合 `log(1 + n / (1 + df))` 词频权重检索 `moments.jsonl`，对实测 `rule` 与 `hf` 分别给予 `+0.8`/`+0.4` 加权，并在输出阶段强制“同一匿名参考片 `film` 最多命中 1 条”（`#L170-L175`）以防抄袭单一成片。

2. **实证运动学法则：12 条聚类缓动、进退场不对称、镜头与排印量化参数**（`references/motion.md#L11-L349`、`references/type.md#L15-L324`、`runtime/motion.js#L18-L91`, `#L273-L495`）：
   - **12 条实测归一化缓动函数与极短中位时长**：对 `M913–M974` 共 50 个（排除 3 个马赛克屏）样片片段中 **4,288 个独立运动**（总样本 6.4k）逐帧反推，将 3,573 个动作聚类拟合为 12 条闭式曲线 `M.ease.*`（`runtime/motion.js#L19-L42`、`motion.md#L121-L164`），89% 人类样本 `RMSE <= 0.12`。主力并非网传一味“极速弹入”的 `snapSettle`（仅占约 8%，但占 CTA 动作 **23%**），而是平滑稳重减速的 `softLand`（`expoOut(3.41)`，12f）与 `glide`（`powerOut(1.7)`，10f）；全样本中位时长仅 **10 帧（0.33s @30fps）**，CTA 阶段辅助动效中位数更缩至 **6 帧**（`motion.md#L15-L49`）。
   - **进场减速、退场加速与多通道并行**：3,392 次位移/缩放进场对仅 584 次透明度渐变（`motion.md#L69`），要求“靠运动而非淡入登场”（Opacity 仅作 4–6f 辅助）；进场 58% 减速停靠，退场（尤其缩放与虚化退出）高频加速甩出并在峰值速度直接硬切（`accelExit` `powerIn(2.6)` 13f / `crashOut` `powerIn(3.97)` 17f，`#L50-L64`）。身份元素（Logo 3.5–3.75x、光标 1.5–5x、核心词）一律从超尺寸减速落回原位，严禁从 `scale: 0` 放大（`#L202-L218`）；全样本过冲率仅 **8.8%** 且 88% 属于晚峰值慢倾（`popOver` 在 `t=0.72` 达 `1.08`），全片最多花费 **1 次**可见弹簧（`#L89-L98`）。
   - **单镜头组、1 帧突变尾迹与模糊/时钟单一制**：全 UI 置于单一镜头容器，缩放切换采用 **1 帧突变（`0.56–0.77x`）+ 9–18f `softLand` 收尾**（`M.snap`，`runtime/motion.js#L449-L457`）、两段式推拉摇镜、2–2.4x 视差或基于对数插值的恒定倍频程指数俯冲 `M.dive`（`Math.pow(perStep, i)`，`#L467-L473`）。全片锁定单一帧时钟（平滑或 `clock: 'twos'` 偶帧量化）与单一模糊语法（首帧轴向 SVG `<feGaussianBlur>` `smear`、零模糊 `crisp steps` 或渲染期 `render.mjs --shutter 180 --subframes 8` 快门模糊三选一，`motion.md#L225-L259`）。
   - **呼吸感与反逐字打字机排印**：严禁无生命死帧（驻留 `>3f` 保持 `1–3 px/f` 线性 `M.drift`），`look.py` 输出全片平均帧间亮度差并对照人类全片中位数 **`6.8`（IQR `4.4–9.8`）** 提问“是太静了还是太闹导致看不清？”而非死板追求每帧都动（`motion.md#L102`、`HOW-IT-WAS-BUILT.md#L88`）。**严格禁止对标题使用逐字打字机动画**（`type.md#L45-L48`），标题用 `M.words` 整词按语音节奏不等距间隙（`gaps: [4, 3, ..., 6]`，`runtime/motion.js#L288`）入场并附加 `0.13–0.28s` 强调色回归墨色；`M.type`（`#L340-L407`）仅许用于产品真实输入框，用 `Intl.Segmenter` 切分字素、配合保留换行与高亮标签的 DOM 树重建及模拟真实输入停顿的 `cadence()`（空格后停 4–10f，`#L61-L91`）；`M.count`（`#L478-L495`）逐帧整数跳变且步长按 `(1 - i/N)^1.6 + 0.12` 衰减，主张用整值、产品真实数据保留零头。

3. **寻帧纯函数运行时（`motion.js` + `hero3d.js`）与全栈音画管线**（`runtime/motion.js#L105-L249`, `#L532-L557`、`runtime/hero3d/hero3d.js#L83-L214`, `#L315-L409`, `#L615-L799`、`scripts/imagegen.py#L60-L296`、`scripts/render.mjs#L196-L238`、`scripts/mix.py#L92-L332`）：
   - **双机制确定性寻帧与自检**：`motion.js` 将所有 GSAP 补间锁定为显式 `fromTo` + `immediateRender: false` 并以最早片段在 `t=0` 注册 `INIT` 初态（`#L130-L142`）；同时将显隐状态机 `VIS`（最后一条不晚于当前帧的操作生效）、`transform-origin` 排他冲突告警轨道 `ORG`、打字、计数与 3D 重绘挂载到唯一驱动属性 `clock.t` 的 setter 回调中（`#L105-L120`, `#L163-L207`），绕过 GSAP 快进跳帧时抑制常规 `onUpdate` 的陷阱。`Motion.selfTest()`（`#L532-L557`）先顺序采样 24 帧 DOM 属性与 `<canvas>` FNV-1a 像素哈希，再随机洗牌跳转并经 `total/2` 绕行回跳验证逐字节零差异（反例注入测试 `8/8` 稳定检出，`HOW-IT-WAS-BUILT.md#L148`）。
   - **免构建 3D 英雄层与外围音画工坊**：`hero3d.js` 提供 5 套物理材质配方（`chrome`、`glass`、`satin`、`iridescent`、`brandPlastic`）、液态金属切向法线波浪扰动 `addWarp`（`#L173-L214`）、倒角法线保留端面平坦的 `smoothBevel`（`#L315-L330`）、按扫光参数精确缓存的 PMREM 移动柔光箱（`#L671-L687`）与钳制高光峰值防全屏起雾的 `UnrealBloomPass`（`clamp: 6`，`#L776-L797`）。外围管线衔接：`brand.mjs` 抓取品牌主色/字体/孤立媒体截图与 `board.png`；`imagegen.py` 用带否定词剥离的正则守卫 `GUARD` 拒绝对话请求文字/Logo/UI/人像，仅允许独立工作目录并行生成材质表面与绿幕抠像透明图（`#L60-L296`）；`render.mjs` 经 Chrome DevTools 抓取并通过 `ffmpeg` 单遍 `gbrp16le,tmix` 实现 180° 快门模糊（`#L196-L228`）；`mix.py` 基于人声静音探测写 48kHz 立体声增益包络 WAV 与 `amultiply` 对配乐实现可测量 `-9 dB` 精确闪避及 `-14 LUFS / -1 dBTP` 双遍响度归一（`#L92-L332`）。

4. **双脚本诚实审片门禁（`look.py` + `lint.mjs`）及与 `Nutlope/hallmark`、`pbakaus/impeccable` 深度对比**（`scripts/look.py#L90-L395`、`scripts/lint.mjs#L56-L392`、`scripts/blind_review.py#L1-L120`）：
   - **视音频物理信号门禁（`look.py`）**：单遍流式读取 `96×54` 灰度画面统计每帧标准差/亮度变化/结构相关性，叠加 `freezedetect` 与 `window.__events` 切点交叉核验（`#L90-L188`），输出全景抽帧图 `sheet.jpg`、切前 2 帧穿帮图 `mid.jpg` 与切点三联帧 `strips.jpg`，计算 **`G0`**（非全黑/非静止/音画时长合规）、**`G2`**（禁止连续 `>3` 帧纯平空帧）与 **`G3`**（末帧静止 `<=1.4s` 且尾镜时长 `<=25%`），并审计可听区间静音尾及画面切点与音频瞬态 `±80ms` 咬合率（人类基线约 35%，`#L224-L375`）。
   - **时序双采样 DOM Linter（`lint.mjs`）**：对每个采样时刻成对寻帧 `(t, t+0.1s)`，借助 `stable()` 放行飞掠过角落的过渡帧，并在识别到圆角填充表面或 `[data-ui]` 时豁免卡片内部 chrome 规则，全局阻断 `C1–C7`（角标、宽字距大写标签、章节编号、FPS/BPM、顶底栏、眉标）、`D1`（左对齐标题+右侧媒体 PPT 版式）、`P1`（多帧单调伸长进度条）、`T1`（词中逐字增长标题）及 `V1–V5`（`"Good morning"`、`"Label · $value"`、状态圆点与 Tailwind Zinc 灰阶聚类，`#L203-L317`）；最终可生成禁用文件名线索的双盲多片对比网页 `blind_review.py`。
   - **与 `Nutlope/hallmark`（见 `repos/Nutlope__hallmark.md`）及 `pbakaus/impeccable`（见 `repos/pbakaus__impeccable.md`）的三维对比**：
     1. **媒介边界与规则反转**：`hallmark` 与 `impeccable` 面向多断点静态/微交互网页（聚焦 `320–1920px` 布局、像素穿透对比度、`:focus-visible` 焦点环、RTL 与触控区，动效限制在几百毫秒微反馈与单滚动时间轴），而 `motionmaxxing` 面向固定 `1920×1080` 时间轴电影，把网页顶底栏、左文右图排版在片中视为 `G5` 硬伤，并将 `-14 LUFS` 混音、语音闪避与切点声音卡点纳入质量门禁。
     2. **防同质化机制**：`hallmark` 与 `impeccable` 依靠事前随机发牌机制（`theme.mjs deal/draw` 历史滑窗回避、`concept-seed` + 淘汰方向纪律捐赠）强迫审美发散；`motionmaxxing` 则用真实产品抓图/真文案（`brand.mjs`）锚定专属创意，用 4,288 个实测运动曲线规范运动规律，并专门增设反二阶套路清单防止模型学会“每片必大字裁切开场”。
     3. **检查器实现与豁免尺度**：`impeccable` 以 20 个 Rust Crate 实现编辑期 `PostToolUse` 12 条即时拦截 + 双独立子代理盲评，`hallmark` 以零依赖 JS 静态解析 + 8 视口像素回填检验 + CSS Stamp 24 字符具名豁免；`motionmaxxing` 采用 `(t, t+0.1s)` 时序双采样 Chrome DOM Linter + MP4/音频解码审计，且对 `G0–G5` 执行**零豁免删除令**——任何 `FAIL` 只能删除或重构镜头，Agent 仅准在 `NOTE.md` 引用实测数字而严禁自封通过。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **数据实证纠偏直觉误区**：实测统计推翻了“AI 视频必须高能量全动”与“所有动效都要快弹入加回弹”的流行误解，给出了可直接编码的 12 条归一化曲线与 `6.8` 人类呼吸参照带。
  - **`Motion.selfTest` + 随机绕行跳帧校验**：把并行渲染器最怕的相对状态污染（如 `setTimeout`、累加偏移、未重置 `three.js` 对象）变成了 24 帧双向哈希对比的自动化单元测试。
  - **带“不可豁免 + 强制写 `NOTE.md`”的审片纪律**：将可机算门禁（`G0/G2/G3/G5`）与强迫人工/多模态眼睛逐格描述的 `G1/G4` 明确拆解，堵住模型靠写小作文绕过检查的漏洞。
- **局限、隐含假设与潜在坑点**：
  - **视觉门禁盲区**：`docs/KNOWN-LIMITS.md#L11-L13` 坦承 `lint.mjs` 只扫描 DOM，**看不见 `<canvas>`、WebGL 或生成底板图像内部烘培的文字与 HUD**；同时 `G1`（可读性）与 `G4`（单焦点）无自动化脚本，仍依赖多模态看图自觉。
  - **WebGL 与音视频工具链约束**：`hero3d` 在 Apple GPU 1080p 下约 7–11 fps，叠加 `bloom`/`dof` 及 `--shutter 180 --subframes 8` 渲染成本成倍上升且软件/硬件 GL 存在约 38 dB PSNR 色差不能混剪（`docs/KNOWN-LIMITS.md#L22-L25`）；无 ElevenLabs 或 Codex CLI 时配音与生图均不可用；`moments.jsonl` 样本偏重 3–7 秒 SaaS 宣传片，对长叙事电影泛化有限（`#L57-L58`）。
  - **状态切屏对切点计数的扰动**：`look.py` 把 `render.mjs` 导出的所有 `show/hide` 事件一并视为镜头切换，同一连续长镜头内高频显隐切换会虚高镜头数并拉偏 `G3` 末镜占比计算（`docs/KNOWN-LIMITS.md#L17-L18`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **直接植入短视频与 Remotion 管线**：`runtime/motion.js` 的 `EASE` 曲线数学公式、`cadence()` 人类停顿打字算法、`mix.py` 的语音静音检测包络闪避（`amultiply` + 实测对比验证）以及 `look.py` 的无中间图片直出 `sheet.jpg`/`mid.jpg`/`strips.jpg` + `G0/G2/G3` 检测器可直接集成到 HTML/Canvas 动效管线 与 `remotion-explainer-video`。
  2. **跨项目移植反偷懒质检框架**：参考 `scripts/lint.mjs` 的 `(t, t+0.1s)` 驻留元素几何双采样法与 `imagegen.py` 的“先剥离否定词再正向拦截禁忌词”正则守卫，提升自动化视觉资产门禁准确率。
- **关联 Pattern**：[hand-drawn-pixel-stylization-and-animation-remake-loop](../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md) · [anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md) · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md)
