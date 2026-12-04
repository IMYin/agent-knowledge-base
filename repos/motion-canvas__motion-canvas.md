---
title: "motion-canvas/motion-canvas"
date: 2026-11-26
repo: "motion-canvas/motion-canvas"
commit: "7b91435"
tags:
  - animation-engine
  - generators-coroutines
  - reactive-signals
  - canvas-2d
  - ffmpeg
summary: "基于 TypeScript 生成器协程调度器、惰性响应式信号链与 HTML5 2D Canvas 场景图的程序化动画引擎，将命令式时间脚本编译为逐帧可定位、可实时预览并流式导出 FFmpeg 的渲染管线"
domain: "frontend"
verdict: "TS生成器协程调度惰性信号链，将命令式动画编成逐帧流"
summary_en: "Procedural 2D Canvas animation engine pairing TS generator coroutines with lazy reactive signals to compile scripts into frame-seekable FFmpeg."
visibility: "public"
---

# motion-canvas/motion-canvas

> 仓库地址：https://github.com/motion-canvas/motion-canvas · 审计版本：`motion-canvas/motion-canvas@7b91435` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向技术讲解视频、算法可视化与科普创作者的程序化 2D 动画引擎与浏览器端编辑器（`@motion-canvas/core` v3.17.2），允许作者用 TypeScript 生成器函数（`function*`）以自然时间叙事流编写复杂编排动画，同时配合成熟的本地 Web UI 实时预览、拖拽关键事件时间点与音频对齐。
- **相比常规做法解决的关键痛点**：
  1. **用生成器协程替代「帧号算术地狱」**：在 Remotion 等帧纯函数框架中，串行多段动作需要手动累加偏移帧数（`start1 + dur1 + dur2`）；Motion Canvas 把动画写成同步语气的生成器序列（`yield* a(); yield* waitFor(1); yield* b()`），并内建并发组合原语（`all`、`any`、`sequence`、`loop`），同时保持逐帧确定性步进与任意帧 Seek。
  2. **隐式亚帧时间精度对齐**：在帧率切换（如 30fps 与 60fps 之间）或执行非整数帧时长的补间时，通过双时间轨道（`thread.time` 逻辑累加时间 vs `thread.fixed` 帧整数倍时间）避免累积漂移。
  3. **零重型 headless browser 依赖的本地导出架构**：直接在浏览器编辑器内通过 Canvas 2D 逐帧光栅化，再借 Vite HMR WebSocket / HTTP `octet-stream` 流式推送 RGBA 原始帧给本地 Node 端的 FFmpeg 进程混流。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：TypeScript、HTML5 Canvas 2D（辅以共享 WebGL 上下文）、Vite（本地开发服务器 + HMR WS 通信桥）、`fluent-ffmpeg` + `ffmpeg-ffprobe-static`、`chroma-js`。
- **关键目录树与职责划分**：
  - `packages/core/src/threading/`：生成器协程树运行时（`threads.ts`、`Thread.ts`、`ThreadGenerator.ts`、`join.ts`、`cancel.ts`、`spawn.ts`）。
  - `packages/core/src/flow/`：时序控制流原语（`scheduling.ts` 中的 `waitFor`/`waitUntil`，`all.ts`、`any.ts`、`sequence.ts`、`loop.ts`、`every.ts`、`delay.ts`、`chain.ts`）。
  - `packages/core/src/signals/` & `tweening/`：惰性求值响应式信号（`SignalContext.ts`、`DependencyContext.ts`、`ComputedContext.ts`、`EffectContext.ts`）与补间器（`tween.ts`、`spring.ts`、`timingFunctions.ts`）。
  - `packages/core/src/scenes/` & `packages/core/src/app/`：场景状态机（`GeneratorScene.ts`）、播放调度器（`PlaybackManager.ts`）、实时播放器（`Player.ts`）、高速渲染导出器（`Renderer.ts`、`ImageExporter.ts`）。
  - `packages/2d/src/lib/`：2D 场景图节点（`Node.ts`、`View2D.ts`、`Layout.ts`、`Txt.ts`、`Code.ts`、`Video.ts` 等）与 `Scene2D.ts`（DOM/ShadowRoot 辅助排版 + Canvas 绘制）。
  - `packages/ffmpeg/` & `packages/vite-plugin/src/`：Vite 服务端与浏览器导出桥接（`FFmpegExporterClient.ts`、`FFmpegBridge.ts`、`FFmpegExporterServer.ts`、`exporter.ts`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **生成器协程调度器与无漂移亚帧时钟（`packages/core/src/threading/threads.ts#L55-L115`、`packages/core/src/threading/Thread.ts#L18-L163`）**：
   - `threads(factory, callback)`（`threads.ts#L55-L115`）构成整个场景的协程调度器本身也是一枚 `ThreadGenerator`，每次外层调用 `.next()` 恰好推进动画 **1 帧**（函数末尾的 `if (threads.length > 0) yield;` 构成帧边界）。
   - **单一帧内的多子协程并发推进**：在每帧循环内（`threads.ts#L66-L114`），调度器用栈/队列 `queue` 遍历所有未取消的 `Thread`：
     - 若 `thread.next()` 返回的 `result.value` 是另一个 `ThreadGenerator`（即用户写了 `yield childGen()` 而非 `yield*`），调度器将它包装成子 `Thread` 挂载到当前父线程下（父线程结束或 `cancel()` 会级联取消全部后代 `Thread.canceled`，`Thread.ts#L54-L56,#L146-L152`），并将父子都重新压回本帧 `queue`（`threads.ts#L83-L89`）——这样子协程的第 0 帧状态会在同一帧内立刻初始化并继续父协程后续逻辑。
     - 若 `result.value` 是 `Promise` 或 `Promisable`（非空值且非生成器），外层 `yield result.value` 交给 `GeneratorScene.next()` 挂起等待异步结果再恢复（`threads.ts#L90-L92`、`GeneratorScene.ts#L252-L267`）。
     - 若返回 `undefined`（裸 `yield;`），表示该线程本帧工作已完成：调用 `thread.update(dt)` 累加时间，把通过 `spawn()` 排队的子任务 `drain` 到下一帧队列，并在帧尾统一触发 `thread.runDeferred()`（`threads.ts#L93-L111`）。
   - **子帧精度与 `all` / `sequence` / `waitFor` 协同**：`Thread` 同时保存逻辑累加信号 `time` 与帧整数倍 `fixedTime`（`Thread.ts#L37,#L47-L49`）。`waitFor(seconds)` 计算 `targetTime = thread.time() + seconds`，循环条件为 `while (targetTime - step > thread.fixed) yield;`，退出后将 `thread.time(targetTime)` 精确定位到理论结束时间而非离散帧时间（`scheduling.ts#L48-L62`），从而把多段亚帧动画的舍入误差归零。`all()` 与 `any()` 本质只是依次 `yield task` 启动所有子生成器后调用 `yield* join(allFlag, ...tasks)`（`all.ts#L20-L25`、`any.ts#L20-L25`），`join()` 在所有/任一子 `Thread` 进入 `canceled` 状态后，将父线程逻辑时间快进到子线程的最大/最小 `thread.time()`（`join.ts#L61-L76`）。

2. **惰性依赖追踪信号与链式补间队列（`packages/core/src/signals/SignalContext.ts#L54-L280`、`packages/core/src/signals/DependencyContext.ts#L12-L126`）**：
   - 节点的所有属性（坐标、颜色、透明度等）均为可调用函数对象 `Signal`：无参调用 `sig()` 触发 `getter()`，传 1 个值/函数调用 `sig(val)` 触发 `setter()`，传 2+ 个参数调用 `sig(target, duration, timingFn)` 则创建可链式拼接的协程队列 `SignalGenerator`（`SignalContext.ts#L157-L240`）。
   - **Pull-based 脏标记与自动依赖收集**：`DependencyContext` 维护全局 `collectionStack` 与 `collectionSet`（同时检测循环依赖并抛 `DetailedError`，`DependencyContext.ts#L80-L98`）。当响应式信号（`isReactive(this.current)`）被读取且脏标志 `event.isRaised()` 为真时，`getter()` 清空旧依赖、入栈自身并执行计算函数；过程中读到的其他上游信号通过 `collect()` 订阅其 `FlagDispatcher`，在上游变化时被动标脏而不立即重算，真正绘制/读取时才按需拉取（`SignalContext.ts#L137-L155`）。
   - **异步资产 Promise 栅栏**：若信号或节点（如 `<Img>`/`<Video>`）在计算期间产生异步加载 Promise，会通过 `DependencyContext.collectPromise(promise)` 入队并记录调用栈与所属节点；`GeneratorScene.render()` 会在正式 `draw(context)` 前循环 `await DependencyContext.consumePromises()` 最多 10 轮直到依赖全部就绪，而若在动画脚本中忘记 `yield node` 就直接读取异步属性，`GeneratorScene.next()` 会立刻报错提示（`DependencyContext.ts#L19-L56`、`GeneratorScene.ts#L168-L182,#L269-L278`）。
   - **链式动画 DSL**：`createQueue` 返回的 `SignalGenerator` 挂载 `.to()`、`.back()`、`.wait()`、`.run()`、`.do()` 方法，内部把每一段 `tween(duration, v => this.set(lerp(from, unwrap(value), timing(v))))` 推入 FIFO `queue` 并依次 `yield*` 消费（`SignalContext.ts#L175-L279`、`tween.ts#L6-L29`）。

3. **2D 场景图与双遍预演/回放导出架构（`packages/core/src/scenes/GeneratorScene.ts#L208-L299`、`packages/core/src/app/PlaybackManager.ts#L83-L221`、`packages/2d/src/lib/components/View2D.ts#L13-L84`）**：
   - **Dry-run 时长探知（`recalculate`）**：由于生成器是命令式代码，无法预先从声明树得知视频总帧数。`PlaybackManager.recalculate()` 在渲染或启动播放器前依次调用每个场景的 `recalculate()`（`PlaybackManager.ts#L164-L187`），把场景从头快进跑到 `canTransitionOut()` 成立以测量并缓存 `firstFrame`、`duration` 与 `transitionDuration`（`GeneratorScene.ts#L208-L243`）。
   - **Deterministic Random & Seek**：每次 `reset()` 用场景元数据中的固定种子重新实例化 `Random`（`GeneratorScene.ts#L285-L299`）。因为生成器只能单向推进不能倒流，`PlaybackManager.seek(frame)` 在目标帧早于当前帧或跨越场景缓存边界时，会定位到最近场景的 `firstFrame`，调用 `reset()` 重建全部协程与 `Random` 状态，再在内存循环中纯逻辑快进 `next()` 直到目标帧（`PlaybackManager.ts#L83-L108`），无需为中间帧执行昂贵的 Canvas 绘制。
   - **HTML ShadowDOM 借壳排版 + Canvas 绘制**：`View2D`（`packages/2d/src/lib/components/View2D.ts#L14-L53`）在 `document.body` 下挂载一个完全透明且禁用指针事件的 `#motion-canvas-2d-frame` ShadowRoot，将 Flexbox/文本节点的测量与排版交给浏览器原生 CSS 引擎计算（`this.applyFlex()`、`this.updateLayout()`），而真正像素绘制在 `Scene2D.draw(context)` 中遍历节点树直接输出到 `CanvasRenderingContext2D`（`Scene2D.ts#L46-L59`）。

4. **双模导出流式管线：FFmpeg Bridge vs Image Sequence（`packages/core/src/app/Renderer.ts#L180-L302`、`packages/ffmpeg/client/FFmpegExporterClient.ts#L56-L196`、`packages/ffmpeg/server/FFmpegExporterServer.ts#L51-L211`）**：
   - 导出阶段由 `Renderer.run()` 独占互斥锁 `Semaphore` 运行：切换 `PlaybackState.Rendering` 后以全速 `while (!finished)` 推进 `playback.progress()` -> `stage.render()` -> `exporter.handleFrame()`，每超过 `1/30 ms` 让出一次宏任务 `setTimeout(0)` 以免 UI 完全冻死（`Renderer.ts#L180-L261`）。
   - **`@motion-canvas/ffmpeg` 实时流式编码**：Vite 插件加载 `packages/ffmpeg/server/index.ts#L4-L18` 并实例化 `FFmpegBridge`（`FFmpegBridge.ts#L21-L93`），同时监听 Vite HMR WebSocket 事件 `motion-canvas/ffmpeg`（用于 `start`/`end` 控制信令）与 HTTP 中间件 `POST /ffmpeg/handleFrame`（用于高频传输二进制像素）。客户端 `FFmpegExporterClient` 每帧从 `CanvasRenderingContext2D.getImageData` 取出原始 `RGBA` 字节流（带背压窗口上限 `EXPORT_FRAME_LIMIT = 256` 并发帧，`FFmpegExporterClient.ts#L35,#L113-L132`），POST 至服务端 `ImageStream`，直接喂给 `fluent-ffmpeg` 启动的 `-f rawvideo -pix_fmt rgba` 子进程 stdin；同时服务端通过 `complexFilter` 在单条命令内完成多轨道音频 `atrim`、`aresample`、`volume`、`asetrate` 变速、`adelay` 与 `amix` 混音输出 MP4（`FFmpegExporterServer.ts#L67-L183`）。
   - **图像序列导出备选**：内置 `ImageExporter` 通过 `canvas.toDataURL` + Vite WS `motion-canvas:export` 将 Base64 PNG/JPEG 异步写入磁盘并支持按场景分目录（`ImageExporter.ts#L91-L134`、`packages/vite-plugin/src/partials/exporter.ts#L29-L60`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **协程双时间轨道（`time` vs `fixedTime`）**：用极低心智负担解决了生成器动画的帧率无关性与多步串联亚帧误差积累问题，同时让 `all()` / `sequence()` / `any()` 的时间语义完全自洽。
  - **惰性信号 + Promise 集合自动栅栏**：`SignalContext` 把函数式响应式推导与时间轴补间统一到同一个可调用对象接口上；`DependencyContext.collectPromise` 在渲染帧绘制前自动汇聚异步依赖，减少手动 `loading` 状态管理。
  - **前端全速光栅化 + `rawvideo` 直写 FFmpeg 管道**：无需额外跑起一套 Puppeteer/CDP 截图服务，直接用本地浏览器的 Canvas 2D/WebGL 上下文配合 `POST /ffmpeg/handleFrame` 流式输出原始 RGBA 给本地 FFmpeg，省去逐帧 PNG 编解码损耗。
- **局限、隐含假设与潜在坑点**：
  - **浏览器耦合与无官方服务端 Headless CLI**：整个渲染和文本布局（依赖 `View2D.shadowRoot` 与 `CanvasRenderingContext2D`）耦合在浏览器 Vite dev server 与 `import.meta.hot` 环境里（`FFmpegExporterClient.ts#L192-L194` 直接抛出 `'FFmpegExporter can only be used locally.'`）。要做到纯 CI/容器无人值守渲染，需要用户自己用 Puppeteer/Playwright 打开编辑器页面并自动触发导出。
  - **非线性 Seek 成本随场景长度线性增加**：由于生成器内部状态不可逆，`PlaybackManager.seek(frame)` 向前跳帧或同场景回退必须 `reset()` 并从场景第 0 帧重新步进执行全部生成器直至目标帧（`PlaybackManager.ts#L83-L108`），在超长复杂单场景中交互拖动或分片渲染代价较高。
  - **多协程共享状态与音频导出限制**：如果作者在多个并发 `yield` 子协程里对同一节点属性同时发起补间会产生竞争覆盖；且离线 `FFmpegExporterServer` 仅混音通过 `scene.sounds` / `project.audio` 静态声明的音轨，无法录下浏览器 Web Audio API 实时生成的音频。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **轻量级协程时间编排引擎**：如果要在纯 TypeScript / Canvas2D / p5.js 视频工具（如 `code-rendered-film`、HTML/Canvas 动效管线）里引入比逐帧计算更自然的顺序叙事 DSL，可以几乎零外部依赖地抽取 `packages/core/src/threading/`（~400 行）和 `packages/core/src/flow/`（~300 行）+ `tween.ts`，直接把 `yield* all(...)` / `yield* waitFor(...)` / `tween(...)` 移植为帧步进内核。
  2. **本地 Vite / Node 原始帧直推 FFmpeg 桥**：前端 Canvas 动画想跳过 Puppeteer PNG 落盘直接出 MP4 时，可复用 `FFmpegExporterClient` + `FFmpegBridge` + `FFmpegExporterServer` 的架构——用二进制 `POST`（`application/octet-stream`）流式推 `getImageData().data` 到 Node 端 `rawvideo -pix_fmt rgba` FFmpeg 进程，并用并发信号量限制驻留内存帧数（如 `256` 帧上限）。
  3. **不可逆动画脚本的“状态快照 / 场景切分”原则**：借鉴 `GeneratorScene` 按场景切分 `reset()` 边界的机制，若采用协程式时间轴，务必把长视频拆成短场景以限制回跳重算范围。
- **关联 Pattern**：[deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md)
