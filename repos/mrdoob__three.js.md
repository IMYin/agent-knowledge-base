---
title: "mrdoob/three.js"
date: 2026-11-26
repo: "mrdoob/three.js"
commit: "940edbc"
tags:
  - 3d-rendering
  - webgl
  - webgpu
  - keyframe-animation
  - deterministic-film
summary: "JavaScript 3D 渲染与关键帧动画引擎，提供基于 ping-pong 累加器的混合器、glTF 样条插值器及 WebGL2/WebGPU 双后端架构，支撑浏览器内代码驱动确定性成片渲染。"
domain: "frontend"
verdict: "WebGL2/WebGPU双后端，混合器稳跑确定性成片"
summary_en: "JavaScript 3D engine offering ping-pong animation mixers, glTF spline interpolation, and WebGL2/WebGPU backends for deterministic code films."
visibility: "public"
---

# mrdoob/three.js

> 仓库地址：https://github.com/mrdoob/three.js · 审计版本：`mrdoob/three.js@940edbc`（`package.json` 版本 `0.187.0`） · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Web 前端与程序化 3D 动效开发者的实时/离线三维图形引擎（`package.json#L1-L20`），提供场景图、材质着色器、骨骼与变形动画系统、glTF 资产加载及后处理管线。
- **相比常规做法解决的关键痛点**：
  1. **WebGL2 向 WebGPU 的平滑演进**：通过 `WebGPURenderer` 与统一基类 `Renderer` 解耦节点材质/计算管线与底层图形后端，WebGPU 不可用时自动降级至 `WebGLBackend`（`src/renderers/webgpu/WebGPURenderer.js#L72-L97`）。
  2. **多轨道动画无损混合**：通过 `PropertyMixer` 的双缓冲累加槽与原始状态快照机制，避免多 `AnimationAction` 混合时永久污染节点初始变换（`src/animation/PropertyMixer.js#L35-L89`、`src/animation/PropertyMixer.js#L250-L284`）。
  3. **代码驱动视频的帧级确定性**：将时间源与动画求值彻底解耦，使离线逐帧录制可直接步进 `AnimationMixer.setTime()` 而非依赖挂钟时间。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 ES Modules（`package.json#L5`），核心库零运行时第三方依赖；导出 `./webgpu`（`./build/three.webgpu.js`）、`./tsl`（`./build/three.tsl.js`）与 `./addons/*`（`package.json#L8-L20`）；测试与截图校验依赖 `puppeteer` 与 `pngjs`/`jpeg-js`（`package.json#L106-L111`）。
- **关键目录树与职责划分**（基于 `mrdoob/three.js@940edbc` sparse 审计子集）：
  - `src/core/Clock.js` 与 `src/core/Timer.js`：时间步长计算器（`Clock` 已于 r183 废弃，由 `Timer` 取代）。
  - `src/animation/`：`AnimationMixer.js`、`AnimationAction.js`、`PropertyMixer.js`、`KeyframeTrack.js`、`PropertyBinding.js` 等关键帧与混合引擎。
  - `src/renderers/`：`WebGLRenderer.js`（WebGL 2 同步管线）、`webgpu/WebGPURenderer.js` 与 `common/Renderer.js`（WebGPU/WebGL2 统一异步管线与 Compute 调度）。
  - `examples/jsm/loaders/GLTFLoader.js`：glTF 2.0 依赖缓存解析器、扩展插件注册表与 `CUBICSPLINE` 轨道工厂。
  - `examples/jsm/postprocessing/`：`EffectComposer.js`、`RenderPass.js`、`UnrealBloomPass.js`、`OutputPass.js` 等多遍渲染后处理链。

## 核心实现源码级剖析（附文件路径与行号）

1. **挂钟陷阱与确定性时间步进**（`src/core/Clock.js#L8-L133`、`src/core/Timer.js#L15-L182`）：
   - `Clock` 自 r183 起被显式标记 `@deprecated` 并打印警告推荐使用 `THREE.Timer`（`src/core/Clock.js#L6-L62`）。`Clock.getDelta()` 直接读取 `performance.now()` 计算相邻调用差值（`src/core/Clock.js#L120-L129`），且 `getElapsedTime()` 内部会顺带调用 `getDelta()` 推进 `oldTime`（`src/core/Clock.js#L95-L100`）——在离线视频渲染中若用 `Clock`，Headless 编码慢帧会导致 `diff` 剧烈抖动甚至跳帧。
   - `Timer` 将状态推进显式收敛到 `timer.update(timestamp)`（`src/core/Timer.js#L156-L174`），使同一仿真步内多次读取 `getDelta()` / `getElapsed()` 保持幂等（`src/core/Timer.js#L80-L95`），并支持通过 `connect(document)` 监听 `visibilitychange` 防止切后台后产生巨额 `delta`（`src/core/Timer.js#L43-L57`、`src/core/Timer.js#L178-L182`）。对于离线逐帧成片，仍须绕开 `performance.now()`，在每帧按固定步长 `1 / fps` 或绝对时间戳 `frame / fps` 驱动。

2. **`AnimationMixer` 双缓冲累加与 `setTime()` 确定性求值**（`src/animation/AnimationMixer.js#L59-L800`、`src/animation/PropertyMixer.js#L35-L284`）：
   - `AnimationMixer` 用连续交换槽数组（swap-with-last）管理活跃与非活跃动作及属性混合器（`src/animation/AnimationMixer.js#L199-L501`），避免帧循环中产生 GC 分配。
   - `PropertyMixer` 将单条属性缓冲区划分为 `[ incoming | accu0 | accu1 | orig | addAccu | (work) ]`（`src/animation/PropertyMixer.js#L35-L89`）：首次激活时 `saveOriginalState()` 备份场景图原始值（`src/animation/PropertyMixer.js#L250-L274`）；每次 `mixer.update(deltaTime)` 通过 `accuIndex = this._accuIndex ^= 1` 翻转奇偶槽（`src/animation/AnimationMixer.js#L686`），各 `AnimationAction._update` 按 `NormalAnimationBlendMode`（`accumulate`）或 `AdditiveAnimationBlendMode`（`accumulateAdditive`）写入对应槽位（`src/animation/AnimationAction.js#L607-L637`），最后 `PropertyMixer.apply(accuIndex)` 将当前累加槽与上一帧槽位逐分量比对，仅在数值变化时写回场景图（`src/animation/PropertyMixer.js#L198-L244`）。
   - **随机寻址核心机制**：`mixer.setTime(time)` 并非直接跳转插值，而是将 `this.time = 0` 及所有注册动作 `this._actions[i].time = 0` 清零后调用 `this.update(time)`（`src/animation/AnimationMixer.js#L722-L733`），配合外部固定时间步长即可在逐帧导出或任意时刻回跳（scrubbing）中获得比特级一致的场景姿态。

3. **`KeyframeTrack` 与 glTF `CUBICSPLINE` 切线步幅布局**（`src/animation/KeyframeTrack.js#L19-L634`、`examples/jsm/loaders/GLTFLoader.js#L2181-L2265`、`examples/jsm/loaders/GLTFLoader.js#L4660-L4805`）：
   - `KeyframeTrack` 支持 `InterpolateDiscrete`、`InterpolateLinear`、`InterpolateSmooth`（Catmull-Rom 三次插值）与 `InterpolateBezier`（需在 `track.settings` 提供成对 `[time, value]` 的 `inTangents`/`outTangents`，见 `src/animation/KeyframeTrack.js#L122-L248`），并提供 `validate()` 检查时间单调递增与 NaN（`src/animation/KeyframeTrack.js#L410-L484`）以及 `optimize()` 合并相邻重复关键帧（`src/animation/KeyframeTrack.js#L492-L603`）。
   - `GLTFLoader` 在 constructor 中内置注册 19 个 glTF 扩展插件（如 `GLTFTextureBasisUExtension`、`GLTFMeshoptCompression`、`GLTFMeshGpuInstancing`，`examples/jsm/loaders/GLTFLoader.js#L147-L260`），并通过 `register(callback)` 暴露第三方扩展钩子（`examples/jsm/loaders/GLTFLoader.js#L401-L429`）。当 `sampler.interpolation === 'CUBICSPLINE'` 时，`_createCubicSplineTrackInterpolant()` 覆写 `track.createInterpolant` 并将 `track.getValueSize() / 3` 传给 `GLTFCubicSplineInterpolant`（四元数轨道则使用归一化版本的 `GLTFCubicSplineQuaternionInterpolant`），严格按照 glTF 规范的 `[inTangent, splineVertex, outTangent]` 三倍步幅公式 `s0*p0 + s1*m0 + s2*p1 + s3*m1` 计算 Hermite 曲线（`examples/jsm/loaders/GLTFLoader.js#L2209-L2265`、`examples/jsm/loaders/GLTFLoader.js#L4787-L4804`）。

4. **`WebGLRenderer` vs `WebGPURenderer` 双后端生命周期与像素回读**（`src/renderers/WebGLRenderer.js#L64-L435`、`src/renderers/WebGLRenderer.js#L3162-L3330`、`src/renderers/webgpu/WebGPURenderer.js#L32-L124`、`src/renderers/common/Renderer.js#L907-L981`）：
   - `WebGLRenderer` 在构造函数中同步获取 `webgl2` 上下文（自 r163 起不再支持 WebGL 1，`src/renderers/WebGLRenderer.js#L99-L105`、`src/renderers/WebGLRenderer.js#L412-L434`）；若要直接 `canvas.toDataURL()` 截图必须显式开启 `preserveDrawingBuffer: true`（默认 `false`，`src/renderers/WebGLRenderer.js#L81`）。对于离屏目标回读，除了阻塞式的 `readRenderTargetPixels`（`gl.readPixels`），还提供基于 PBO（`PIXEL_PACK_BUFFER`）与 `fenceSync` 轮询的非阻塞 `readRenderTargetPixelsAsync`（`src/renderers/WebGLRenderer.js#L3248-L3330`）。
   - `WebGPURenderer` 继承 `common/Renderer`，在构造函数中配置 `WebGPUBackend` 并注入 `getFallback` 回调以在无 WebGPU 环境自动回退至 `WebGLBackend`（`src/renderers/webgpu/WebGPURenderer.js#L72-L97`）。调用 `render()` 前**必须**等待 `await renderer.init()`（否则抛出未初始化异常，`src/renderers/common/Renderer.js#L907-L981`、`src/renderers/common/Renderer.js#L1826-L1838`）；同时统一支持 GPU Compute 调度 `compute()` / `computeAsync()`（`src/renderers/common/Renderer.js#L3262-L3401`）与异步纹理回读 `readRenderTargetPixelsAsync`（`src/renderers/common/Renderer.js#L3635-L3639`）。

5. **后处理链与色彩空间/色调映射时序**（`examples/jsm/postprocessing/EffectComposer.js#L42-L278`、`examples/jsm/postprocessing/RenderPass.js#L121-L189`、`examples/jsm/postprocessing/OutputPass.js#L90-L133`、`examples/jsm/postprocessing/UnrealBloomPass.js#L99-L160`）：
   - `EffectComposer` 默认分配两个 `HalfFloatType` 的 `WebGLRenderTarget` 作为 `writeBuffer`/`readBuffer` 乒乓缓冲（`examples/jsm/postprocessing/EffectComposer.js#L69-L97`），通过 `pass.needsSwap` 与 `isLastEnabledPass(i)` 控制是否将最后一道 Pass 直接输出到屏幕（`examples/jsm/postprocessing/EffectComposer.js#L230-L258`）。
   - **色彩还原关键顺序**：`WebGLRenderer` 仅在直接渲染到屏幕或 XR 目标时应用 `toneMapping`，渲染进自定义 `WebGLRenderTarget` 时保持线性 HDR（`src/renderers/WebGLRenderer.js#L275-L281`）。因此 `RenderPass` 渲染至 `readBuffer`、`UnrealBloomPass` 在 `HalfFloatType` mip 链上做高亮阈值滤波与可分离高斯模糊（`examples/jsm/postprocessing/UnrealBloomPass.js#L101-L159`）后，**必须**在链尾挂载 `OutputPass`（或在要求 sRGB 输入的 FXAA Pass 之前）统一读取 `renderer.toneMappingExposure` 与 `outputColorSpace` 完成色调映射和 sRGB 转换（`examples/jsm/postprocessing/OutputPass.js#L18-L21`、`examples/jsm/postprocessing/OutputPass.js#L90-L116`）。在确定性录屏中应显式向 `composer.render(dt)` 传入固定 `dt`，避免其内部 `this.timer.update()` 回退到墙钟时间（`examples/jsm/postprocessing/EffectComposer.js#L214-L224`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **零 GC 的内存与状态管理**：`AnimationMixer` 的 swap-with-last 池与 `PropertyMixer` 的单 `Float64Array` 多段切片布局，使复杂骨骼每帧求值几乎不触发 JS 对象分配。
  - **可插拔的 glTF 扩展与后处理 Pass 契约**：`GLTFLoader.register()` 与 `EffectComposer` 的 `needsSwap`/`renderToScreen` 协议使自定义渲染阶段易于组合。
  - **异步 PBO 像素回读**：`WebGLRenderer.readRenderTargetPixelsAsync` 利用 `PIXEL_PACK_BUFFER` + `fenceSync` 避免阻塞渲染管线。
- **局限、隐含假设与潜在坑点**：
  - **非帧精确默认时间源**：`Clock` 虽已废弃但大量旧教程仍在用，且 `Timer.update()` 无参数时同样取 `performance.now()`，`EffectComposer.render()` 不传 `deltaTime` 也会调用 `this.timer.update()`；代码生成视频必须显式注入步长 `dt` 或 `mixer.setTime(t)`。
  - **`OutputPass` 缺失导致过曝/偏暗**：若开启 `EffectComposer` 却忘记追加 `OutputPass`，`WebGLRenderer` 会因当前目标非默认帧缓冲而跳过 `toneMapping` 与 sRGB 转码，导致画面发灰或高光失真。
  - **坐标轴与回读 Y 轴方向差异**：`Renderer.readRenderTargetPixelsAsync` 注释明确指出 WebGPU 后端读取区域 `y` 从顶部起算，而 WebGL 后端从底部起算，跨后端截图导出须注意翻转图像行序（`src/renderers/common/Renderer.js#L3625-L3628`）。
  - **`WebGPURenderer` 强异步初始化与外部加载器**：未 `await renderer.init()` 直接 `render()` 会抛错；`GLTFLoader` 仅保留在 `examples/jsm/loaders/` 而非核心包且需额外配置 Draco/KTX2 解码器。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **离线帧精确视频渲染模板**：禁用 `Clock` 与无参 `Timer.update()`，主循环改为 `for (let f = 0; f < totalFrames; f++) { const t = f / fps; mixer.setTime(t); composer.render(1 / fps); await readRenderTargetPixelsAsync(...); }`。
  2. **HDR 后处理标准链**：`RenderPass` →（HDR 效果如 `UnrealBloomPass`）→ `OutputPass` →（可选 LDR 抗锯齿如 `FXAAPass`），配合 `HalfFloatType` 渲染目标与 `AgXToneMapping` / `NeutralToneMapping`。
  3. **多动画平滑混合**：复用 `PropertyMixer` 的 `[incoming | accu0 | accu1 | orig | addAccu]` 分段缓冲思路处理声明式状态叠加与脏检测。
- **关联 Pattern**：[deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md)
