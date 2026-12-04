---
title: "heygen-com/hyperframes"
date: 2026-12-03
repo: "heygen-com/hyperframes"
commit: "71228e0"
tags:
  - video-rendering
  - html-to-video
  - deterministic-clock
  - chromium-cdp
  - agent-skills
summary: "HTML 优先的程序化视频渲染引擎与 Agent 技能集，通过虚拟时间垫片、13 类确定性动画适配器、CDP BeginFrame/CanvasDrawElement 捕获及静态帧去重流水线将任意网页动画稳定渲染为视频"
domain: "multimodal"
verdict: "虚拟时间垫片配 CDP 帧捕获，稳把网页动效渲染成视频"
summary_en: "HTML-first video engine using virtual-time shims, 13 deterministic animation adapters, CDP BeginFrame capture, and static-frame deduplication."
visibility: "public"
---

# heygen-com/hyperframes

> 仓库地址：https://github.com/heygen-com/hyperframes · 审计版本：`heygen-com/hyperframes@71228e0`（基线 `7c217d9` → `8a6e87f` → `4ea027e` → `61cea64` → `71228e0`，版本 `v0.9.99` → `v0.10.10+`） · 审计日期：2026-12-03（初审 2026-11-26，前次增量 2026-11-27、2026-11-28、2026-12-03）

## 定位与解决的真问题

- **核心定位与目标用户**：由 HeyGen 开源的「HTML/CSS/GSAP 即视频时间轴」渲染框架、CLI 工具链与 AI Agent 技能集（v0.9.99）。面向直接用原生 HTML、GSAP、CSS/WAAPI、Lottie、Three.js、Canvas/WebGPU 创作视频的开发者与 Coding Agent（Claude Code / Codex / Cursor）。
- **相比常规做法解决的关键痛点**：
  1. **打破框架绑定**：不需要把所有视觉重写成 React JSX（Remotion）或生成器协程（Motion Canvas）；保留原生 DOM、GSAP 时间线、CSS 动画、Web Animations API 与外部 WebGL/地图库，由运行时注入适配器统一接管时间推进。
  2. **解决真实浏览器时钟与随机源的非确定性**：通过页面注入的 `VIRTUAL_TIME_SHIM` 劫持 `Date`、`performance.now`、`requestAnimationFrame`、`setTimeout`/`setInterval` 与随机源，再配合静态 HTML Linter 阻断非确定性代码。
  3. **加速无头浏览器逐帧采集**：针对常规 `Page.captureScreenshot` 的 IPC 开销，同时实现了 Chrome `HeadlessExperimental.beginFrame` 原子帧控（含 damage 探测跳过静止帧）、实验性 `canvas.drawElementImage`（`<canvas layoutsubtree>`）硬件加速路径以及多线程 Chrome 交错采集 + 内存帧重排流式管道编码。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：TypeScript、Node.js（22+）、Puppeteer Core（CDP 直连 Chrome / `chrome-headless-shell`）、Hono（本地预览/渲染文件服务器，支持 HTTP Range）、GSAP、Acorn（解析与回写 GSAP 时间线源码）、PostCSS、FFmpeg / FFprobe。
- **关键目录树与职责划分**：
  - `packages/core/src/runtime/`：页面内沙箱运行时，含 `entry.ts`、`init.ts`（`window.__hf` 协议）、`clock.ts`（`TransportClock`）、`player.ts`、`frameSources.ts`、`filmBridge.ts` 及 `adapters/` 下 13 个时间适配器（`gsap.ts`、`css.ts`、`waapi.ts`、`lottie.ts`、`three.ts`、`animejs.ts`、`d3.ts`、`typegpu.ts` 等）。
  - `packages/engine/src/services/`：底层渲染原语，含 `frameCapture.ts`（会话与采集循环）、`screenshotService.ts`（`BeginFrame` 与 `Page.captureScreenshot`）、`drawElementService.ts`（`drawElementImage` 路径）、`parallelCoordinator.ts`（多浏览器工作池与并发估算）、`streamingEncoder.ts`（`FrameReorderBuffer` + FFmpeg `-f image2pipe`）。
  - `packages/producer/src/services/`：6 阶段渲染编排器 `renderOrchestrator.ts` 与注入虚拟时间垫片的文件服务器 `fileServer.ts`。
  - `packages/lint/src/`：静态 HTML/CSS/JS Linter（12 组规则），拦截非确定性代码、缺少可编辑 `id`、GSAP `repeat: -1` 等错误。
  - `packages/cli/src/` & `skills/` & `.claude-plugin/`：面向人和 Agent 的 CLI（`init`、`check`、`lint`、`snapshot`、`timeline`、`render`、`skills` 等）及内置 Agent Skills（如 `skills/hyperframes/SKILL.md`、`skills/hyperframes-cli/SKILL.md`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **页面级虚拟时间垫片（`packages/producer/src/services/fileServer.ts#L228-L437`）**：
   - 文件服务器在向无头浏览器提供 HTML 前注入 `VIRTUAL_TIME_SHIM`（`fileServer.ts#L228`），在页面脚本执行前完成全局时间与熵源冻结。
   - **随机源确定性化**：用基于时间的 Mulberry32 PRNG + Knuth 乘法哈希替换 `Math.random` 与 `window.crypto.getRandomValues`（`fileServer.ts#L248-L286`）；每次 `seekToTime(nextTimeMs)` 触发时调用 `reseedRngFromTime(safeTimeMs)`（`fileServer.ts#L256-L262,#L418`），确保同一帧在任意 worker 上重渲染结果一致。
   - **时钟与调度器接管**：用 `VirtualDate` 覆盖 `window.Date`、覆盖 `performance.now` 返回 `virtualNowMs`（`fileServer.ts#L301-L332`）；接管 `requestAnimationFrame` 入队并在 `seekToTime` 结尾统一 `flushAnimationFrame()`（`fileServer.ts#L288-L299,#L334-L346,#L421`）；在页面报告 `window.__renderReady === true` 后将 `setTimeout`/`setInterval` 切换到虚拟时间最小堆逻辑 `fireDueTimers(safeTimeMs)`（`fileServer.ts#L351-L408`），且在某 worker 首帧 `t > 0` 时先补跑一次 `seekToTime(0)` 以对齐从 0 开始的定时器日程（`fileServer.ts#L412-L417`）。

2. **统一渲染时钟与 13 类确定性适配器（`packages/core/src/runtime/init.ts#L5328-L5636`、`packages/core/src/runtime/clock.ts#L53-L333`）**：
   - `TransportClock`（`clock.ts#L53-L333`）统一维护播放与离线定位时间，支持音频主时钟防抖（`_elementTimeNeverBehind`）及 500ms 以上卡顿补偿（`_applyStallCorrection`）。
   - `initSandboxRuntimeModular` 注册 13 个 `RuntimeDeterministicAdapter`（`init.ts#L5594-L5617`）：`frame-source`、`waapi`、`css`、`animejs`、`lottie`、`three`、`mapbox`、`leaflet`、`google-maps`、`maplibre`、`d3`、`typegpu`、`gsap`。
   - **CSS 与 WAAPI 接管细节**：`createCssAdapter`（`packages/core/src/runtime/adapters/css.ts#L191-L212`）通过 `getAnimations()` 收集 `CSSAnimation` 并调用 `holdAnimationAt` 暂停定格在局部时间；当元素被隐藏导致无活跃 `CSSAnimation` 实例时，退回设置内联 `animationPlayState = "paused"` 与负 `animationDelay`。`createWaapiAdapter`（`packages/core/src/runtime/adapters/waapi.ts#L105-L192`）在原型上 Hook `Element.prototype.animate`，跟踪运行时动态生成的动画并对齐基准时间。
   - **离线渲染定位入口**：`transport.renderSeek(timeSeconds, options)`（`init.ts#L5491-L5521`）先通过 `resolveRenderSeekTime` 将时间量化到帧边界（`packages/core/src/runtime/player.ts#L86-L95`），再依次驱动 `clock.seek`、`seekTimelineAndAdapters`、视频帧同步、`colorGrading.redraw()`、`paintVfx()` 与运动模糊采样 `paintCaptureMotionBlur()`，并通过 `window.__hfWaitForSeekCompletion` 暴露异步等待点（`init.ts#L5632-L5636`）。
   - **自定义与沙箱帧源**：提供 `registerFrameSource` 串行排队与 `AbortSignal` 取消协议（`packages/core/src/runtime/frameSources.ts#L27-L88`），以及基于 `sandbox="allow-scripts"` 无 `allow-same-origin` 的 `iframe` 帧渲染桥 `createFilmBridge`（`packages/core/src/runtime/filmBridge.ts#L11-L125`）。

3. **六阶段编排与三路径帧捕获/流式编码（`packages/producer/src/services/renderOrchestrator.ts#L13-L34`、`packages/engine/src/services/frameCapture.ts#L5300-L6047`）**：
   - 渲染编排按 `compile -> probe -> extractVideos -> audio -> capture -> encode -> assemble` 六阶段执行（`renderOrchestrator.ts#L13-L24`）。视频素材并非在浏览器中实时播放解码，而是提前在 Node/FFmpeg 侧抽帧并在每帧捕获前注入页面，或做透明通道合成。
   - `captureFrameCore`（`frameCapture.ts#L5599-L5680`）针对环境与内容特征路由到三条采集通道：
     1. **BeginFrame 原子路径**（Linux `chrome-headless-shell`，`screenshotService.ts#L147-L206`、`frameCapture.ts#L5300-L5319`）：初始化时以 `probeBeginFrameLiveness` 检测 SwiftShader 是否会在多层合成下卡死（`screenshotService.ts#L67-L98`）；正常时先发一次无截图 `HeadlessExperimental.beginFrame` 探测 `hasDamage`，若无像素变化则直接复用 `lastFrameCache`，否则带 `screenshot` 参数抓取单帧。
     2. **CanvasDrawElement 加速路径**（本地硬件 GPU，默认禁用软件渲染与 BeginFrame，`drawElementService.ts#L66-L99`、`frameCapture.ts#L5328-L5374`、`#L5785-L6047`）：利用 Chrome 实验特性 `canvas.drawElementImage`（`<canvas layoutsubtree>`）绕过完整合成器回读，同时以 `forcePreservedDrawingBuffer` + `instrumentAcceleratedCanvases` 拦截 WebGL/WebGPU/2D canvas 防止纹理丢失或停留在首帧（`drawElementService.ts#L117-L171`）；支持 `captureFrameToBufferPipelined` 异步转码流水线与 `captureFramesBatchPipelined` 单次 CDP 批量多帧抓取，并保留首帧截图真值 `deVerifyFrames` 在异常时整段回退至截图路径（`frameCapture.ts#L365-L372`）。
     3. **标准 CDP 截图兜底路径**（`screenshotService.ts#L242-L259`）：调用 `Page.captureScreenshot`，且针对 PNG 显式关闭 `optimizeForSpeed` 以防 Chrome 快速编码器把半透明 Alpha 压成 0/255（`screenshotService.ts#L236-L241`）。
   - **静态帧预测去重与子帧运动模糊**：根据 `window.__timelines` 与剪辑切点预测静态帧集合 `staticFrames`，相邻静止帧直接复用上一帧 `Buffer` 跳过 seek 与截图（`frameCapture.ts#L5621-L5637`）；开启运动模糊时由 `captureAccumulatedFrame` 抑制事件派发并累加多子帧样本后混合输出 PNG（`frameCapture.ts#L5519-L5590`）。
   - **多浏览器并发与交错流式编码**：`parallelCoordinator.ts` 根据 CPU、系统总内存、Cgroup 限制与主进程 V8 `heap_size_limit` 自动计算 worker 数量（`computeWorkerSizing`，`parallelCoordinator.ts#L335-L350`），且禁止并行 worker 共享同一浏览器进程以避免连接池与 BeginFrame 冲突（`shouldDisableBrowserPoolForParallelWorker`，`parallelCoordinator.ts#L192-L196`）；`streamingEncoder.ts` 用 `createFrameReorderBuffer`（`streamingEncoder.ts#L91-L153`）将乱序/交错完成的并行帧重排为严格递增序列直接喂给 FFmpeg `-f image2pipe` stdin（`buildStreamingArgs`，`streamingEncoder.ts#L235-L350`）。

4. **静态 Linter 与 Agent Skill / CLI 闭环（`packages/lint/src/rules/core.ts#L912-L994`、`skills/hyperframes/SKILL.md#L18-L50`）**：
   - `lintHyperframeHtml`（`packages/lint/src/hyperframeLinter.ts#L38-L195`）包含 12 组规则，其中 `non_deterministic_code`（`rules/core.ts#L912-L994`）剥离注释与字符串字面量后正则拦截 `Math.random()`、`Date.now()`、`new Date()`、`performance.now()`、`crypto.getRandomValues()`、`crypto.randomUUID()`、`gsap.utils.random()` 及 GSAP 缓动字符串 `"random(...)"`；同时 `studio_missing_editable_id` 警告缺少稳定 `id` 的时间轴元素，保证 Studio 可编辑性。
   - **Agent 技能与 CLI**：根目录通过 `skills-manifest.json`、`.claude-plugin/plugin.json` 与 `skills/` 分发 9 套技能（核心为 `skills/hyperframes/SKILL.md` 与 `skills/hyperframes-cli/SKILL.md`），由 `packages/cli/src/commands/skills.ts#L127-L171` 固定调用 `skills@1.5.13` 并使用 `--copy --full-depth` 同步到多 Agent 目录。`SKILL.md` 强制要求 Agent 遵循 `check --json`（串联 lint + 布局/对比度审计 + 静止帧检测 `sweep_static`）、`snapshot` 抽帧看图与 `timeline move/trim/split --plan --json` 结构化剪辑。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **两层确定性防线（Static Lint + Virtual Time Shim）**：写前由 Linter 精准定位并给出 `fixHint`，跑时再以 `VIRTUAL_TIME_SHIM` 重设时间与 PRNG 种子，大幅降低第三方库或 LLM 生成代码引入的非确定性抖动。
  - **交错步长并行 + 有序重排管道（Interleaved Stride + `FrameReorderBuffer`）**：多个独立 Chrome 进程按 `frameStride` 交错抓帧，把重排缓冲区界定在 `O(workerCount)` 而非 `O(totalFrames / N)`，边抓边经 `image2pipe` 送入 FFmpeg，省去海量临时图像落盘。
  - **先验真值自检的激进优化回退**：启用实验性 `canvas.drawElementImage` 时先采集若干 `deVerifyFrames` 原生截图真值做 PSNR 校验，一旦触发丢帧或 `No cached paint record` 立即整任务回退截图路径，兼顾速度与正确性兜底。
  - **面向 Agent 的闭环反馈设计**：CLI 统一提供 `--json`、自带 `Fix:` 提示，并设计 `snapshot`、对比度建议色 `suggestedColor` 与 `history begin/undo`，让无视觉反馈的 Coding Agent 能自主闭环验收。
- **局限、隐含假设与潜在坑点**：
  - **浏览器特性依赖强**：`BeginFrame` 仅适用于 Linux `chrome-headless-shell` 且在 SwiftShader 下可能因多层合成挂起（需要 `probeBeginFrameLiveness` 探测）；`drawElementImage` 依赖带 `--enable-features=CanvasDrawElement` 的特定 Chrome 构建且不适用于 SwiftShader/无 WebGL 环境。
  - **HTML/CSS 与脚本约定有隐含边界**：禁止对 `.clip` 直接做 `display`/`visibility`/`autoAlpha` 动画（`SKILL.md#L26`），且 `VIRTUAL_TIME_SHIM` 仅在 `window.__renderReady === true` 之后接管定时器；若页面依赖外部网络流式数据或异步布局未注册进 `window.__hf.buildReady`，仍需显式就绪信号。
  - **代码复杂度集中**：`packages/core/src/runtime/init.ts`（7155 行）、`packages/engine/src/services/frameCapture.ts`（6488 行）与 `packages/producer/src/services/renderOrchestrator.ts`（6266 行）体积较大且均标记了 `fallow-ignore-file complexity`，局部状态耦合多，二次魔改心智负担较高。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **原生 HTML/Canvas/p5.js 渲染视频管线（如 HTML/Canvas 动效管线、`code-rendered-film`、HTML-to-Video 渲染管线）**：可直接抽取 `VIRTUAL_TIME_SHIM`（`fileServer.ts#L228-L437`）与 `createCssAdapter`/`createWaapiAdapter` 的思路，在不引入 React 框架的情况下用约 150 行 JS 冻结浏览器时间轴并按帧步进；同时可直接移植 `FrameReorderBuffer` + `-f image2pipe` 流式编码（`streamingEncoder.ts#L91-L350`）消除磁盘 PNG 序列 I/O。
  2. **多浏览器并发内存预算公式**：可复用 `computeWorkerSizing`（`parallelCoordinator.ts#L335-L350`）同时受限于 CPU 核数、物理内存占比及 Node V8 `heap_size_limit` 的三维并发上限模型，防止容器内 Chrome OOM。
  3. **Agent 视频创作工具链设计**：参考 `check --json`（静态 Lint + 运行时静态帧/对比度巡检）+ `snapshot` 抽帧自检工作流，显著减少 LLM 写出“黑屏/遮挡/静止 3 秒无变化”的废片。
- **关联 Pattern**：[deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md) · [hand-drawn-pixel-stylization-and-animation-remake-loop](../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md)

## 增量更新（2026-11-27 · 7c217d9 → 8a6e87f）

> 覆盖 `v0.9.100` → `v0.9.102` 共 31 个提交，聚焦渲染页退出观测与 `EPIPE` 隔离、云端渲染包体积前置校验、Studio 密封预览手势与超大帧列表防卡死、3D 图层静态 Linter 与多宿主插件同步。

1. **Chrome 退出状态竞态等待与浏览器 `stdio` 管道 `EPIPE` 隔离（#8928、#8949）**：
   - **等待真实退出码**：Chrome 的 CDP 管道常先于 Node `child_process` 的 `"exit"` 事件断开，立即读 `child.exitCode` 会误报 `unknown`。`packages/engine/src/services/openPage.ts#L3-L48,#L65-L70` 新增 `waitForExitStatus(browser)`：连接断开且 `exitCode`/`signalCode` 均为空时，监听一次 `"exit"` 事件并等待至多 `EXIT_STATUS_WAIT_MS = 500` ms（`timer.unref()`），再构造携带真实退出码/信号的 `PageTabLostError`（`openPage.ts#L16-L28`）。
   - **浏览器管道错误吸收与 CLI `EPIPE` 暴露**：针对 Puppeteer `PipeTransport.close()` 移除监听器后濒死浏览器触发未捕获 `EPIPE`/`ECONNRESET` 的问题，`packages/engine/src/services/browserManager.ts#L1066-L1085` 新增基于 `WeakSet`（`guardedBrowserPipes`）去重的 `absorbBrowserPipeErrors(browser)` 为所有 `proc.stdio` 流挂载空错误监听器，并在 `probeHardwareWebGlInfo`（`#L123,#L150`）、`launchBrowser`（`#L953,#L991`）、`forceCloseBrowserProcess`（`#L1084-L1085`）、`packages/engine/src/services/hdrCapture.ts#L26,#L270` 与 CLI `launchOwnedBrowser`（`packages/cli/src/browser/launch.ts#L3,#L171-L195`）中接入；同时 `packages/cli/src/cli.ts#L569-L575` 移除了 `uncaughtException` 内笼统捕获 `EPIPE` 调用 `handleStreamEpipe()` 的分支，使非 `stdio` 管道崩溃真实报错退出。
2. **CLI 云端渲染归档体积前置预检（上传媒体前拦截超限包，#8924）**：
   - `packages/cli/src/cloud/offload.ts` 将媒体外置拆分为纯规划 `planOffloadFile`（`#L763-L779`）与实际执行 `executePlannedOffload`（`#L781-L805`）：`uploadLargestWhileOver`（`#L1015-L1037`）先通过 `planLargestWhileOver`（`#L972-L998`）与 `projectAfterOffload`（`#L1000-L1013`，以占位 URL 模拟引用重写并剔除待替换文件）推演外置后剩余文件表，再触发新增钩子 `OffloadOptions.beforeUpload`（`#L161,#L1024-L1026`）。
   - `packages/cli/src/commands/cloud/render.ts#L846-L883` 在 `offloadMedia` 传入 `assertProjectedArchiveFits`：以每文件 `256B` ZIP 记录头和 `1024B` 尾部余量估算，接近 `DIRECT_UPLOAD_LIMIT_BYTES` 时调用 `zipWithinUploadLimit` 实测压缩体积，若仍超限则在任何媒体重编码或上传前直接抛出 `CliRuntimeError` 快速失败。
3. **Studio 密封预览群组交互、选框联动与超大帧列表保护**：
   - **消息列表长度上限校验（#8900）**：Studio 统一采用带长度上限的 `isMessageList(value, max)`（默认 `MAX_MESSAGE_LIST = 1000`，`packages/core/src/runtime/protocol.ts#L83-L98`）校验跨 `iframe` 数据。`wellFormedClips`（`packages/studio/src/player/lib/manifestClips.ts#L5,#L59-L61`）对时间轴切片设置 `MAX_FRAME_CLIPS = 100_000`，超限返回 `null` 并由 `packages/studio/src/player/hooks/previewMessageRouter.ts#L210-L214` 直接忽略；`previewChannel.ts#L264-L360` 与 `previewElements.ts#L35,#L111-L375` 同步受限，防止异常预览帧回传超大数组拖垮主界面。
   - **密封帧 `pointerrawupdate` 群组变换与选框/手柄对齐（#8912、#8919、#8921、#8931）**：`armSealedRawSteps`（`packages/studio/src/components/editor/gestureSteps.ts#L63-L85`）在按下瞬间监听原始指针步进，使密封预览下的群组拖拽（`groupDragDelta`，`packages/studio/src/components/editor/groupDragMove.ts#L69-L91`）、缩放与旋转草稿无需等待合并 `pointermove` 即时推送；`drawGroupOutline` 与 `drawSelectionOutline`（`packages/studio/src/components/editor/domEditOverlayGestures.ts#L129-L160`）联动更新群组成员框、外接框、`transformOrigin` 与裁切框，`resizeHandleLayout` / `rotateHandleLayout`（`packages/studio/src/components/editor/resizeHandleLayout.ts#L10-L42`、`DomEditSelectionChrome.tsx#L98-L126,#L285-L290`）改用 CSS `calc(...)` 随包装器尺寸自动锚定，解决旋转或极小选区拖拽时手柄滞后漂移。
   - **双向 `editingPort` 舞台测量、帧内动作持有与画布热键（#8935、#8937、#8946、#8950、#8957）**：`packages/core/src/runtime/editingPort.ts#L289-L292,#L490-L497,#L814-L821,#L872,#L964-L974,#L1045` 新增 `stage-measure`（`packages/studio/src/player/lib/previewStageMeasure.ts#L107-L135`）、单飞折叠重绘器 `previewStageDrawer`（`stage-act`，`packages/studio/src/player/lib/previewStageAct.ts#L44-L166`）、密封画布 `Delete`/方向键接管（`arm-canvas-keys`、`packages/core/src/runtime/editing/canvasKeys.ts#L465,#L506`、`packages/core/src/runtime/entry.ts#L25,#L53`、`packages/studio/src/player/lib/sealedFrameKeyboard.ts#L56-L68`）及文本失焦推送 `onTextEditAway`。
4. **静态 Linter 3D 图层规则、资源探针与多 IDE 插件清单同步（#8266、#8932、#8945、#8958）**：
   - **第 13 组 `layers` 静态规则**：`packages/lint/src/hyperframeLinter.ts#L25,#L55` 接入 `packages/lint/src/rules/layers.ts#L1-L111`（`three_d_layer_far_larger_than_stage`）。由于带 `rotateX/Y`、`rotate3d`、`translateZ`、`perspective` 等 3D 变换（排除平面 `translate3d`，`#L10-L11`）的图层会被浏览器整层光栅化而非按舞台裁剪，当像素面积超过舞台 `MAX_STAGE_MULTIPLE = 4` 倍时发出显存过载警告，并在解析 `<style>` 时自动跳过 `@keyframes` 关键帧（`#L71-L82`）。
   - **Cgroup v2 层级配额与运行时音频物化**：`packages/engine/src/services/systemMemory.ts#L112-L135` 新增 `cgroupV2CpuLimit()`，沿 `/proc/self/cgroup` 向上归并全部 `cpu.max` 取最小值以对齐 Node `availableParallelism()`；`packages/producer/src/services/render/stages/runtimeAudio.ts#L195-L276` 与 `probeStage.ts#L100,#L1002,#L1064` 在探针阶段将同源 `blob:` 与内联 `data:` 音频（单条 ≤64 MiB、总计 ≤128 MiB）写入 `compiled/__hf_runtime_audio/` 供混音使用。
   - **多宿主插件清单齐步升级至 `0.9.102`**：根目录 `plugin.json#L5`、`.claude-plugin/plugin.json#L4`、`.codex-plugin/plugin.json#L4`、`.cursor-plugin/plugin.json#L6`、`gemini-extension.json#L3` 及全部 workspace `package.json` 统一刷新至 `0.9.102`。

## 增量更新：8a6e87f → 4ea027e（2026-11-28）

> 覆盖 `v0.9.103`（`5d00306`）→ `v0.9.104`（`3e77cf2`）→ `v0.9.105`（`61392db`）→ `4ea027e` 共 60 个提交；重点完成不透明隔离（opaque-origin / sealed）预览编辑通道协议重构与安全加固、播放健康度与请求缺失遥测、确定性加载/代理边界以及 CLI / Windows / Share-Source 稳定性演进。

1. **Runtime & Core 确定性、健康遥测与首脚本注入时序（#8933、#8947、#8969、#8974、#8976、#8985、#8996、#9009、#9011、#9027）**：
   - **`frame-presented` 同步与播放健康度遥测**：`packages/core/src/runtime/editingAgent.ts#L196-L258,#L348` 新增 `"frame-presented"` 请求，先等待所有正在 `seeking` 的 `<video>` 触发 `VIDEO_SETTLE_EVENTS`（`seeked`/`error`/`abort`/`emptied`）或脱离 DOM，再通过双 `requestAnimationFrame`（`whenTwoFramesPaint`）确认完成绘制；默认超时 `FRAME_PRESENTED_LIMIT_MS = 4_000` ms，支持传入 `waitMs` 延长至 `MAX_FRAME_PRESENTED_WAIT_MS = 15_000` ms，并在 `editingPort.ts#L368-L369,#L553-L568` 中自动通过 `clientWaitPastFrameDeadline` 将客户端超时顺延 `waitMs + 1_000` ms。`packages/core/src/runtime/playbackHealth.ts#L10-L300` 配合 `init.ts#L3993,#L6525-L6550,#L6973-L6996` 以 3 秒滑窗（`choppyShare = 0.25`、`warmupSeconds = 1`）上报帧间隔 `gapP50Ms`/`gapP95Ms`/`worstFrameMs`、`over16`/`over33` 掉帧数、音频时钟步进 `mediaStepP90Ms`、卡滞媒体节点 `heldBy`（经 `watchMediaFetches` 追踪 `loadstart`）、`readMotionBlurSummary` 与 `readPreviewFrameShape`；Studio 侧在 `previewQualitySlice.ts#L71-L82,#L122-L247` 校验消费并在切换预览画质时同步清零过期的 `playbackHealth`，同时新增 `onPreviewRequestMiss`（`previewChannel.ts#L87-L132,#L252-L281`）记录 `timeout`/`rejected`/`frame-gone` 耗时。
   - **首脚本前运行时注入与布局就绪等待**：`packages/core/src/compiler/htmlDocument.ts#L413-L478` 新增 `headContentStart` / `skipProlog`（兼容 BOM、无 `<head>`、`DOCTYPE`/`<html>` 间前置脚本或注释的页面），配合 `packages/studio-server/src/routes/preview.ts#L197-L199` 的 `withPreviewRuntime` 确保预览运行时与 motion-blur 画布追踪器先于任何页面脚本加载。`packages/core/src/runtime/afterFonts.ts#L12-L48` 新增 `waitForLayout()`（`LAYOUT_WAIT_TIMEOUT_MS = 5000`，基于 `ResizeObserver` 检查 `documentElement.getClientRects().length > 0`），防止隐藏或尚未完成排版的 `iframe` 内 GSAP 将 CSS `translate` 缓存为 `none`；`packages/core/src/runtime/editing/softReload.ts#L319-L336` 的 `restoreAuthoredStyle` 在脚本重跑时无条件还原 `transform`/`translate`/`rotate`/`scale` 四属性以清除 GSAP 遗留的 `translate: none` 遮罩。
   - **Early-Stub 代理与解析器细节**：`packages/producer/stubs/hf-early-stub.ts#L307-L397,#L434-L439` 重构 `wrapTimeline`，仅在真实 timeline 对象确实定义了对应函数时才挂载 `BATCHED_METHODS`/`CHAINED_METHODS`/`ACCESSOR_METHODS`/`getChildren`/`kill`，避免 `typeof tl.timeScale === "function"` 等特性探测被代理伪造；`packages/parsers/src/postcss.ts#L3-L5` 传 `{ map: false }` 忽略样式表内的 source-map 注释，`packages/lint/src/rules/core.ts#L732-L738` 仅在 `postcss.CssSyntaxError` 时透传语法错误细节；`packages/parsers/src/compositionSize.ts#L4-L13` 导出 `compositionRootSize` 与 `renderedCompositionSize`（未配置宽高时默认 `1080×1920`）。

2. **Sealed Preview（Opaque Origin）编辑通道安全重构与画布交互（`v0.9.105` · #8954、#8956、#8959、#8961、#8962、#8963、#8968、#8992、#8993、#9000、#9003、#9005、#9007、#9008、#9014、#9016）**：
   - **通道所有权反转与原型锁定（`v0.9.105` 破坏性协议升级）**：`EDITING_PROTOCOL_VERSION` 升至 `2`（`editingPort.ts#L244`），改为由 **Studio 父页面创建 `MessageChannel`** 并仅转移 `port2` 至子帧（`createEditingPortClient`，`editingPort.ts#L960-L1050`）。子帧在 `entry.ts#L48-L49` 立即启动 `announcePageLife()` 与 `listenForEditingConnect()`，且 `runtimePort.ts#L34-L93` 在脚本评价期缓存原生 `MessageChannel`/`MessagePort`/`MessageEvent` 描述符与 `portMap`，防止页面脚本事后篡改原型或 `window.parent`（`editingAgent.ts#L396-L420` 严格校验 `event.source === parentAtLoad`、`isTrusted` 与 `markedForStudio`）。
   - **自导航隔离与无闪烁重试**：`watchStudioNavigations`（`previewChannel.ts#L47-L85`）结合运行时 `PAGE_SHOWN`/`PAGE_LEFT`（`editingAgent.ts#L426-L452` 监听 `beforeunload`/`pagehide` 及 `documentElement` 替换）作为 `gate`，仅对 Studio 首次写入 `src`/`srcdoc` 且中途未发生帧内导航的页面开放编辑通道；帧 token 过期或重试时通过 `staleTokenSwap`（`packages/studio/src/player/components/playerSwap.ts#L15-L39`、`Player.tsx#L196-L238`）在后台新建播放器就绪后再整帧替换，保持选区与编辑态。
   - **跨帧 CSS 载荷过滤与同帧拖拽 Chrome**：`cssValueCanLoad`（`packages/studio/src/utils/cssLoads.ts#L1-L25`）与 `frameStyleValue`（`previewChannel.ts#L152-L173`）阻断来自预览帧的 `\` 转义、`/*` 注释、`src()`/`image()`/`element()`/`var()`/`env()`/`attr()` 或可执行 `url()` 注入 Studio 宿主页面（仅允许 `background-image` 文本显示及闭合渐变内 `var()`）。`frameDragChrome.ts#L133-L198` 与 `dragChrome.ts#L80-L180` 在隔离帧内用 `mode: "closed"` Shadow DOM 随 `draft` 同帧绘制选框/手柄（`parseDragChrome` 限 ≤64 节点/≤32 KiB 并禁止 `url(`/`\`），同时以 `clip-path: path(evenodd, ...)` 挖空外层 overlay 对应区域，拖拽结束延迟 1 帧拆除帧内副本消除双影与闪烁；`gestureSteps.ts#L84-L119` 联合 `domEditOverlayGestures.ts#L147-L149` 消除 `rawStep` 与 `pointermove` 的重复步进。
   - **幽灵元素（Ghost）、Held Stage Act 键控与裁剪跟随**：`stageGhost.ts#L6-L71` 对切场移除元素捕获含计算样式的 HTML 快照（≤`65_536` 字节），由接收帧调用 `DOMParser` + `inertStageGhost` 剥离 `<script>`/`<iframe>`/`on*` 属性及控制符混淆的 `javascript:` URL 后以只读 `fixed` 节点复现；`stageMeasure.ts#L168-L193,#L213-L220` 以 `#` 转义 `data-hf-id` 避免纯数字 id 被误作索引路径；`stageAct.ts#L520-L552` 通过 `canvasKeys.ts#L275-L285` 的 `listenFrameKeydown` 接入 `installPreviewKeyShield`（`#L447-L492`），确保武装 `Delete`/方向键微调期间 `stageAct` 仍可优先听到帧内按键；Studio 侧由 `useSealedCanvasKeys.ts#L208-L266` 检查 `personActedJustNow()`（`navigator.userActivation?.isActive`）放行敏感动作，并单设 `onSealedCanvasCancel` / `useCompositionEscape.ts#L7-L34`（穿透 ShadowRoot `root.host`）支持无前置按压直接 `Escape` 退出嵌套合成。`resizeStartBox.ts#L6-L15` 与 `cropResize.ts#L35-L41,#L97-L192` 使隔离帧缩放同步按比例重算 `inset()` 裁切框并合并撤销栈。

3. **项目级媒体隔离、CLI / Windows / Cloud Render 与 Share-Source 演进（#8942、#8960、#8965、#8970、#8971、#8979、#8984、#8994、#8999、#9004）**：
   - **项目级媒体隔离与异步缓存读**：`packages/studio/src/player/components/thumbnailUtils.ts#L117-L155` 新增 `climbsOut` 与 `sameOriginProjectPath`，拒绝 `..` 越界路径与跨项目 `/api/` 路由；`uploadedFileName.ts#L5-L18` 允许合法连续点号文件名（仍拦截 `..`/尾部点空格/Windows 设备名）；`packages/studio-server/src/helpers/safePath.ts#L248-L274` 新增 `readProjectCacheFileAsync`（`O_NOFOLLOW` + `nlink === 1` + 无符号链接路径检查），将代理索引（`proxyCacheKey.ts#L81-L88`）、波形与预览文档读取全量移出主线程。
   - **Cloud Render 百分号转义路径兼容**：`packages/cli/src/utils/publishProject.ts#L584-L616,#L776-L799` 与 `packages/parsers/src/rewriteSubCompPaths.ts#L76-L97` 构造编码/未编码双拼写候选列表 `[filePath, slashed]`（`decodeUrlPathVariants`），解决网页写入 `%20` 等转义路径或字面含 `%` 文件名时云端打包漏收或子合成路径重写失败的问题。
   - **Windows `taskkill` 防卡死与 Chrome 版本直读**：`packages/cli/src/utils/hideChildConsoles.ts#L10-L54` 拦截 `execSync("taskkill ...")` 改为无 shell 的 `execFileSync("taskkill", args)` 并强制 `TASKKILL_TIMEOUT_MS = 5_000` ms 与 `stdio: "ignore"`，避免 WMI 挂死导致 `@puppeteer/browsers` 关闭浏览器冻结 CLI；`packages/studio/vite.chrome.ts#L77-L102` 优先读取 `chrome.exe` 旁的版本目录/清单名（`versionBesideExecutable`），命中则免拉起 PowerShell。
   - **Share-Source 本地配置隔离、云端重连与 `.hyperframesignore` 有界化**：`packages/share/src/sources/store.mjs#L53-L108` 将同步目标绑定移出项目目录，改存于用户级 `$HYPERFRAMES_CONFIG_DIR`（默认 `~/.hyperframes/source-bindings/<sha256>.json`，`O_NOFOLLOW` 读取并绑定 `directoryId` 防项目内夹带远端指向）；`packages/share/src/sources/reconnect.mjs#L13-L147`、`cli/src/commands/share.ts#L207-L250`、`cli/src/server/shareRoutes.ts#L184-L205` 与 `ReconnectProject.tsx#L9-L97` 提供移动文件夹重连云端项目流程（指纹不一致时强制 `confirmLocalFiles` 二次确认）；`packages/share/src/sourceIgnore.mjs#L33-L120` 对 gitignore 模式施加严格上限（文件 <64 KiB、≤256 条规则、每条 ≤256 字符与 ≤4 个通配组件、待测路径 ≤1024 字符/64 层）防止 ReDoS；`packages/share/src/reviewExport.mjs#L264-L320` 使 `latestExportFile` 支持异步 `Promise` 离线程查找。
   - **多宿主插件清单同步升级至 `0.9.105`**：根目录 `plugin.json#L5`、`.claude-plugin/plugin.json#L4`、`.codex-plugin/plugin.json#L4`、`.cursor-plugin/plugin.json#L6`、`gemini-extension.json#L3` 与全部 workspace `package.json` 统一刷新至 `0.9.105`（根目录另新增 `.oxlintrc.json`）。

4. **增量避坑要点（2026-11-28）**：
   - **Studio 与 Runtime 协议强绑定**：`v0.9.105` 将编辑通道升级为 `EDITING_PROTOCOL_VERSION = 2` 并反转由父页面建立端口，Studio 与 `@hyperframes/core` 预览运行时必须同升至 `0.9.105+`，混用旧版运行时会导致密封预览无法编辑。
   - **禁止预览页自导航与非法 `.hyperframesignore`**：预览文档主动导航或 `document.open()` 触发 `PAGE_LEFT` 会永久吊销当前帧编辑通道；`.hyperframesignore` 在 gitignore 模式下超过 256 条规则或出现多层复杂 `**` 通配会直接触发 `invalid_source_ignore` 中止采集，目录迁移应使用 `hyperframes share --reconnect` 而非跨项目拷贝配置文件。

## 增量演进剖析（4ea027e → 61cea64 · v0.10.10，2026-12-03）

覆盖 `v0.9.106`（`c740a50`，说明未公开发布的 `v0.9.105` 已并入本版）→ `v0.10.10`（`792b849`）→ `61cea64` 共 197 个提交；核心完成跨版本编辑握手回调与一次性票据防劫持、密封帧实时裁剪与草稿护盾、Chrome 157+ `drawable` 着色器转场合成、Media-Use 与 `heygen generate` 统一管线重构，以及基于磁盘余量的无盘流式降级。

1. **跨版本编辑通道票据握手、密封帧裁剪与实时草稿保护（#9031、#9038、#9146、#9258）**：
   - **撤销父端建连限制并引入一次性文档票据（#9038）**：针对 `v0.9.105` 改由父页面建连导致跨版本 Studio 与预览运行时无法协同的问题，`packages/core/src/runtime/editingAgent.ts#L413-L464` 恢复由子帧运行时在页面脚本执行前主动 `offerEditingPort`（保留 `answerEditingConnects` 兼容旧编辑器）。同时 `packages/studio-server/src/helpers/previewDocumentTickets.ts#L15-L110` 引入 `createPreviewDocumentTickets` 与 `withDocumentSecret`：在无早期 `on*` 事件属性与 CSP `<meta>` 拦截风险时，于同步 `<script hf-runtime-bootstrap="1">` 前后写入并立即擦除一次性秘密票据，Runtime 经 `takePreviewDocumentSecret` 随端口回传校验；`packages/studio/src/player/lib/previewChannel.ts#L73-L113` 的 `previewEditingClient` 仅接纳带匹配票据的加载首帧端口，且对不透明帧绝不回退向旧版运行时询问。
   - **密封预览裁剪测量与实时草稿豁免（#9031、#9146）**：无本地几何信息的密封替身元素在 `packages/studio/src/components/editor/DomEditCropHandles.tsx#L138-L297,#L351-L401` 通过 `useStandInStart`（绑定 `useFrameSeeks` 与选框尺寸）单飞读取 `readCropFrameStart`，并在按下手柄时由 `measurePressOnFrame` + `holdOrDrag` / `holdOrCommit` / `resumeWaitingPress` 暂存拖拽与释放直到实测框返回；同时 `packages/core/src/runtime/editingDraft.ts#L219-L227` 在 `window.__hf.draftDraws` 声明实时拖拽正在绘制的 `translate`/`size`/`rotate` 通道，使 `packages/studio-server/src/helpers/manualEditsRenderScript.ts#L138-L168` 的寻帧持久化回填主动跳过活动通道，消除缩放与旋转拖拽期间被旧状态闪回覆盖的 Bug。
   - **密封时间轴 Scrub 窗口限流（#9258）**：`packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts#L289-L310,#L485-L520` 新增 `SEALED_READ_WINDOW_MS = 200` ms 的 `latestPerWindow` 调度器——孤立消息立即读取，持续 scrub 期间每 `200ms` 窗口最多执行一次全量文档与父链复制并始终落地最新帧（解决 `#9244` 因等不到静默窗口而时间轴空白的退化）。

2. **Chrome 157+ `html-in-canvas` `drawable` 合成与批量静态帧水印修正（#9035、#9190）**：
   - **同时兼容 Chrome 155 `layoutsubtree` 与 Chrome 157+ `drawable`（#9035）**：`packages/shader-transitions/src/capture.ts#L106-L166` 与 `packages/shader-transitions/src/engineModePageComposite.ts#L138-L162,#L236-L252` 不再硬编码探测 `layoutSubtree` 属性，而是统一委托 `@hyperframes/core/html-in-canvas` 的 `htmlInCanvasForm()` 自动识别 `layoutsubtree` 与 Chrome 157+ 的 `content="drawable"` / `updateElementGeometry` 形态，并通过 `markCaptureCanvas(canvas, form)` 与 `markCaptured(clone, form)` 打标；`engineModePageComposite.ts#L83-L136,#L296-L327` 新增 `stageWithAncestors`（拷贝祖先外壳保留样式继承）、`holdAnimations`（同步克隆体 CSS 动画时间进度）与 `data:` 图片 `img.decode()` 等待，防止高版本 Chrome 转场退化成硬切。
   - **批量流水线静态去重水印同步（#9190）**：修复 `captureFramesBatchPipelined` 未同步刷新 `lastEncodeResultFrame` 导致 `clip-path` 揭示区间之后误复用前幕静态帧的问题；`packages/engine/src/index.ts#L140-L143` 导出 `clearStaticDedupAnchor` 并结合绝对帧索引单调性校验阻断跨场景或回退帧错误复用。

3. **Media-Use 技能重构与 `heygen generate` 统一管线（#7403、#9154、#9264、#9265、#9268）**：
   - **顶层动词修正与三轨媒体路由（#9265）**：`packages/cli/src/commands/media-use.ts#L132-L188,#L247-L339` 将 `reuse`/`from`/`params`/`analyze` 正式接入位置参数映射，并在 `--json` 错误路径保证仅输出单条结构化 JSON；`skills/media-use/SKILL.md#L10-L63` 明确废弃旧“Video Agent”描述，划定无成本检索（`resolve`）、本地工具与付费生成（`media-use generate`）三条通道及 `.hyperframes/credit-limit.json` 预算硬顶。
   - **HeyGen 语音/头像全面收敛至 `generate`（#9265、#9264、#9154）**：`packages/cli/src/media-use/lib/heygen-generate.mjs#L16-L205` 删除独立 `heygen-video-provider.mjs` 与 `voice-provider.mjs`，统一经 `HYPERFRAMES_CLI_ENTRY` 子进程调用 `media-use generate`，并在可读失败但可能已扣费时抛出 `failedAfterCharge` 阻断静默降级为免费本地 TTS。`packages/cli/src/heygen/generate.ts#L120-L172,#L226-L254,#L337-L484,#L619-L830` 与 `packages/cli/src/commands/media-use/generate.ts#L57-L217` 默认切至 `heygen-avatar-6`（保留 `--model avatar_iv` 与 404 回落提示），内置 `--motion` 剪辑切点拦截（`checkGuide`）、FFmpeg 时序中值/区域缩放去遮罩文字（`fillMasks` + `staleMasks` + `structured`）、严格 `pickVoice` 校验防误换音色，以及 `dropStrayStreams` 剥离口型 MP4 携带的空 `mov_text` 字幕轨。
   - **技能脚本早失败门禁（#9268）**：`skills/media-use/audio/scripts/audio.mjs#L64-L115` 等配套脚本在读取请求前先处理 `-h/--help` 与非法 flag 校验，且全行配音失败时保留既有成功音轨并非零退出。

4. **多时间轴 `keyframes`、Acorn 去注释与磁盘余量流式降级（#9036、#9197、#9223、#9241、#9259、#9266、#9177）**：
   - **全时间轴与 `<template>` 关键帧提取（#9266、#9223）**：`packages/parsers/src/gsapTimelinesAcorn.ts#L39-L174` 新增 `parseGsapTimelinesAcorn` 遍历脚本内所有 `gsap.timeline()`（累计 `.add(child, pos)` 嵌套偏移并跨时间轴分配稳定唯一 ID），配合 `packages/cli/src/commands/keyframes.ts#L122-L137,#L383-L416` 递归穿透 `<template>` 文档片段；`packages/parsers/src/compositionGraph.ts#L136-L179` 与 `packages/core/src/runtime/editing/removeElements.ts#L25-L72` 在多文件引用图谱和节点删除中防止主/子合成根被误删。
   - **进程内去注释、Linter 新规则与嵌套可见性审计（#9197、#9036、#9241）**：`packages/core/src/compiler/stripJsComments.ts#L24-L135` 改用 Acorn tokenizer 与手写 VLQ 恒等 SourceMap 原地替换注释，省去 `esbuild` 子进程启停开销；`packages/lint/src/rules/composition.ts#L1099-L1132` 拦截 parser 会拒收的 `data-duration`（如 `"2s"`、`-3`）与非法 `data-track-index`；`packages/cli/src/utils/gsapNestedVisibility.ts#L32-L71` 在 `check` 中预警“子元素继承父元素 `visibility` 后再设显形导致预览回拖穿帮”。
   - **磁盘空间感知流式回退与编码降优先级（#9259、#9177、#9114）**：`packages/producer/src/services/renderOrchestrator.ts#L4889-L4915` 联合 `packages/producer/src/services/render/stages/captureStage.ts#L183-L200` 在标定采样后校验 `calibratedDiskCaptureFits`（90% 剩余空间上限），若多 worker 存盘超限且单 worker 流式编码可用则自动切回 `workerCount = 1` 无盘直推；`packages/engine/src/services/streamingEncoder.ts#L543-L575` 在抓帧并发期下调 FFmpeg 优先级避免抢占浏览器渲染核心；`packages/core/src/runtime/hfProtocol.ts#L28-L68` 统一收拢 `window.__hf` 协议类型，`packages/cli/src/commands/clean.ts#L144-L174` 限定工件清理路径不出项目根目录。

5. **增量避坑要点（2026-12-03 · v0.10.10）**：
   - **跨版本兼容恢复，但密封页面含早执行处理器或 CSP `<meta>` 时禁用编辑**：`v0.10.8` 撤销了强制同版绑定，但带 `<html/head on*>` 内联事件或 `<meta http-equiv="Content-Security-Policy">` 的页面无法安全注入一次性票据，Studio 会允许其播放但拒绝开放编辑通道。
   - **Avatar 默认切换导致默认成本跃升**：`v0.10.5+` 将 `media-use` 默认头像引擎从 `avatar_iv` 切为 `heygen-avatar-6`（1080p 3000 credits/min），未显式传 `--model avatar_iv` 或未配置 `.hyperframes/credit-limit.json` 易产生预期外高额计费。
   - **嵌套 `visibility` 补间预览回拖穿帮**：父容器与子元素同时/先后做 `visibility: "visible"` 补间且子元素初始未独立设 `visibility: hidden` 时，导出成片正常但 Studio 回拖会露馅，应优先改用 `autoAlpha` 并在 `check` 阶段消除 `gsapNestedVisibility` 告警。

## 增量更新（2026-12-03 · 61cea64 → 71228e0）

> 覆盖 `v0.10.10` 之后共 38 个提交；重点引入面向口播剪辑的 `hyperframes auto` 全自动/分步特效与字幕管线、`#9151` 渲染启动期图像/字体防卡死守卫、并行云端分片上传锁隔离，以及 Studio 密封重载标识保留与安全过滤增强。

1. **`hyperframes auto` 口播剪辑智能加特效与字幕管线（#9260、#9277、#9281、#9286、#9290、#9293、#9299）**：
   - **双模态执行与独立沙箱包**：`packages/cli/src/cli.ts#L202` 接入 `auto` 子命令组，提供 `auto run`（`packages/cli/src/commands/auto/run.ts#L24-L105`，`--json` 按行输出 `step` / `layers` / `done` / `beat` / `error` 事件流）与 7 个离线分步命令（`read` / `parts` / `place` / `cutout` / `look` / `faults` / `finish`，统一经 `packages/cli/src/auto/stepCommands.ts#L12-L142` 分发，见 `docs/packages/cli.mdx#L2082-L2128`）；`packages/cli/scripts/build-auto-steps.mjs#L1-L39` 配合 `packages/cli/src/autoSteps.ts#L1-L68` 可将离线步骤打包为单个 Node 22 ESM 文件（通过 `HF_AUTO_CLI` 调外部 CLI 抽帧/转录）。
   - **编排管线与实时 DOM 合成**：`runSteps()`（`packages/cli/src/auto/run.ts#L59-L212`）依次完成本地音频转录/人物与手势分析（仅在特效元数据需要时局部采样手部追踪）、经 `HttpAsker` 规划与并行参数适配（`fit k`）、通过 `Cutouts`（`packages/cli/src/auto/cutouts.ts#L57-L86`，带 `stop()` 终止防空转扣费）向 HeyGen 申请带 Alpha 通道的 `matte.webm` 抠像、可选 `--look` 视觉审校自动返修，并按风格预设（`packages/cli/src/auto/preset.ts#L24-L59`、`captions.ts#L51-L70`）通过 `compose()`（`packages/cli/src/auto/compose.ts#L98-L241`）与 `layLive()`（`packages/cli/src/auto/layout.ts#L48-L80,#L290`）直接将字幕与特效层写入 `index.html`，不预先离线渲染视频。
   - **并发限流、拒绝重问与防链接安全写入**：`HttpAsker`（`packages/cli/src/auto/ask.ts#L64,#L89-L175`）自动路由至 `cutroom-api.*`（`autoBaseUrl`），通过 `Gate(OPEN_CALLS = 8)` 与 429 `Retry-After` 退避控制在单账号 16 并发上限的一半内（`packages/cli/src/auto/busy.ts#L2-L52`），遇非 JSON 或 `stop_reason === "max_tokens"` 截断携带拒绝原因重试最多 `MOST_ASKS = 6` 次；所有文件读写经 `packages/cli/src/auto/output.ts#L17-L111` 拒绝路径中的符号链接与多硬链接文件（`lstatSync` + `nlink === 1`）。

2. **渲染启动期防卡死、超时竞态修复与字体/校准稳健性（#9151、#9300、#9301、#9304、#9305、#9170、#9284、#8292）**：
   - **宿主侧计时终结图片解码与字体挂死（#9151）**：由于在 `BeginFrame` 模式下浏览器页面内部定时器会在帧间冻结，`packages/engine/src/services/frameCapture.ts#L503-L524` 新增在 Node 侧计时的 `settlesWithin()` 与 `askPage(PAGE_ANSWER_TIMEOUT_MS = 5_000)`；`decodeAllImages`（`#L2937-L2966`）追踪 `window.__hfDecodingImages`、`waitForFonts`（`#L3002-L3010`）限期等待 `document.fonts?.ready`，超时均通过 `stopOnUndecoded` / `PageNotReadyError`（`#L2676-L2684,#L3012-L3015`）指明未加载资源的名称并中止渲染（`probeStage.ts#L551` 直接透传错误；单帧截图 `captureCompositionFrame.ts#L275-L276` 降级打警告）。
   - **慢应答竞态放行与 MP4 卡死硬熔断（#9300、#9301、#9304、#9284）**：`pollHfReady`（`frameCapture.ts#L2130-L2132`）与 `pollSubCompositionTimelines`（`#L2393,#L2414,#L2434`）在最后一次 `page.evaluate` 跨越 deadline 返回时补查一次最新状态避免误超时；`renderOrchestrator.ts#L1313,#L5575-L5628` 为 `capture_streaming` 挂载 `frameStallRule` 并联动 `observability.ts#L652-L709` 与 `captureStreamingStage.ts#L823,#L982-L985,#L1195,#L1294`，保证抓帧停摆数分钟内即硬中止；`renderOrchestrator.ts#L6078-L6081` 在产出校验后立即执行 `commitArtifactTransaction` 发布成片。
   - **字体 4 次重试与拒绝头追踪（#9305）、校准复测（#9170）与无 `<head>` 兜底（#8292）**：`deterministicFonts.ts#L1298-L1303,#L1441` 将 Google Fonts 拉取重试由 2 次提至 4 次（初始退避 500ms）并经 `fontDiagnostics.ts#L47-L56` 汇总响应 `server`/`via` 头；`captureCost.ts#L320-L455,#L580-L591` 在遇到宿主偶发抖动拉高耗时时复测邻帧或重试整轮校准；`htmlCompiler.ts#L1618-L1622` 为缺失 `<head>` 的根文档自动前置补全 `<head>`。

3. **并行云端上传锁隔离与 CLI 凭据/缓存/OAuth 安全加固（#8255、#9232、#9235、#9289、#9294、#9295）**：
   - **并行云端同媒体上传锁隔离（#8255）**：`packages/cli/src/cloud/uploadParts.ts#L40-L50` 新增 `claimSaved(file)`（基于 `${file}.lock`），`packages/cli/src/cloud/upload.ts#L386-L412` 仅在成功拿锁时读写分片续传断点并在 `finally` 释放，防止并行云端渲染相互覆盖同哈希媒体的上传状态。
   - **`.env` 凭据优先级与私有目录防投毒（#9232、#9235、#9289、#9294、#9295）**：`packages/cli/src/auth/resolver.ts#L83,#L121-L129` 与 `utils/dotEnv.ts#L179-L214` 阻止外部项目的 `.env` 键覆盖用户个人已保存凭据或 HeyGen 登录态；新增 `packages/cli/src/utils/privateCacheFolder.ts#L4-L47` 联合 `commands/skills.ts#L50-L58` 拒收可被他账号写入的共享缓存并强制 `npx` 仅在私有宿主目录执行；`auth/loopback.ts#L68,#L119,#L175-L176` 为 `/oauth/start` 绑定 32 字节随机 `key` 防第二浏览器误触发中止；`checkPipeline.ts#L641-L678` 在主页面结束后不再死等卡在视频 seek 的 helper 页。

4. **Studio 密封重载标识保留、媒体过滤与代理去重（#8567、#9025、#9296、#9278、#8190）**：
   - **密封重载保持片段 ID 稳定（#8567）**：`timelineElementHelpers.ts#L429-L439`、`LayersPanel.tsx#L121-L130` 与 `useDomEditZOrder.ts#L50,#L79-L85` 在计算 `deriveTimelineStoreKey` 时补入 `hfId` 回退，配合 `timelineDOM.ts#L113` 优先以 `clip.id` 作 `domId`，彻底修复密封重载后全部时间轴片段被重命名的问题。
   - **CSS/媒体安全渲染、窄片段优化与按字节哈希缓存（#9025、#9296、#9278、#8190）**：`TimelineTransitionBadge.tsx#L14-L48` 改经 `resolveMediaPreviewUrl` + `cssString()`（`cssLoads.ts#L27-L29`）过滤转场缩略图阻断任意外链加载，`InlineTextCaret.tsx#L127` 改用 `backgroundColor`、`InlineTextToolbar.tsx#L193-L197` 过滤不安全色板值；`TimelineLaneClip.tsx#L127` 对宽度 `< 8px` 的 `"bare"` 级片段省略子 DOM；`proxyTranscoder.ts#L116-L123,#L572-L666` 与 `proxyLock.ts#L16-L37` 按内容字节哈希命名缓存目录与分片前缀使跨路径移动后可断点续传；`studioSaveDiagnostics.ts#L19-L31,#L212-L316` 与 `domEditPersistFailure.ts#L83-L90` 向宿主透传闭集持久化失败原因。

5. **增量避坑要点（2026-12-03）**：
   - **`auto` 强依赖真实文件系统与 HeyGen 账号体系**：`auto` 拒绝对项目或工作目录内任何符号链接或 `nlink > 1` 的硬链接文件进行读写，且 `auto run` 的规划与抠像环节均消耗 HeyGen 账户点数。
   - **未就绪字体与大图现直接阻断导出**：`#9151` 将原“警告后带空白帧继续渲染”改为抛出 `PageNotReadyError` 中止导出，含缓慢外链字体或巨图解码的模板应确保预下载或本地化。
