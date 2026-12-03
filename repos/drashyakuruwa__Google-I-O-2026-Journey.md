---
title: "drashyakuruwa/Google-I-O-2026-Journey"
date: 2026-11-27
repo: "drashyakuruwa/Google-I-O-2026-Journey"
commit: "0a92c98"
tags:
  - threejs
  - react-three-fiber
  - procedural-architecture
  - web-audio
  - camera-timeline
  - zero-asset-3d
summary: "Drashya Kuruwa 基于 React 19 与 React Three Fiber 打造的零外部资产等轴测 3D 交互编年史：以 13x13 参数化街区网格、10 代几何图元中心地标、年份驱动灯光/悬停时间轴与双振荡器 Web Audio 合成器构筑原型，成为后续 Amdavad Nagri 与 Loyola Hall 全程序化 WebGL2 建筑漫游系列的直系技术母体。"
domain: "frontend"
verdict: "零资产 R3F 等轴测 3D 城，程序化建筑漫游技术母体"
summary_en: "Zero-asset React Three Fiber isometric 3D chronicle with a 13x13 grid, 10 parametric landmarks, timeline lighting, and Web Audio synth."
visibility: "public"
---

# drashyakuruwa/Google-I-O-2026-Journey

> 仓库地址：https://github.com/drashyakuruwa/Google-I-O-2026-Journey · 审计版本：`drashyakuruwa/Google-I-O-2026-Journey@0a92c98` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Web 叙事与创意编程（Creative Technologist）的 **100% 程序化 3D 交互编年史微站**（`metadata.json#L1-L6`），在浏览器的等轴测微缩城市中追溯 Google 从 2016 年「AI-first」转向至 2026 年 Google I/O 倒计时期间的 11 个年度技术里程碑（`src/data/timeline.ts#L1-L13`）。
- **相比常规做法解决的关键痛点**：
  1. **零外部 3D 模型与零纹理贴图瀑布流**：常规 Web 3D 编年史通常依赖数个 `.glb`/`.gltf`、贴图包与 Draco 解码器，导致首屏加载漫长；`drashyakuruwa/Google-I-O-2026-Journey@0a92c98` 完全依靠 Three.js 内置几何原语（`boxGeometry`、`cylinderGeometry`、`dodecahedronGeometry`、`torusGeometry`、`torusKnotGeometry`、`octahedronGeometry` 等）与程序化材质实时拼装整座城市与中心地标，打包体积极小且无 CDN 资产失效风险（`src/components/scene/Block.tsx#L68-L186`、`src/components/scene/HeroMonument.tsx#L37-L231`）。
  2. **零外部音频文件的交互声景与自动播放合规**：无需加载 `.mp3`/`.wav` 环境音轨，通过单类 `AudioSynthesizer` 挂载全页首次交互监听完成 `AudioContext` 惰性解锁，并随年份进度实时连续调制双振荡器音色与低通滤波器截止频率（`src/utils/audio.ts#L1-L118`、`src/App.tsx#L57-L75`）。
  3. **时间轴叙事与三维空间生长的双向联动**：时间轴既支持自动推进与年份点击跳转，也在悬停某一年份刻度时实时高光并抬升该年份破土而出的城市街区，将抽象时间线转化为可感知的二维平面空间填充过程（`src/App.tsx#L194-L219`、`src/components/scene/CityScene.tsx#L136-L146`、`src/components/scene/Block.tsx#L21-L43`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**（`package.json#L1-L39`、`vite.config.ts#L1-L24`、`tsconfig.json#L1-L26`）：
  - 前端视图与动效：`react@^19.0.1`、`react-dom@^19.0.1`、`motion@^12.23.24`（`motion/react` 驱动顶部栏、毛玻璃年份卡片与倒计时进出场模糊过渡）、`@tailwindcss/vite@^4.1.14`。
  - 3D 渲染与后处理：`three@^0.184.0`、`@react-three/fiber@^9.6.1`、`@react-three/drei@^10.7.7`、`@react-three/postprocessing@^3.0.4`（启用 `EffectComposer` + `N8AO` 环境光遮蔽 + `Bloom` 泛光）。
  - 构建脚手架与模板残留：`vite@^6.2.3`、`typescript@~5.8.2`；`package.json#L14,L21-L23` 与 `vite.config.ts#L10-L22` 保留了 Google AI Studio 应用脚手架注入的 `@google/genai@^1.29.0`、`express@^4.21.2`、`dotenv@^17.2.3`、`lucide-react@^0.546.0` 以及 `DISABLE_HMR` 开关（源码 `src/` 实际未导入这几个包）。
- **关键目录树与职责划分**（基于 `drashyakuruwa/Google-I-O-2026-Journey@0a92c98` 全仓盘点）：
  - `index.html`、`src/main.tsx`、`src/index.css`：HTML 挂载点、React `StrictMode` 入口与 Tailwind v4 `@import "tailwindcss";` 引入（`src/main.tsx#L1-L10`、`src/index.css#L1`）。
  - `src/App.tsx`：顶层应用状态机——维护 `currentYear`（`2016..2026`）、`hoveredYear`、`isPlaying`、`isMuted` 与目标倒计时 `timeLeft`，协调自动播放定时器、键盘/点击首次音频解锁及 3 层 UI 浮层（`src/App.tsx#L7-L225`）。
  - `src/data/timeline.ts`：声明式 `TIMELINE_DATA` 编年史数据源，定义 2016–2026 共 11 个年度节点的 `{ year, title, description }`（`src/data/timeline.ts#L1-L13`）。
  - `src/components/scene/CityScene.tsx`：WebGL `<Canvas shadows>` 容器、等轴测正交相机与 `OrbitControls`、年份切换闪光灯光组件 `TimeTransitionEffect`、160 块街区网格生成逻辑以及 `N8AO + Bloom` 后处理管线（`src/components/scene/CityScene.tsx#L1-L173`）。
  - `src/components/scene/Block.tsx`：单个街区模块组件，按 `'office' | 'apartment' | 'park' | 'tech'` 四种建筑原型程序化拼装子网格，并管理出现缩放、悬停抬升与点击弹跳动效（`src/components/scene/Block.tsx#L5-L189`）。
  - `src/components/scene/HeroMonument.tsx`：位于城市中心广场 `(0, 0, 0)` 的旋转雕塑组，根据年份切换 10 套风格迥异的程序化地标（`Monument2016`–`Monument2025`，`2026` 复用 `Monument2025`）（`src/components/scene/HeroMonument.tsx#L10-L231`）。
  - `src/utils/audio.ts`：零外部音频文件的 Web Audio 实时合成器单实例 `audioSynth`，负责双振荡器 + 低通滤波环境声景与 UI 点击瞬态音效（`src/utils/audio.ts#L1-L118`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **时间线驱动的章节状态机、正交相机控制与年份切换光影响应**（`src/data/timeline.ts#L1-L13`、`src/App.tsx#L8-L225`、`src/components/scene/CityScene.tsx#L14-L52,L103-L127`）：
   - **声明式编年史状态推进**：`src/App.tsx#L8-L47` 以整型 `currentYear`（初值 `2016`）作为单一真相源；当 `isPlaying` 为 `true`（默认自动开播）时，每隔 `3000 ms` 执行 `prev >= 2026 ? (setIsPlaying(false), prev) : prev + 1`，在抵达 `2026` 节点后自动停止推进并解锁右上角实时倒计时面板（目标时刻硬编码为 `2026-05-12T09:00:00-07:00`，`src/App.tsx#L13-L31,L98-L116`）。
   - **三维卡片转场与进度条双向耦合**：左侧信息卡以 `key={currentYear}` 配合 `AnimatePresence mode="wait"` 实现 `blur(8px)` + 水平位移 `±20px` 淡入淡出（`src/App.tsx#L120-L137`）；底部控制栏按 `((currentYear - 2016) / 10) * 100` 渲染渐变进度条与 11 个年份圆点按钮，点击触发 `audioSynth.playClickSound()` 并直接跳转 `currentYear`，指针进出按钮则同步更新 `hoveredYear`（`src/App.tsx#L184-L220`）。
   - **固定等轴测相机机位 + 2026 终章自动环绕**：与多机位运镜导播台不同，`Google-I-O-2026-Journey@0a92c98` 采用单一固定等轴测机位——`OrthographicCamera` 置于 `[25, 25, 25]`、`zoom={30}`、`near={-100}`、`far={100}`（`src/components/scene/CityScene.tsx#L107-L113`），挂接禁用平移的 `OrbitControls`（`minPolarAngle={Math.PI / 6}`、`maxPolarAngle={Math.PI / 2.2}`、`target={[0, 0, 0]}`），仅在 `year >= 2026` 时开启 `autoRotate`（`autoRotateSpeed={1.5}`）形成终章巡礼感（`src/components/scene/CityScene.tsx#L115-L124`）。
   - **年份跃迁瞬时闪光脉冲（`TimeTransitionEffect`）**：`CityScene.tsx#L14-L52` 用 `prevYear` ref 捕捉 `year` 变化并立即置位 `flash = 1`，随后在 `useFrame` 中按 `Math.max(0, f - delta * 2.5)` 在约 `0.4 s` 内线性衰减，实时叠加入射方向光（`1.2 + flash * 2`）与环境光（`0.6 + flash * 0.5`），方向光携带 `2048×2048` 正交阴影贴图（范围 `±25`、`shadow-bias={-0.0001}`）。

2. **模块化程序化城市街区网格与四类建筑拼装**（`src/components/scene/CityScene.tsx#L54-L101,L131-L169`、`src/components/scene/Block.tsx#L5-L189`）：
   - **带中心留空的 `13×13` 参数化城市规划网格**：`CityScene.tsx#L56-L101` 在空依赖 `useMemo` 中以步长 `2.0` 遍历 `x, z ∈ [-12, 12]`（共 `13 × 13 = 169` 个网格位），剔除 `Math.abs(x) < 4 && Math.abs(z) < 4` 的中心 `3 × 3 = 9` 格留作地标广场，最终生成 **160 个街区地块**，每个地块占地 `1.6 × 1.6`（留出 `0.4` 宽街道间距）。每个地块在挂载时随机分配类型、高度与 `appearsInYear = 2016 + Math.floor(Math.random() * 10)`（覆盖 `2016..2025`，至 `2025` 全城竣工）：
     - `park`（概率 `< 0.15`）：固定低矮高度 `0.2`；
     - `tech`（`0.15..0.30`）：高度 `1.5..4.5`，着色取 Google 四色及柔彩版 `techColors`（`#4285F4`、`#EA4335`、`#FBBC04`、`#34A853` 等）；
     - `apartment`（`0.30..0.60`）：高度 `1.0..3.0`，取低饱和米灰/浅彩墙色 `colors`；
     - `office`（`0.60..1.00`）：高度 `0.5..3.5`。
   - **阻尼生长、时间轴联动高光与点击弹跳状态机**（`src/components/scene/Block.tsx#L14-L66`）：
     - `Block` 以 `isVisible = year >= block.appearsInYear` 与 `isTimelineHovered = hoveredYear === block.appearsInYear` 驱动目标缩放与抬升：隐藏时缩至 `0`（当 `scale.length() < 0.01` 时置 `visible = false` 跳过绘制），出现时为 `1`，鼠标悬停或对应年份在时间轴被悬停时放大至 `1.1` 并沿 Y 轴上浮 `+0.3`；每帧通过 `scale.lerp(targetScale, delta * 8)` 与 `MathUtils.lerp(y, targetY, delta * 8)` 平滑逼近。点击已显示地块会瞬时将缩放踢至 `1.3` 产生机械弹跳手感（`Block.tsx#L61-L66`）。
   - **四类几何模块分解与 HDR 泛光设计**（`src/components/scene/Block.tsx#L68-L186`）：
     - `office`（`#L68-L90`）：内层为高金属度低粗糙度暗玻璃核（`#1e293b`、`metalness=0.9`、`roughness=0.1`、`[w-0.1, h, d-0.1]`），外侧按层高 `0.4` 循环包裹水平结构腰线（`Math.max(1, Math.floor(h / 0.4))` 层）并加设屋顶挑檐。
     - `apartment`（`#L92-L123`）：主箱体包裹每 `0.5` 单位一层的外凸方块窗片，其中 `+X` 面偶/奇层交替使用哑光白窗 `#e2e8f0` 与自发光暖黄窗 `#fef08a`（`emissiveIntensity=0.5`），`-X` 与 `+Z` 面填充不同灰阶窗格，顶设女儿墙边框。
     - `park`（`#L125-L154`）：草坪基座上放置两株低多边形树木（圆锥/圆柱树干 + 十二面体 `dodecahedronGeometry` 与二十面体 `icosahedronGeometry` 树冠）。
     - `tech`（`#L156-L186`）：深色内核外包 `wireframe` 结构外框（`w*0.85, h*0.9, d*0.85`）、两侧高亮度灯条以及屋顶水平悬浮全息圆环 `torusGeometry`；灯条与圆环统一关闭色调映射（`toneMapped={false}`、`emissiveIntensity={2}`），精确越过 `Bloom` 的 `luminanceThreshold={0.8}` 阈值，配合 `N8AO`（`aoRadius=0.5, intensity=2`）与 `fogExp2('#020617', 0.025)` 营造体素赛博微缩城市质感（`CityScene.tsx#L106,L156-L168`）。

3. **中心地标 `HeroMonument` 十代程序化演进雕塑**（`src/components/scene/HeroMonument.tsx#L10-L231`）：
   - 外层组持续以 `delta * 0.2 rad/s` 自转（`#L13-L18`），内部按 `year` 条件挂载 10 个独立纯代码雕塑组件（零外部网格），以极简几何隐喻 Google AI 十年演进：
     - `2016`（`Monument2016`，`#L37-L50`）：蓝色金属 Pixel 手机平板 + 白色粗糙 Google Home 圆柱体。
     - `2017`（`Monument2017`，`#L53-L62`）：`drei` `<Float>` 悬浮的翠绿 Transformer 注意力方尖碑。
     - `2018`（`Monument2018`，`#L65-L78`）：红蓝对比的 Duplex 复古餐馆体块与发光顶标。
     - `2019`（`Monument2019`，`#L81-L94`）：金色网格二十面体包裹高金属内胆的 Sycamore 量子芯片。
     - `2020`（`Monument2020`，`#L97-L117`）：`useMemo` 生成 `20` 颗按极坐标 `angle = i * 0.5`、高度 `y = (i / 19) * 4` 螺旋排布的 AlphaFold 蛋白质双色球链。
     - `2021`（`Monument2021`，`#L120-L139`）：黑金 Tensor TPU 底座之上托举 `meshPhysicalMaterial`（`transmission={0.9}, roughness=0`）透射玻璃状 Project Starline 舱体。
     - `2022`（`Monument2022`，`#L142-L163`）：Imagen 广告牌，在 `useFrame` 中每帧用 `setHSL((t * 0.5) % 1, 0.8, 0.5)` 连续循环色相与自发光颜色。
     - `2023`（`Monument2023`，`#L166-L179`）：蓝色内核嵌套红色 `wireframe` 外骨架，象征从 Bard 向原生多模态 Gemini 的架构重塑。
     - `2024`（`Monument2024`，`#L182-L191`）：大幅上下漂浮（`speed={3}, floatIntensity={2}`）的紫色环面结 `torusKnotGeometry`，呼应 Project Astra 多模态实时音视频流。
     - `2025–2026`（`Monument2025`，`#L194-L231`）：中心发光八面体 `octahedronGeometry` 外围绕 **50 个 `THREE.InstancedMesh` 金色立方体智能体**；`useFrame` 中复用单个 `dummy = new THREE.Object3D()` 计算每颗粒子沿三角函数交织轨道的位移、自转与缩放呼吸（`0.2 + sin(time + i) * 0.1`），写回 `setMatrixAt` 并标脏 `instanceMatrix.needsUpdate = true`。

4. **零音频文件 Web Audio 程序化声景合成器**（`src/utils/audio.ts#L1-L118`、`src/App.tsx#L49-L75`）：
   - **AudioContext 生命周期与静音耦合**：`AudioSynthesizer` 单例在首次 `click` / `keydown` / `touchstart` 时调用 `init()` 创建 `window.AudioContext || webkitAudioContext`（仅执行一次并立即摘除三类事件监听器，`App.tsx#L58-L75`），`updateAmbientForYear` 与 `playClickSound` 在运行前均检查 `ctx.state === 'suspended'` 并尝试 `resume()`（`src/utils/audio.ts#L11-L19,L52-L54,L96`）。
   - **双振荡器 + 低通滤波连续信号链**（`#L26-L45`）：`ambientOsc1` 与 `ambientOsc2` 并联送入单个低通 `BiquadFilterNode`（`filter.type = 'lowpass'`），经主增益节点 `ambientGain`（初值 `0`）输出至 `ctx.destination`（注意：源码 `audio.ts#L1-L118` **未使用噪声 `AudioBuffer` 或卷积混响**，完全以纯波形振荡器合成环境底噪）。
   - **年份归一化驱动的三阶段音色与滤波器包络**（`#L47-L92`）：将 `year` 线性映射为 `progress = clamp((year - 2016) / 10, 0, 1)`，通过指数时间常数平滑（`setTargetAtTime`）驱动三组参数：
     - **增益包络**：非静音时目标增益随时代推进从 `0.05` 温和抬升至 `0.10`（`0.05 + progress * 0.05`，时间常数 `0.5 s`），静音时降至 `0`；
     - **低通滤波扫频**：截止频率从沉闷暗哑的 `150 Hz` 一路开启至 `2150 Hz`（`150 + progress * 2000`，时间常数 `1 s`），模拟从早期深沉计算时代走向高频明晰智能时代的听感演化；
     - **时代分档振荡器波形与和声**：
       - `progress <= 0.3`（2016–2019）：双 `sine` 波构成 `55 Hz`（A1）与 `55.5 Hz` 的微弱拍频低鸣（`0.5 Hz` 相位拍音）；
       - `0.3 < progress <= 0.7`（2020–2023）：切换为 `triangle`（`110 Hz`，A2）+ `sine`（`165 Hz`，E3）纯五度和声；
       - `progress > 0.7`（2024–2026）：切换为谐波丰富的 `sawtooth`（`110 Hz`）+ `square`（`220 Hz`，八度），配合滤镜全开形成合成器未来感音色。
   - **瞬态交互点击音（`playClickSound`）**（`#L94-L115`）：每次触发新建临时 `sine` 振荡器与 `GainNode`，在 `0.1 s` 内将频率从 `800 Hz` 指数俯冲至 `100 Hz`（`exponentialRampToValueAtTime`），同时将增益从 `0.3` 指数衰减至 `0.01`，并在 `currentTime + 0.1` 自动 `osc.stop()`。

5. **从 `Google-I-O-2026-Journey` 到 `Amdavad Nagri` / `Loyola Hall` 的架构演进谱系（Architectural Lineage）**：
   - 结合 `drashyakuruwa/Google-I-O-2026-Journey@0a92c98`（2026-05 提交，面向 Google I/O 2026 倒计时的 AI Studio 原型）与作者后续发布的 *Amdavad Nagri* 三部曲，可以清晰识别同一套工程基因在半年内的三次量级跃迁：
     1. **程序化模块化建造基因（从抽象城市网格到测绘级现代主义建筑）**：在本仓库中，`CityScene.tsx` 用 `13×13`、间距 `2.0` 的规则格网编排参数化街区 `Block.tsx` 与中心 `HeroMonument.tsx`（零 `.glb` 资产）；到了 *Amdavad Nagri* Chapter 01 *Sabarmati Monsoon*，作者下潜至单文件纯 WebGL2 SDF 数学渲染（支持 `16×` 无损缩放）；Chapter 02 *Patang* 将其扩展为 3,000+ OpenStreetMap 建筑与多座手写地标；最终在 Chapter 03 *Loyola Hall (1966)* 中，作者在 **Gemini 4 Neon + Antigravity + Swarm** 协作下回归并极度深化了本仓库的「规则模数网格 + 参数化建筑构件」范式——把 `13×13` 随机街区进化为真实还原建筑师 Hasmukh C. Patel 设计的 **`13×10` 错位 `7.5 m` 结构柱网**，每个网格单元通过与 `Block.tsx` 高度同源的声明式分区描述符携带四面墙体/百叶/砖墙/门窗边属性、井字梁吊顶（`coffer` / `hall-coffer`）、地面铺装及室内外声学材质（`zero 3D model files`），构筑出交叉砖柱、水磨石/Kota 石地坪、悬挑圆形采光洞（Oculus）混凝土楼梯、倒影池与双曲薄壳礼堂，并引入 `Golden Hour`（含斜切 Clay 白模对比滑块）、`Archival 1966` 与 `1:100 Scale Model` 三套实时视觉模式。
     2. **时间轴叙事向多模态空间导播台的演进**：本仓库的 `timeline.ts` + `App.tsx` 还停留在「11 个年份状态切换 + 固定正交相机 + 灯光闪光」的线性播放器；到了 *Loyola Hall*，线性时间轴进化为 **64 秒 8 镜电影导播巡游（Cinematic Tour）**，并与桌面 `WASD`/移动端虚拟摇杆双层第一人称漫游、自由轨道检视（`1.0×–4.0×` 缩放）以及带实时相机雷达箭头的 **19 个 1966 年 HCP 原版平面图/剖面图点击传送锚点（GF 1–13、FF 1–6）** 融为一体，完成从「被动看时间条」到「图纸即空间索引」的交互跃升。
     3. **零文件 Web Audio 合成器的连续演进**：本仓库 `src/utils/audio.ts` 确立了「手势懒初始化 `AudioContext` + 进度驱动 `BiquadFilterNode` 低通截止频率 + `exponentialRamp` 瞬态点击音」的极简管线；后续 *Patang* 在此基础上加入了 `DynamicsCompressorNode`、Paul Kellet 粉红噪声/白噪声 `AudioBuffer` 与室内外玻璃隔音低通切换（`860 Hz` 室内 ↔ `16.8 kHz` 露天观景台）；而 *Loyola Hall* 则进一步把城市网格的区块定义与声学引擎打通，为微缩点击音叠加带通噪声瞬态（`1120 -> 700 Hz` 配 `2400 Hz Q=1.6`）、增设延迟自动节点清理队列与后台挂起计时器，并使环境声景按玩家所处格网单元的 `acousticSurface` 与 `isIndoors` 属性在印度楝树庭院、井字梁大厅与倒影池间空间动态响应。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **100% 代码自足的快速原型闭环**：单仓源码总计不足 800 行 TypeScript/TSX，不依赖任何外部模型或音频 CDN，在原型验证期即可通过 `N8AO` + `Bloom` + `fogExp2` 与 `AudioSynthesizer` 同时交付完整的视觉氛围与听觉弧线。
  - **时间轴悬停到三维空间的高光逆向映射**：`App.tsx` 底部时间轴圆点的 `onPointerEnter` 直接穿透到 `Block.tsx` 的 `isTimelineHovered`（抬升 `+0.3` 并缩放 `1.1×`），让用户在浏览文字时间线时直观定位城市中对应的历史增量区块。
  - **年份驱动声学滤波器的极简情感映射**：仅凭两个振荡器与 `150 Hz -> 2150 Hz` 单低通滤波器随进度开启，就用不到 120 行代码做出了从 2016 低沉基频到 2026 合成器明亮泛音的听觉叙事曲线。
- **局限、隐含假设与潜在坑点**：
  - **非确定性随机城市布局（每次刷新重构）**：`CityScene.tsx#L68-L88` 直接调用 `Math.random()` 而非带种子的 PRNG（如 Mulberry32），导致每次重载页面城市天际线、地块颜色与 `appearsInYear` 分布都会完全改变，不利于固定视角截图复现或导播机位锁定。
  - **未使用合批/实例化带来的大量 Draw Call**：除 `Monument2025` 的 50 颗轨道粒子使用了 `THREE.InstancedMesh`（`HeroMonument.tsx#L225`）外，160 个 `Block` 各自渲染多层嵌套 `<mesh>`（`office`/`apartment` 每栋可达 6–20 个独立网格且各自挂载新 `boxGeometry` 与 `meshStandardMaterial` 实例），同时开启 `castShadow`/`receiveShadow` 与 `EffectComposer multisampling={4}` + `N8AO`，在低端核显或移动端 GPU 上存在较高顶点与材质切换开销（`Block.tsx#L71-L185`、`CityScene.tsx#L156-L161`）。
  - **隐式全局光标副作用与定时器闭包细节**：`Block.tsx#L55,L59` 直接改写 `document.body.style.cursor`，若组件在悬停态被卸载或快速切换年份未触发 `onPointerLeave` 可能残留手型光标；`App.tsx#L58-L75` 将 `currentYear` 列入首次交互监听器 `useEffect` 的依赖项，若用户在 `3 s` 自动推进一次后才首次点击页面，旧监听器会先执行一次重绑（虽 `audioSynth.init()` 有 `isInitialized` 幂等守卫不会重复建图）；此外 `playClickSound()`（`audio.ts#L94-L115`）每次点击新建 `OscillatorNode` 与 `GainNode` 后未显式 `disconnect()`，若高频连点可能短时堆积已结束节点引用（后续在 *Loyola Hall* 中通过 `scheduleCleanup` 修复）。
  - **AI Studio 脚手架冗余依赖与环境变量泄漏风险提示**：`package.json#L14,L21-L22` 含 `@google/genai`、`express`、`dotenv`，且 `vite.config.ts#L10-L12` 通过 `define` 将 `process.env.GEMINI_API_KEY` 内联进前端构建产物；若直接沿用该模板并在 `.env` 中填入真实密钥打包部署，会把 API Key 暴露在公开客户端 JS 中。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **零文件程序化 Web Audio 状态音景引擎（移植 `src/utils/audio.ts`）**：对于需要零首屏音轨延迟的产品演示、数据大屏或交互式长文，可直接抽离 `AudioSynthesizer` 的「手势惰性唤醒 + 单一连续进度 `progress ∈ [0,1]` 驱动 `lowpass` 截止频率与波形分档 + `exponentialRamp` 瞬态点击音」架构，并补全 `scheduleCleanup` 节点断开与 `AudioBuffer` 程序化噪声层（如粉红噪声雨声/环境风声）。
  2. **三维格网区块驱动的时间线叙事骨架（`TIMELINE_DATA` + `CityScene` + `Block`）**：适用于任意年度回顾、路线图发布或版本演化可视化项目——用统一的状态键（年份/版本）同时驱动 2D 毛玻璃 HUD 卡片、3D 地块显隐动画（`scale.lerp`）与时间轴悬停空间反查，若街区数超过 100 栋建议将同类子构件改为共享 `BufferGeometry`/`Material` 或 `InstancedMesh` 以压低 Draw Call。
  3. **多时期符号化程序地标槽位（`HeroMonument.tsx`）**：将中心舞台拆分为按状态键切换的无资产微雕塑组件，用基础几何原语、材质物理透射（`transmission`）、HSL 实时色相循环与 `InstancedMesh` 粒子群表达抽象技术概念，可零美工依赖快速搭出极具辨识度的首屏主视觉。
- **关联 Pattern**：[zero-asset-procedural-architecture-and-plan-walkthrough](../patterns/zero-asset-procedural-architecture-and-plan-walkthrough.md)
