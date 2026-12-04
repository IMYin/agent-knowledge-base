---
title: "NiazMorshed2007/reanimate"
date: 2026-11-27
repo: "NiazMorshed2007/reanimate"
commit: "3f7a55a"
tags:
  - agent-skills
  - motion-cloning
  - reverse-engineering
  - playwright
  - webgl-tracing
  - visual-regression
  - easing-fitting
summary: "面向编码 Agent 的网页与 Canvas/WebGL/WebGPU 动效逐帧逆向克隆技能，结合确定性虚拟时钟、五大 3D 引擎场景图探针、自由时长缓动拟合与像素+活动度双轨闭环验证实现精确 1:1 复刻。"
domain: "frontend"
verdict: "虚拟时钟配引擎场景探针，像素级克隆WebGL网页动效"
summary_en: "Frame-accurate web and WebGL motion-cloning skill combining deterministic virtual clocks, 5 engine scene probes, easing fits, and pixel QA."
visibility: "public"
---

# NiazMorshed2007/reanimate

> 仓库地址：https://github.com/NiazMorshed2007/reanimate · 审计版本：`NiazMorshed2007/reanimate@3f7a55a` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向编码 Agent（Claude Code / Codex 等）的动效逆向工程与闭环验证技能（`skills/reanimate/SKILL.md#L1-L105`），仓库同步附带面向 Vercel、Stripe、Clerk、Next.js、Resend、Liveblocks、WorkOS 与 Turborepo 等 **22 个高难度网页交互与 3D/Shader 复刻基准案例**及公开校验数据（`site/src/examples.ts#L31-L417`）。
- **相比常规做法解决的关键痛点**：
  1. **告别“看一眼截图靠猜时长和 `ease-out` 糊弄还原”**：通过注入虚拟时钟、全量截取 CSS/WAAPI 关键帧、WebGL/WebGPU Uniform 序列与 DOM 逐帧变换矩阵并自动拟合曲线，将动效还原转化为可量化的时序与几何契约（`spec.md`）。
  2. **提供分层客观举证而非自评“差不多”**：针对不同需求划分 **`motion-faithful`**（默认：起止/时长误差 `<= 0.08s`、缓动族一致且 `RMSE <= 0.05`、位移误差 `<= 10%`）、**`pixel-faithful`**（平均像素失配 `<= 2%`、峰值 `<= 5%`、静止帧 `<= 0.5%`）与 **`mixed`** 三档通过红线，迫使 Agent 基于 `compare.ts`、`sheet.ts` 与 `gl.ts` 迭代最多 5 轮并诚实披露残差（`SKILL.md#L12-L20`, `#L83-L94`、`references/verify.md#L18-L41`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：技能脚本运行于 Bun + TypeScript（免编译直跑），依赖 `playwright`（`1.64.1`）、`pixelmatch`（`^8.0.0`）、`pngjs`（`^7.0.0`）与 `ffmpeg-static`（`^5.2.0`）（`skills/reanimate/scripts/package.json#L1-L11`、`setup.sh#L1-L16`）；注入被测页面的探针为无依赖原生 JS（`inpage/clock.js`、`inpage/gl-hooks.js`）。展示站点 `site/` 基于 Next.js 构建。
- **关键目录树与职责划分**（`NiazMorshed2007/reanimate@3f7a55a`，共 378 个受控文件）：
  - `skills/reanimate/SKILL.md`：6 步标准化克隆与举证闭环（定档立约 `spec.md` → 环境准备 → 多源采集与 Filmstrip 通读 → 填写数值契约 → 对齐栈实现 → 最多 5 轮逐帧验证迭代与报告）。
  - `skills/reanimate/references/`（5 份深水区指南）：`capture.md`（8 类交互触发器与视频采集策略）、`analysis.md`（`spec.md` 契约模板与常见动效特征库）、`implementation.md`（CSS/Framer Motion/GSAP 缓动等价与阻尼春振解析换算）、`verify.md`（三档验收阈值与症状排查表）、`webgl.md`（GPU 追踪、引擎还原与随机粒子模糊验证法）。
  - `skills/reanimate/scripts/`：`capture.ts`、`frames.ts`、`gl.ts`、`easing.ts`、`compare.ts`、`sheet.ts`、`lib.ts`、`setup.sh` 及页内注入器 `inpage/{clock,gl-hooks}.js`。
  - `site/`：`src/examples.ts`、`public/examples/*`（22 个完整独立运行的 HTML/JS/CSS/GLSL 复刻品，涵盖 WebGL/WebGPU 海洋粒子、Three.js 地球与 Spline 立方体等）。

## 核心实现源码级剖析（附文件路径与行号）

1. **同构多源采集（`capture.ts` + `frames.ts`）与确定性虚拟时钟（`inpage/clock.js`）**（`skills/reanimate/scripts/capture.ts#L131-L614`、`skills/reanimate/scripts/inpage/clock.js#L13-L258`、`skills/reanimate/scripts/frames.ts#L27-L56`）：
   - **双通路采样与 8 类可编程触发器**：对 MP4/GIF 视频输入，`frames.ts` 直接调用 `ffmpeg-static` 解析分辨率/源帧率并按 `-vsync 0` 精确抽帧生成 `frames.json`（`#L29-L55`）；对网页 URL，`capture.ts` 驱动无头 Chromium 支持 `load`、分步滚轮 `scroll`（支持 `--scroll-to` 滚入触发或绝对位置滚动联动）、`hover`、`leave`（先 `--pre-hover` 再移出）、多段比例路径 `move`、保持末尾移动速度松键以保留惯性抛投的 `drag`（`#L250-L262`）、`click` 与无触发循环 `none`。
   - **四层同序初始化注入与状态全量快照**：`capture.ts#L346-L350` 按严格顺序注入 `CTX_PROBE`（提前记录 `getContext` 上下文类型防探针抢占）→ `clock.js` → `gl-hooks.js` → `TRACKER`（逐 `rAF` 记录目标选择器 `x/y/w/h/opacity/transform/clipPath` 与 `scrollY`，归一化触发瞬间 `t=0` 写入 `track.json`，`#L140-L160`, `#L598-L602`）。触发完成后运行 `INSPECT` 检测 22+ 动画/3D 库（GSAP、Framer Motion、Lottie、Rive、Spline、Unicorn Studio、Lenis 等）、加载字体、`@keyframes`、`getAnimations({ subtree: true })` 与前 150 个可见节点样式快照（`#L163-L230`）。
   - **消除软件 GL 掉帧与随机抖动的虚拟时钟**：开启 `--clock virtual` 时，`clock.js` 用 `mulberry32` 固定 `Math.random`（`#L17-L26`），接管 `performance.now`、`Date`、`setTimeout/Interval`、`rAF`、`requestIdleCallback`、`Event.timeStamp` 与 `AnimationTimeline.currentTime`（`#L54-L181`）。首次检测到运行中的 CSS/WAAPI 动画与 `<video>` 即暂停并按虚拟时间戳手动寻帧（超 `endTime` 主动调用 `a.finish()` 触发 Framer Motion 等库依赖的 `finished` Promise，`#L117-L158`）；同时挂钩 `Worker.prototype.postMessage` 追踪未回包 Worker（超时 `2s` 熔断，`#L188-L208`），并在 `advance(ms)` 每个调度步之间借助 `MessageChannel` 主动让出微任务队列使 React 状态批处理落盘，保证第 `k` 帧绝对等于 `t = k/fps` 时刻的确定性截面（`#L211-L248`）。针对 Worker 不走页面 `addInitScript` 的盲区，`capture.ts#L358-L390` 建立非扁平 CDP 会话启用 `Target.setAutoAttach({ waitForDebuggerOnStart: true, flatten: false })`，在 Worker 首行执行前注入独立盐值种子（`seed + 7919*(idx+1)`）与 GL 探针，结束后再依据主线程 `__mcClock.history()` 将 Worker 真实时间轴折算对齐到虚拟时间轴（`#L536-L559`）。

2. **WebGL / WebGPU / Canvas 2D 与五大 3D 引擎场景图透视（`inpage/gl-hooks.js` + `gl.ts`）**（`skills/reanimate/scripts/inpage/gl-hooks.js#L84-L665`、`skills/reanimate/scripts/gl.ts#L19-L298`）：
   - **底层 GPU 调用与 5 大引擎无侵入钩子**：`gl-hooks.js` 拦截 `WebGLRenderingContext` / `WebGL2RenderingContext`（含 `ANGLE_instanced_arrays` / `OES_vertex_array_object` 与 `OffscreenCanvas`，`#L93-L326`），导出每条着色器源码 `.vert`/`.frag`、FBO 离屏渲染管线拓扑、贴图来源 URL（特别重写 `Response.prototype.blob` 与 `createImageBitmap` 以保住异步解包贴图的原始 URL，`#L329-L334`）、可选首传几何顶点 Buffer（`--gl-buffers`）以及按 `(program, 帧内调用序号 ord)` 压缩存储的 Uniform 差分变化流（`onDraw()`，`#L139-L170`）。引擎层同时接入 **Three.js**（通过 `__THREE_DEVTOOLS__` 获取渲染器参数、场景树、`AnimationMixer` 关键帧轨道与 `THREE.ObjectLoader` 可重放的 `three/scene-N.json`，`#L362-L427`）、**PixiJS**、**PlayCanvas**、**Babylon.js** 与 **OGL** 的内部 DevTools/上下文入口（无需全局暴露变量即可穿透打包压缩代码，`#L429-L537`），外加 **WebGPU**（WGSL 模块、`GPURenderPipeline` 与 `<= 1024B` `writeBuffer` 浮点通道，`#L539-L564`）和 **Canvas 2D** 每 15 帧详单抽样（`#L567-L590`）。
   - **自动化动态通道分类**：`gl.ts#L19-L55`, `#L103-L235` 把还原后的海量 Uniform 与场景树标量/向量轨迹分类为 5 种语义模式：**`clock`**（单调线性拟合 `R² > 0.995` 且跨度超 80%，直接输出速率 `perSecond`）、**`transition`**（单调过渡）、**`there-and-back`**（往返单次）、**`oscillation`**（`>=3` 次拐点且活跃度 `>60%`，估算周期 `periodMs`）与 **`steps`**（离散阶跃），并把未变化变量全部沉淀至常量区，生成人类与 Agent 一眼可读的 `gl/summary.md` 与可供曲线拟合的 `gl-track.json`。

3. **带长尾声明时长联合拟合的缓动重建（`easing.ts`）**（`skills/reanimate/scripts/easing.ts#L24-L145`、`skills/reanimate/references/implementation.md#L6-L19`）：
   - **DOM 矩阵解构与 23 条基准曲线库**：`matrixPart()` 从 `getComputedStyle().transform` 2D/3D 矩阵精准还原 `translateX/Y`、`scaleX/Y` 与旋转角（`#L24-L31`），支持与 `gl-track.json` 任意通道（`--channel`）统一入参；`bez()` 通过 30 步二分求解 CSS `cubic-bezier(x1,y1,x2,y2)`（内置 23 条标准缓动、Material 曲线及 GSAP `power3.inOut` 等常用别名，`#L67-L96`）。
   - **自由时长网格搜索克服长尾误差**：`easing.ts#L101-L128` 在以 `1%` 变化阈值截断算出 `delayMs`、`visibleDurationMs` 与过冲率 `overshootPct`（`>2%` 触发弹簧/回弹判据，配合 `implementation.md#L18` 从过冲比和稳定时间解析反推 `ζ` 与 `stiffness`）后，针对 `easeOutExpo`/`Quint` 尾部极其缓慢导致“肉眼静止帧远早于声明结束时间”的问题，在 `[1.0x, 2.0x]`（步长 `0.05`）范围内把 `durationMs` 设为自由参数联合最小化 RMSE，精确反推出原作者填写的声明时长。

4. **像素对比 + 自差分活动度曲线 + GPU 通道闭环验证（`compare.ts` + `sheet.ts` + `gl.ts compare`）**（`skills/reanimate/scripts/compare.ts#L48-L203`、`skills/reanimate/scripts/sheet.ts#L49-L101`、`skills/reanimate/scripts/gl.ts#L301-L365`）：
   - **环境一致性校验与首帧自动对齐**：`compare.ts#L48-L56` 先交叉比对双方 `capture.json` 的 12 项参数（视口、缩放、fps、触发器、虚拟时钟、种子、GPU 模式与渲染器名称）防测量偏差；随后在前 10 帧 `±15` 帧窗口内搜索最小平均像素差确定对齐偏移 `offset`（`#L132-L143`）。
   - **像素失配率（含模糊容错）与自差分活动度曲线双引擎**：除逐帧 `pixelmatch` 计算全局像素误差并输出红点差分图 `diff/NNNN.png` 外（支持 `--blur R` 双遍可分离盒式均值模糊以单独验证非同源随机粒子/噪点的分布密度并同时保留清晰态指标，`#L82-L115`, `#L155-L159`），最关键的是 **`activity(imgs)` 自差分活动度曲线**（对参考集与克隆集各自计算相邻两帧自身变动像素占比 `mismatch(imgs[i-1], imgs[i])`，`#L118-L130`, `#L161-L170`）。该曲线完全剥离品牌配色、字体与文案差异，精准提取运动窗口（起止帧、峰值帧、总时长误差 `<= 0.08s`），并在 Markdown 报告中以 ASCII 柱状图并排对照缓动能量分布（`#L182-L198`）。
   - **视觉胶片与 GPU 结构级核对**：`sheet.ts#L49-L100` 启动无头 Chromium 渲染 Base64 内联 HTML 截长图，产出带帧号与时间戳的 `filmstrip` 及三栏 `reference | clone | diff` 对比组图（绕过 `ffmpeg drawtext` 系统字体缺失坑）；`gl.ts compare`（`#L301-L365`）核对 Canvas 属性、Three.js 色彩空间/色调映射、Draw Call 结构签名，并用去前缀名+趋势相似度匹配每条非 `clock` 通道，强制起止误差 `<= 80ms`、同曲线类型且均值误差 `<= 5%`。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **“自差分活动度曲线”与 `--blur` 分层判定**：用相邻帧自身像素差分提取运动包络曲线，解决了“换了公司自己的文案和主题色后无法直接用像素对比验证动画节奏”的难题；配合 `--blur` 把同源粒子与不可移植随机颗粒拆开度量，兼具严苛性与可落地性。
  - **真·虚拟时钟 + CDP 非扁平 Worker 挂钩**：不仅拦截主线程时间 API，还专门解决 `Worker` 脱离 `addInitScript`、Framer Motion 等待 `finished` Promise 与 `createImageBitmap` 丢失贴图来源 URL 等真实前端工程深坑。
  - **先看 `inspect.json` / `gl/summary.md` 再动像素**：能拿源码级关键帧和 Uniform 常量时绝不靠眼盲猜，把逆向过程转成结构化契约表（`spec.md`）。
- **局限、隐含假设与潜在坑点**：
  - **Worker 嵌套与跨域隔离盲区**：`references/webgl.md#L95-L98` 明确指出，由 Worker 再派生的二级 Worker 无法被挂载，且 Worker 内部保持真实时钟仅主线程对齐回传；跨域 `<iframe>` 与受反爬/登录墙拦截站点无法自动拦截内部样式表或录制，需退回人工录屏或真机浏览录制（`references/capture.md#L57-L61`）。
  - **WebGPU 与 GPU Compute 粒子黑盒**：WebGPU Uniform Buffer 写入缺少符号名（仅输出偏移 `gpu:gb3@0[4]`），需人工对照 WGSL 结构体偏移；完全在 GPU Compute Shader 内部演化的粒子无法在 Uniform 追踪中看到单点轨迹（`webgl.md#L97-L98`）。
  - **浏览器生态与商业资产版权边界**：`setup.sh` 强依赖 Playwright Chromium 与较重二进制安装（约 250MB，`SKILL.md#L38`）；同时字体缺口会拉高 `pixel-faithful` 全局误差，且专有 Shader、模型与付费字体不得直接盗用生产（`webgl.md#L100`、`verify.md#L60`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **网页级渲染与跨线程确定性抓帧器**：`inpage/clock.js` 与 `capture.ts` 中“虚拟时间 + `MessageChannel` 微任务让步 + CDP `Target.setAutoAttach` Worker 确定性种子注入”组合，可直接迁移到自研网页录屏渲染器或前端动效回归测试基础设施。
  2. **动效克隆与改版回归评估组件**：`easing.ts` 的自由声明时长 `cubic-bezier` 联合拟合与 `compare.ts` 的 `activity()` 自差分时间包络对比，可移植为任何 UI 动效复刻或重构前后的行为一致性卡点。
- **关联 Pattern**：[hand-drawn-pixel-stylization-and-animation-remake-loop](../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md) · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md)
