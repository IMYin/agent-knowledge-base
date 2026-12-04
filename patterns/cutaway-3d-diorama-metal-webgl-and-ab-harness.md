---
title: "立体剖面 3D 微缩沙盘、Metal ANGLE 安全着色器、单文件离线交付与双盲 A/B 评测台模式（Cutaway 3D Diorama, Metal WebGL2 Safety & A/B Arena）"
date: 2026-11-27
tags:
  - pattern
  - threejs
  - webgl2
  - procedural-architecture
  - cutaway-diorama
  - metal-angle
  - singlefile
  - cad-callout
  - web-audio
  - ai-benchmark
sources:
  - "../repos/finiking__model-lab.md"
  - "../repos/mrdoob__three.js.md"
summary: "面向有界展台 1:150 多层立体建筑剖面沙盘的零外链 WebGL2 工程管线：涵盖垂向高程契约与反 AI Slop 构件黑白名单 + 盲审双尺度 QA、macOS Chrome Metal ANGLE 零折射/零 NaN/雪天防白化多气候光学、动态 HUD 避让两遍扫描 CAD 引线与单文件离线打包 + window.__* 锁步验片母带，以及双 iframe GPU 让渡 A/B 竞技场。"
domain: "frontend"
verdict: "剖面沙盘 Metal 安全着色器、避让引线与双盲评测台"
summary_en: "Zero-external WebGL2 blueprint for 1:150 cutaway dioramas with Metal ANGLE shader rails, 2-pass CAD callouts, and dual-iframe GPU-yield evals."
visibility: "public"
---

# 立体剖面 3D 微缩沙盘、Metal ANGLE 安全着色器、单文件离线交付与双盲 A/B 评测台模式（Cutaway 3D Diorama, Metal WebGL2 Safety & A/B Arena）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要纯代码构建**有界展台式 `1:150` 多层垂直剖面城市/建筑微缩沙盘**（典型真实跨度 `~24–38 m`，含胡桃木底座、低眩光亚克力截平面与多层穿梭交通/室内外细部），且要求**零外部 `.glb`/贴图/`.mp3`/CDN**、离线双击 `file://` 或嵌入式 `<iframe>` 运行的单一 HTML 交付物（`dist-wall/index.html`）。
  - 交互体验聚焦于 3/4 轴测检视、多气候实时光学切换（雨夜/晴昼/初雪）、`Key 4` 垂向爆炸拆解与 3D→2D CAD 标注联动，并需在 macOS Chrome Metal ANGLE 后端下零报错、零 `NaN` 黑块运行且通过无头浏览器锁步验片与 60fps 母带录制。
  - 需要搭建多模型同题盲测对比展厅（双 `<iframe>` 同屏 PK + 光学帘幕预览 + 源码/成片分层归档）。
- **什么时候不该用（过度设计信号）**：
  - 目标是水平铺开的校园/建筑群第一人称双层步行漫游与 2D 历史扫描平面图雷达联动（应走 [zero-asset-procedural-architecture-and-plan-walkthrough](zero-asset-procedural-architecture-and-plan-walkthrough.md)）。
  - 只需将 3–5 步线性流程画成单张 `3:4` 静态微缩剧场插画，无需 360° 实时透视、精确工程尺标或物理模拟（应走 `ZSeven-W/craft-skills` 的 `$single-path-process-diorama` 生图工作流）。
  - 目标是数万栋开放城市体块、OSM 路网流式调度与远程 Cycles 离线光追（应走 procedural-world-and-camera-rig-pipeline）。

## 问题本质

- **多维耦合的三类系统性失效**：AI 端到端生成高密度三维立体剖面沙盘时，常在三个层面同时失守：
  1. **几何穿模与 AI Slop 低模简化**：缺乏垂向标高隔离与构件黑白名单，导致单轨直接穿透实心大楼、植被退化为二十面体球、临街店铺简化成发光贴图矩形、地下盾构拱肋遮挡剖面视角；
  2. **macOS Chrome Metal ANGLE 图形后端崩坏**：盲目启用 `MeshPhysicalMaterial({ transmission > 0 })` 与 `HalfFloatType` MSAA `EffectComposer` 碰撞引起玻璃后景消失，未钳位的 GLSL `pow()` 产出 IEEE 754 `NaN` 毒化 Bloom 金字塔，或初雪模式粒子与积雪齐白过曝；
  3. **不可机检的黑盒交付与契约漂移**：自由运行的 `requestAnimationFrame`、外网资源泄漏、写死边距的 2D 标牌撞车、实时 `setInterval` 音频漂移以及字段枚举漂移（如 `'day'` vs `'sun'`），使作品既无法客观评分也无法稳定打包成片。
- **本模式以四条正交工程契约逐一消除上述失效**：**可执行垂向剖面规格与自动合批/盲审门禁**、**Metal ANGLE 安全着色器与零白化多气候光学**、**两遍扫描防撞 CAD 引线 + 零外网单文件封装 + `window.__*` 锁步验片母带**，以及**GPU 让渡型双 `<iframe>` 盲测竞技场**。

## 标准解法与最小实现骨架

### 1. 可执行多层剖面规格、自动合批图集与前置盲审双尺度契约

1. **`1:150` 物理缩尺与 `+16m / 0m / -10m` 垂向标高栈**：
   - 将展台锁定在明确三维包围盒内（如 Astra `1 unit = 2 m` 横向 `~38m × 16.5m` 与 Neon `1 unit ≈ 1 m` `24m × 20m` 纵深方盒），把所有构件严格锚定至三层高程：
     - **`TIER +1`（`+14m`–`+18m`）**：7 层山城居民塔楼（第 3–5 层凿出真实中空穿楼结构洞口 `pass = j >= 2 && j <= 4`，见 `astra/src/architecture.ts#L220-L400`）+ 带门框护圈/抱轨胶轮裙板的 4 编组跨座式单轨 + 干净脱离屋顶轮廓的 X 桁架双塔长江索道；
     - **`TIER 0`（`0m`–`+7m`）**：青苔砂岩堡坎与青石板梯坎衔接巴渝吊脚楼（`吊脚立柱`、`穿斗`斜撑、`美人靠`、GPU 实例化 `小青瓦`、`x^4` 曲线反翘 `飞檐翘角`）、3 家 **真实 3D 内凹纵深店铺**（`重庆老火锅`、`山城小面 · 冰粉`、`山城茶馆`）及多段放样倒角出租车/8 骨透明雨伞行人；
     - **`TIER -1`（`-10m`）**：穿山盾构地铁站（`洪崖雨巷站`、黄色凸粒盲道、防过曝格栅灯槽）与 `1969` 双环砌石人防防空洞火锅（21 块外石拱石 + 19 块内红砖拱石沿切线法向对齐，`neon/src/scene/tierUnderground.ts#L1290-L1344`）。
2. **反 AI Slop 构件黑白名单与载具硬件裁剪（配合 [anti-ai-slop-design-and-numeric-prompts](anti-ai-slop-design-and-numeric-prompts.md)）**：
   - **显式禁用列表（Blacklists）**：禁止实心楼体硬穿单轨、禁止二十面体/球体树冠、禁止 `flat glowing rectangles` 平面店招盒子、禁止在主景外硬拼孤立小方块、禁止让盾构拱肋横穿前沿切割列车视线（Astra 止于 `z = 7.62`，`astra/src/ground.ts#L353-L369`；Neon 前唇干净截断 `ribCurve`，`tierUnderground.ts#L899-L913`）。
   - **强制细部白名单（Whitelists）**：树冠必须采用 `2,000+` GPU 实例化 Alpha-Cutout 多叶簇 + 顶点微风着色器配地面湿落叶（Astra `3 × 960 = 2,880` 簇 `alphaTest: 0.34`，`astra/src/life.ts#L307-L398`；Neon `2,480` 交叉双曲面卡片 + `560` 落叶，`neon/src/scene/tierStreet.ts#L2911-L3136`）；运动载具溢出沙盘边缘时开启 `renderer.localClippingEnabled = true`，以对齐底座边界的 `vehicleClipPlanes`（`x = ±12.02`，`neon/src/scene/diorama.ts#L198, #L250-L253`）由 GPU 硬件无缝切除。
3. **Draw Call 压缩双路线与单张 `4096²` 中文招牌图集**：
   - **Astra `bake(root)` 自动化分流（`astra/src/craft.ts#L118-L183`）**：构建期遍历场景树，跳过 `userData.rigid` 动态对象，按 `(material, geometry)` 分组——同构实例 `>= 5` 自动升格 `THREE.InstancedMesh` 并调用 `setColorAt` 写入色差；`< 5` 转为非索引几何写入 `color` 顶点色后执行 `mergeGeometries`，同时深拷贝 `onBeforeCompile` 与 `customProgramCacheKey` 保护自定义风摆/水波着色器。
   - **Neon `optimizeStaticGroup()` PBR 指纹分桶（`neon/src/scene/mergeStatic.ts#L4-L151`）**：对无贴图纯色静态网格按 `std|hex|rough|metal|...` 字符串键合并，把 `~5,000` Draw Calls 压至 `~220`；但**反例教训**：Neon `textures.ts` 为每块牌匾单独新建 `CanvasTexture` 导致材质 `uuid` 唯一而无法合批，中文招牌场景应采用 Astra `sign()`（`astra/src/craft.ts#L193-L277`）的**单张 `4096×4096` 动态行装箱图集 + 共享 `signM` 材质 + UV 子矩形重映射**。
4. **前置 `scene-contract.md` 与盲审双尺度质检（提炼自 `ZSeven-W/craft-skills@01c8ffe`）**：
   - 借鉴 `single-path-process-diorama` 流程：先过 `generate / plan / audit / no_trigger` 适用性闸门，在动笔前写定 6 项 `scene-contract.md`（步数/层数与阅读方向、每单元输入→唯一动作→输出、贯穿载体身份、连续动线与起终点、相邻动作区分证据与背景边界、画幅/文字/预算上限），贯彻**主节点密、连接段静**与**克制浅景深避免后排路网糊成色块**（`SKILL.md#L34-L82`）。
   - 审校先将无提示词的成图/截图交盲审者复述可见节点与路径，再对照契约并在 **`100%` 原图**（查穿模、物理接触、手/工具/轨道悬空）与 **`360–480 px` 缩略图**（查主次对比与动线连通）双尺度打分（`references/qa.md#L5-L27`）；配套只读零依赖校验器 `verify_delivery.py`（`#L37-L305`，流式校验 PNG chunk/扫描行、整数交叉乘法比例与 `reviewed_image_sha256` 哈希防顶包）与 `validate_alpha.py`（`#L25-L89`，查 Alpha 分布与四角透明，防 RGB 假棋盘格）。

```typescript
// 最小骨架：Astra 式静态合批分流 + Neon 式载体硬件裁剪面（来源：astra/src/craft.ts#L118-L183 & neon/src/scene/diorama.ts#L198,L250）
export const VEHICLE_CLIP_PLANES = [
  new THREE.Plane(new THREE.Vector3(1, 0, 0), 12.02),
  new THREE.Plane(new THREE.Vector3(-1, 0, 0), 12.02),
];

export function enableCutawayClipping(renderer: THREE.WebGLRenderer, movingRoot: THREE.Object3D) {
  renderer.localClippingEnabled = true;
  movingRoot.traverse((obj) => {
    if (obj instanceof THREE.Mesh && obj.material) {
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) m.clippingPlanes = VEHICLE_CLIP_PLANES;
    }
  });
}

export function bakeStaticHierarchy(root: THREE.Object3D) {
  const buckets = new Map<string, THREE.Mesh[]>();
  root.traverse((o) => {
    if (!(o instanceof THREE.Mesh) || o.userData.rigid || Array.isArray(o.material)) return;
    const key = `${o.geometry.uuid}:${o.material.uuid}`;
    const list = buckets.get(key) ?? [];
    list.push(o);
    buckets.set(key, list);
  });
  for (const list of buckets.values()) {
    if (list.length >= 5) {
      // 升格为 InstancedMesh + setColorAt 保留实例色差并压降 Draw Call
      promoteToInstancedMesh(list);
    } else if (list.length > 1) {
      // 打平为非索引几何烘焙顶点色并 mergeGeometries（深拷贝 onBeforeCompile / customProgramCacheKey）
      mergeWithVertexColors(list);
    }
  }
}
```

### 2. macOS Chrome Metal ANGLE 安全渲染护栏与多气候光学管线

1. **严禁 `MeshPhysicalMaterial({ transmission > 0 })`，改用零深度写入 Fresnel 亚克力**：
   - Three.js（[`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md)）中 `transmission > 0` 会额外触发全场景折射背景 RenderTarget 抓帧；在 macOS Chrome Metal ANGLE 下叠加 `HalfFloatType` `samples: 4` MSAA 与多层雨雪/蒸汽粒子，极易引起玻璃背后整片黑屏或闪烁。
   - 标准替代方案为 `transmission: 0`（或自定义 `ShaderMaterial`）配 `transparent: true, depthWrite: false, side: DoubleSide`：Astra 用 `0.008 + 0.095 * f`（`pow(..., 3.0)`，`astra/src/ground.ts#L315-L324`），Neon 用 `pow(..., 5.5)` 边缘青辉叠加 `0.025` UV 磨砂边界高光且硬钳 `alpha <= 0.24`（`neon/src/shaders.ts#L307-L345`），零离屏代价即可获得展柜压克力质感。
2. **全着色器 `pow(max(x, 1e-5), y)` 与投影除法防 `NaN`/`Inf` 毒化**：
   - Metal 着色器对法线插值过冲导致的微负底数执行 `pow(x, y)` 或除零会产生 `NaN`/`Inf`，进入 `HalfFloatType` Bloom 降采样链后会污染整块画面。**所有** Fresnel、高斯衰减、高光幂次与反射投影除法必须包裹 `max(..., 1e-5)`（如 Neon `shaders.ts` 全部 12 处 `pow()` `#L80-L416` 及 Astra `ground.ts#L59,L323`、`transit.ts#L423`）。
3. **选择性泛光阈值（`>= 0.90`）与初雪零白化（Zero-Whiteout）调控**：
   - 将 Bloom 起辉阈值锁定在 `>= 0.90` 隔离普通漫反射砖墙（Astra `smoothstep(.94, 1.48, l)`，`optics.ts#L25`；Neon `threshold = 0.92 / 1.06 / 0.98`，`diorama.ts#L305,L565-L619`）。
   - 初雪模式下雪片、积雪屋顶与冷天光叠加最易全屏过曝：必须同时**下调曝光**（Astra `0.97`、`Neon 0.96`）、**压低 Bloom 强度**（Astra `0.185 → 0.105`，Neon `0.40 → 0.30`）、将雪帽改用低于阈值的冷灰蓝哑光色（Neon `0xc2d2e4`，路面钳制 `<= 0.88`），并像 Astra `snowMat`（`architecture.ts#L402-L414`）用 `if (ridges + drift > .95) discard;` 在瓦沟刻意留出深色小青瓦反差。
4. **后处理与湿路面反射二选一架构**：
   - **极简高质路线（Astra `optics.ts` + `water.ts`）**：94 行手写单帧后处理（`4×MSAA` `HalfFloatType` + `DepthTexture` **12-Tap 黄金角 `2.39996 rad` 斜率钳制 SSAO** + 1/4 分辨率 5-Tap 分离高斯 Bloom + `<tonemapping_fragment>`/`<colorspace_fragment>`）搭配 `640×360` **Lengyel 斜截平面（Oblique Near-Plane Clipping）** 真实平面镜反射（静止时 `0.115s` 节流）。
   - **稳定工程路线（Neon `EffectComposer` + 解析光池）**：Three.js 标准 `EffectComposer(HalfFloatType, samples: 4)` → `RenderPass` → `UnrealBloomPass` → `OutputPass`，配 7 光源解析 2D 高斯霓虹倒影与 `reflRaw / (1.0 + reflRaw * 0.95)` 保饱和压缩（`shaders.ts#L157-L215`），彻底省去第二遍几何渲染开销。

```glsl
// Metal ANGLE 安全亚克力截平面 + 安全湿路面反射片元模板（来源：astra/src/ground.ts & neon/src/shaders.ts）
float ndotv = abs(dot(normalize(vNormalW), normalize(cameraPosition - vWorldPos)));
float fresnel = pow(max(1.0 - ndotv, 1e-5), 5.5); // 严禁直接 pow(1.0 - ndotv, ...)
float border = smoothstep(0.025, 0.0, min(min(vUv.x, 1.0 - vUv.x), min(vUv.y, 1.0 - vUv.y)));
float acrylicAlpha = clamp(0.018 + 0.18 * fresnel + 0.08 * border, 0.0, 0.24);

// 湿路面安全投影除法与保饱和压制（防 HalfFloat Bloom 过曝/NaN）
vec2 reflUv = reflected.xy / max(reflected.w, 1e-5);
vec3 reflSafe = reflRaw / (1.0 + reflRaw * 0.95);
gl_FragColor = vec4(clamp(baseLit + reflSafe, 0.0, 0.88), 1.0);
```

### 3. 3D→2D CAD 标注防撞求解、零外网单文件封装与 `window.__*` 锁步验片

1. **动态 HUD 避让两遍扫描 CAD 标注求解器**：
   - 在 `Key 4` 爆炸视图（Astra 层偏 `[+11.0, +0.4, -4.75]`，Neon `[+3.85, +0.3, -3.65]`）下，先将 8 个世界锚点（如动态跟踪索道吊厢、单轨列车）投影至屏幕坐标并分列左右，**实时读取顶部标题栏/气候切换器与底部 Dock 的 `getBoundingClientRect()`** 定出安全区间 `[yMin, yMax]`（或如 Neon 分侧顶界 `leftMinY = 152 / rightMinY = 92`、`maxY = vh - 96`、`minGap = 12`）。
   - 按锚点 `screenY` 升序排列后执行两遍扫描：**Pass 1 正向单调下推**（保证 `cardTop >= max(yMin, prevBottom + gap)`），**Pass 2 反向底部回压**（从 `yMax` 倒推 `cardTop <= min(cardTop, nextTop - cardH - gap)` 并钳至 `yMin`），随后绘制带水平引出段的 SVG 折肘线，并在 `__getDioramaMetrics()` 中实测 `calloutOverlaps === 0 && calloutOutOfBounds === 0`。
2. **零外网单文件打包与 `vite-plugin-singlefile` 坑点避让**：
   - **路线 A（`richardtallent/vite-plugin-singlefile@59e8faa`）**：在 227 行内核中同时兼容 Vite 5–7（`inlineDynamicImports: true`）与 Vite 8 Rolldown（`codeSplitting: false` + `emitFile` 重命名），以 `replace(/<(\/script>|!--)/g, "\\x3C$1")` 阻止 GLSL/模板字符串内出现 `</script>` 或 `<!--` 截断 HTML，用函数式 `.replace(..., () => ...)` 免疫压缩代码中 `$&`/`$$` 替换损坏，并用 `_removeViteModuleLoader` 剔除 `modulepreload` 与 `crossorigin`、用 `findCspProblems` 预警内联冲突。
   - **路线 B（Neon `scripts/build-wall-bundle.mjs#L1-L85`）**：编程式调用 Vite `build()` 锁死 Rollup `format: 'iife'` + `inlineDynamicImports: true`，断言产物有且仅有 **1 个 JS chunk**，注入 `<style>`/`<script>` 并在 `<head>` 写死 `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; ... connect-src 'none'">`（在浏览器层硬阻断任何外网请求）及内联 SVG Data URI 图标。
   - **打包必避五大坑点**：① `vite-plugin-singlefile` 的 `_useRecommendedBuildConfig` 用浅合并 `Object.assign(config, overrideConfig)`（`src/index.ts#L114`），传入 `overrideConfig: { build: { minify: false } }` 会清零 `assetsInlineLimit`/`cssCodeSplit`/`assetsDir`；② `replaceCss` 未转义 `</style>` 且保留 `rel="stylesheet"`（`#L47-L53`）；③ `public/` 下资产与独立导入的 `.svg` 不内联（`README.md#L115-L116`），且资产 Base64 化带来 `~33%` 膨胀；④ `file://` 下 History API、默认 Worker、Streaming WASM 失效，须改 Hash 路由、`?worker&inline` 与 `ArrayBuffer` 解码；⑤ `bundlesToDelete.push(filename)` 在检查 `replacedHtml !== before` 之前执行（`#L174, #L187`），独立未引用 chunk 会被误删。
3. **`window.__*` 确定性钩子、硬件时钟 WebAudio 与双轨 QA / 成片母带（衔接 [deterministic-code-film-contract](deterministic-code-film-contract.md) & automated-motion-and-loudness-qa）**：
   - **4 大必暴全局契约**：`__setDioramaState(opts)`（切换机位/气候/爆炸/标注）、`__advanceSimulation(dt)`（接收步长并置 `manual = true` 冻结自由 `rAF`）、`__setCameraPose(pos, target)`、`__getDioramaMetrics()`（返回 `fps / triangles / drawCalls / calloutBounds / calloutOverlaps / calloutOutOfBounds`）。
   - **枚举与返回 Schema 契约测试（防 Neon 漂移 Bug）**：外部脚本调用 `__setDioramaState({ weather: 'sun' })` 时，若内部写成 `'rain' | 'day' | 'snow'`（`neon/src/types.ts#L3`）且 `if/else` 落入末尾 `snow`（`diorama.ts#L538-L595`），会出现“切晴天变下雪”；且 Astra 直接算好重叠整数计数，Neon 仅返回 `calloutBounds` 坐标，因此必须用 TypeScript 枚举单源定义配 Playwright 契约门禁校验。
   - **硬件时钟 WebAudio + 离线 DSP/60fps 录片**：实时端采用 Astra `while (next < a.currentTime + 0.24)` 音频硬件时钟前瞻调度 + `WaveShaper` `0.82 * tanh` 软削波（`astra/src/audio.ts#L105-L148`），禁用 Neon 实时版 `setInterval(1350)` 防重帧抖动；离线成片复刻 Neon `scripts/render-audio.mjs`（64 位 `Float64Array` 48kHz Schroeder-Moorer 混响，`targetRms = 0.135`，`Peak <= 0.85`）与 `scripts/record-cinema.mjs`（`addInitScript` 冻结页面 `requestAnimationFrame`，以 `1/60s` 步进 1440 帧经 `image2pipe` 喂 `ffmpeg -crf 17`），并在 **macOS 真实 Metal ANGLE**（`--use-gl=angle --use-angle=metal`）下跑 `sanity-check.mjs` / `art-qa.mjs` 验收 **0 控制台错误、0 警告、0 外部请求、0 标牌碰撞**（切勿使用 SwiftShader 软件光栅逃避 Metal NaN 验证，也勿在脚本中硬编码开发机路径与桌面 1 日常 Chrome）。

```typescript
// 最小骨架：两遍扫描动态 HUD 避让 CAD 排版 + window.__* 契约自检（来源：astra/src/main.ts & neon/src/ui.ts）
export interface CalloutItem { id: string; screenX: number; screenY: number; height: number; top: number }

export function layoutCalloutColumn(items: CalloutItem[], safeTop: number, safeBottom: number, gap = 12) {
  items.sort((a, b) => a.screenY - b.screenY);
  // Pass 1：正向单调下推，避让上方 HUD
  let cursor = safeTop;
  for (const item of items) {
    item.top = Math.max(item.screenY - item.height * 0.5, cursor);
    cursor = item.top + item.height + gap;
  }
  // Pass 2：反向顶部回压，避让底部 Dock 且不顶破 safeTop
  let limit = safeBottom;
  for (let i = items.length - 1; i >= 0; i--) {
    const item = items[i];
    item.top = Math.max(safeTop, Math.min(item.top, limit - item.height));
    limit = item.top - gap;
  }
}
```

### 4. 双 Iframe WebGL A/B 盲测竞技场与多模型分工路由（`finiking/model-lab`）

1. **宿主 GPU 让渡与 WebGL 上下文彻底回收（`finiking/model-lab@71e379c`）**：
   - 展厅首页使用降采样（`dpr * 0.72` 上限 `1.5`）FBM 着色器与鼠标引力透镜渲染氛围，一旦 `openStage()`（`index.html#L2764-L2786`）进入单屏/双屏 `<iframe>` 对比舞台，立即设 `shaderState.pausedForStage = true` 停转宿主 `requestAnimationFrame`（`#L2308, #L2772`），把 **100% GPU 算力与显存带宽让渡给子沙盘**；关闭舞台 `closeStage()`（`#L2830-L2861`）时先清零 `$('stage-frames').innerHTML = ''` 强制卸载子 `<iframe>` 释放 WebGL 上下文，再恢复宿主背景。
2. **零 Iframe 光学帘幕预对比与 `sourceArchive` 重资产分离（`lab.finiyang.com` `2026-11-26`）**：
   - 列表页封面通过指针更新 `--split`（夹紧 `8%..92%`）与 3D 视差倾角实现无需启动双 WebGL 实例的光学帘幕对比（`#L2515-L2559`）；当同题扩充到 `3+` 模型时，舞台在 `.pane-tag` 提供 `<select>` 就地改写单侧 `frame.src` 并同步 4 段 Hash `#${d.id}:split:${leftKey}:${rightKey}`（`live:index.html#L2868-L2967`），同时用 `demos.json` 的 `sourceArchive: "play/<slug>/source.zip"` 与 `videoUrl` 将源码包和展示视频拆离 Git 主仓至静态 CDN，由 `scripts/register-demo.mjs`（`#L1-L119`）过滤 `node_modules`/`dist*`/`shot-*.png` 并调用 `ffmpeg` 批量生成 `960:540` 封面。
3. **多模型协同与路由建议**：
   - **单轮快速构建结构克制、光学统一与高精密展板 UI**：优先路由至 `GPT-6.2 Astra (xhigh)` 档位（1 轮 `33m` 交出 `5,136` 行极高复用代码、通用 `bake()` 与 94 行 `optics.ts`）。
   - **近景烟火气密集道具堆叠与全自动脚本工具链补齐**：路由至 `Gemini 4 Neon (XHigh)` 多轮迭代（`66m 42s` 产出 `11,876` 行精细街巷构件 + `sanity-check` / `art-qa` / `render-audio` / `record-cinema` 工具链），但**必须在流水线末尾强制注入契约/枚举测试**拦截字段漂移。

### 5. 参考实现对照（GPT-6.2 Astra vs Gemini 4 Neon vs Craft Skills）

| 工程维度 | GPT-6.2 Astra（`chongqing-astra`） | Gemini 4 Neon（`chongqing-neon`） | `ZSeven-W/craft-skills`（生图工作流对照） |
|---|---|---|---|
| **构建方式与耗时** | `xhigh` **1 轮** `33m 00s` · `5,136` 行 · `617 KB` | `XHigh` **V1–V3 三轮** `66m 42s` · `11,876` 行 · `767 KB` | 生图前 6 项 `scene-contract.md` + 最多 2 次局部锁定修订 |
| **空间缩尺与剖面** | `1u=2m`（`~38m×16.5m`），正面并排剖切地铁与防空洞 | `1u≈1m`（`24m×20m`），正面地铁 + 右崖壁 `+X=12.02` 防空洞 | 3–5 步连续非宫格单路径微缩场景（禁做精确工程图） |
| **合批与招牌图集** | 通用 `bake(root)`（`>=5` `InstancedMesh`，`<5` 顶点色合并）+ **`4096²` 单图集** | 显式池 + `optimizeStaticGroup()` PBR 分桶（`~5k→220`）+ `localClippingEnabled` | 不适用（一次性栅格图像生成，禁逐站拼接） |
| **Metal 光学与湿路** | 自研 **94 行 `optics.ts`**（4×MSAA+12Tap AO）+ `640×360` Lengyel 平面镜反射 | `EffectComposer` + `UnrealBloomPass(0.92)` + 7 光源解析高斯光池 | `validate_alpha.py` 四角真透明与双背景边缘检查 |
| **CAD 标注与自检** | `getBoundingClientRect()` 动态safe-zone + 内建 `calloutOverlaps` 计数 | 左右固定顶界 + 导出 `calloutBounds` 交外部 `art-qa.mjs` 校验 | `verify_delivery.py` 流式 PNG 验真 + SHA-256 防旧图顶包 |
| **单文件与音画母带** | `vite-plugin-singlefile` + **`currentTime+0.24s` 硬件时钟** + `0.82*tanh` | Rollup IIFE + **`connect-src 'none'` CSP** + 离线 `48kHz WAV` + `60fps` `image2pipe` | 纯标准库 Python / Node 零外部网络请求运行校验 |
| **契约一致性表现** | 严格遵循 `'sun'` 与 `calloutOverlaps` 规范 | 存在 **`'day'` vs `'sun'`** 枚举漂移与硬编码本机路径瑕疵 | 通过 `cases.yaml` 与 `check_release.py` 强制门禁隔离 |

### 6. 最小落地清单（Minimal Implementation Checklist）

1. **锁定前置空间与组件契约**：写定 `scene-contract.md`（标高栈 `+16m/0m/-10m`、`1:150` 缩尺、构件黑白名单、气候枚举 `'rain' | 'sun' | 'snow'` 与 `window.__*` 接口签名）。
2. **构建零外链程序化几何与合批引擎**：所有店招统一打入单张 `4096×4096` Canvas 图集共享材质；对静态网格走 `bake()`（`>=5` 转 `InstancedMesh`），对越界动态交通工具挂 `x = ±bounds` `localClippingEnabled` 裁切面。
3. **注入 Metal ANGLE 安全渲染护栏**：全域禁 `transmission > 0`，改以 `depthWrite: false` Fresnel 亚克力；所有 GLSL `pow()` 底数与反射透视除法包裹 `max(..., 1e-5)`；初雪档把 Bloom 阈值抬至 `>= 0.90` 并降曝光至 `0.96–0.97`、瓦沟镂空露底。
4. **实现动态避让标注与硬件时钟声景**：`Key 4` 爆炸标注通过实时 `getBoundingClientRect()` 执行“正向推开 + 反向回夹”两遍求解并绘制折肘引线；WebAudio 用 `AudioContext.currentTime + 0.24s` 前瞻循环驱动。
5. **严格离线单文件打包**：选用 `vite-plugin-singlefile`（避开 `overrideConfig.build` 浅覆盖与 `public/` 外链）或 Rollup `iife` 内联脚本并注入 `default-src 'none'; connect-src 'none'` CSP。
6. **Headless Chrome Metal 自动化双尺度验收**：在支持 `--use-gl=angle --use-angle=metal` 的受控隔离浏览器中调用 `window.__setDioramaState` / `__advanceSimulation` / `__getDioramaMetrics`，检查 0 报错/0 警告/0 外网请求、`'sun'`/`'rain'`/`'snow'` 切换无掉分支、0 标牌碰撞，并按 `100%` + `360–480px` 盲审穿模与路径。
7. **离线母带合片（如需视频展示）**：冻结 `requestAnimationFrame` 以 `1/60s` 步进 `image2pipe` 推 `ffmpeg -crf 17`，并合入 `Float64Array` 离线渲染的 `48 kHz` WAV（`RMS=0.135`, `Peak<=0.85`）。
8. **挂入 Model Lab 盲测展厅**：通过 `scripts/register-demo.mjs` 抽帧归档、`pausedForStage = true` 保证宿主背景零抢占、`closeStage()` 清空容器释放上下文。

## 反模式与常见踩坑

- **反模式 1：在 `HalfFloatType` MSAA 后处理下使用 `MeshPhysicalMaterial({ transmission > 0 })`**：在 macOS Chrome Metal ANGLE 后端下必然引发离屏折射与 MSAA Resolve 冲突，造成玻璃后方场景黑块或严重闪烁掉帧；必须改用 `transmission: 0` + `depthWrite: false` Fresnel 着色器。
- **反模式 2：未钳位的 GLSL `pow(1.0 - ndotv, k)` 直接进入 `UnrealBloomPass`**：法线插值过冲产生微负数底数并生成 `NaN`，在 5 级模糊金字塔内扩散成全屏黑斑/洋红闪块；所有幂函数与透视除法必须加 `max(..., 1e-5)`。
- **反模式 3：每块招牌新建独立 `CanvasTexture` 阻断静态合批**：独立纹理生成唯一材质 `uuid`，直接使 `optimizeStaticGroup()` 失效；大量中文路牌必须合并到单张动态图集并重映射 UV。
- **反模式 4：误用 `vite-plugin-singlefile` 的 `overrideConfig` 与忽视 `</style>` / `public/` 漏洞**：`Object.assign(config, overrideConfig)` 会整块覆写并清零 `assetsInlineLimit`/`cssCodeSplit`；`public/` 与 `.svg` 默认不内联、`</style>` 未转义、`bundlesToDelete` 先入队后匹配均会导致假单文件或产物破损。
- **反模式 5：实时音乐用 `window.setInterval` 触发音符调度**：重负载掉帧或标签页切回时产生明显节奏抽搐与音符堆叠；必须统一以 `AudioContext.currentTime` 前瞻窗口驱动。
- **反模式 6：契约枚举漂移与测试脚本硬编码本机路径**：`types.ts` 擅自将 `'sun'` 改为 `'day'` 导致调用方传入 `'sun'` 时掉入 `snow` 分支；自动化脚本把开发机 `/Users/...` 或日常 Chrome 路径写死，导致跨环境复用失败且污染桌面浏览器。
- **反模式 7：初雪模式未降曝光与 Bloom 阈值**：雪花、`0xffffff` 屋顶与强冷光直接引爆泛光形成刺眼白墙，必须同步压低 `toneMappingExposure <= 0.97`、雪面漫反射用冷灰蓝（如 `0xc2d2e4`）且阈值 `>= 0.98`。

## 源码锚点与参考

- 源码实例：
  - [`finiking/model-lab@71e379c`](../repos/finiking__model-lab.md)（含 `lab.finiyang.com` `2026-11-26` 与 `chongqing-astra/source.zip`、`chongqing-neon/source.zip` 完整源码锚点）
  - `richardtallent/vite-plugin-singlefile@59e8faa`
  - `ZSeven-W/craft-skills@01c8ffe`
  - [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md)
- 关联工程模式：[anti-ai-slop-design-and-numeric-prompts](anti-ai-slop-design-and-numeric-prompts.md) · [zero-asset-procedural-architecture-and-plan-walkthrough](zero-asset-procedural-architecture-and-plan-walkthrough.md) · [deterministic-code-film-contract](deterministic-code-film-contract.md) · automated-motion-and-loudness-qa · procedural-world-and-camera-rig-pipeline
- 2026-11-28 相关模式：[papercraft-threejs-diorama-film-and-webcodecs-capture](papercraft-threejs-diorama-film-and-webcodecs-capture.md)（同属 three.js 微缩沙盘，但走哑光纸 BRDF + PCSS + 移轴，适合纸艺/立体书而非金属玻璃剖面）
