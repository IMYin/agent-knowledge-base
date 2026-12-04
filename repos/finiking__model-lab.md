---
title: "finiking/model-lab"
date: 2026-11-27
repo: "finiking/model-lab"
commit: "71e379c"
tags: ["webgl", "threejs", "glsl", "procedural-3d", "webaudio", "ai-benchmark", "singlefile"]
summary: "Model Lab 双盲对比竞技场及线上两版《8D 魔幻山城 · 重庆折叠立体沙盘》（GPT-6.2 Astra 与 Gemini 4 Neon）源码级深度拆解。"
domain: "frontend"
verdict: "单文件 3D 双盲评测台，拆解重庆沙盘零外链与渲染防坑"
summary_en: "Single-file WebGL A/B benchmark arena plus source audits of Chongqing 8D dioramas covering Metal ANGLE NaN guards and draw-call batching."
visibility: "public"
---

# finiking/model-lab

- **仓库地址**：https://github.com/finiking/model-lab
- **在线竞技场**：https://lab.finiyang.com/
- **审计 Commit**：`71e379c`（`71e379ca9c4f9c733d1b0b846d41aaf4ff68bbb8`, `2026-11-15`；并对比 `https://lab.finiyang.com/` 线上 `2026-11-26` 构建与 `play/chongqing-astra/source.zip`、`play/chongqing-neon/source.zip` 完整源码）

## 定位与解决的真问题

`finiking/model-lab` 是独立开发者 finiyang 构建的**重交互前端 / 程序化 3D WebGL AI 编码评测竞技场（Model Lab）**：所有参赛作品均以**单文件（zero-runtime-dependency single-file HTML）**交付，在浏览器内通过**左右分屏双 `<iframe>` 竞技场**与**光学帘幕式 A/B 滑块**直接并排盲测对比多个前沿模型的端到端工程产出。

除评测台底座外，本次同时审计了尚未推回 Git 仓库、仅部署在 `https://lab.finiyang.com/` 的旗舰评测题 **`chongqing-8d`（8D 魔幻山城 · 重庆折叠立体微缩沙盘）** 两份完整源码归档——`play/chongqing-astra/source.zip`（GPT-6.2 Astra · `xhigh · 1-Pass · 33m 00s` · `617 KB`）与 `play/chongqing-neon/source.zip`（Gemini 4 Neon · `XHigh · V1–V3 · 66m 42s` · `767 KB`），揭示了高复杂度 Three.js 单文件场景在 Chrome Metal ANGLE 兼容、零外链资源打包、3D→2D CAD 标注避让、程序化声景与无头确定性验片管线上的真实工程解法。

## 技术栈与核心目录结构

- **竞技场平台层（`finiking/model-lab` + `lab.finiyang.com` CDN）**：零构建静态 HTML + 原生 WebGL2 背景着色器 + `Node.js` 注册脚本（`scripts/register-demo.mjs` + `/opt/homebrew/bin/ffmpeg` 封面抽帧）+ Rollup IIFE 单文件 CSP 打包器（`demos/tp7-field-deck/scripts/build-wall-bundle.mjs`）+ Playwright 交付验证脚本。
- **重庆 8D 沙盘双方案对照**：
  - `chongqing-astra/source.zip`：`Three.js ^0.180.0` + `Vite ^7.1.9` + `vite-plugin-singlefile ^2.3.0`，TypeScript `4,028` 行（11 个 `src/*.ts`）+ `src/style.css` `959` 行，总计 `6,407` 行（含 `package-lock.json`）。
  - `chongqing-neon/source.zip`：`Three.js ^0.186.1` + `Vite ^6.3.0` + 自研 Rollup IIFE + CSP 单文件打包脚本，TypeScript `9,829` 行（11 个 `src/**/*.ts`）+ `src/styles.css` `335` 行 + Playwright/Audio 工具脚本 `1,212` 行，总计 `11,876` 行。

```text
finiking/model-lab (git @ 71e379c, updatedAt 2026-11-15: 5 主题 / 8 构建)
├── index.html                  # 主站：FBM 光晕背景 Shader + Hero/Card A/B 帘幕 + 双 iframe Stage 竞技场
├── demos.json                  # 仓库内主题索引（含 sourceDir / variants[].sourcePath）
├── scripts/register-demo.mjs   # 产物归档：过滤黑名单 → 拷贝 dist-wall → ffmpeg 抽 cover.jpg → 写入 demos.json
├── demos/<slug>/               # 含 PROMPT.md、scripts/verify-play.mjs、scripts/verify-delivery.mjs、codex-timing.json
└── play/<slug>/index.html      # 单文件可运行产物目录

lab.finiyang.com (live @ 2026-11-26: 13 主题 / 27 构建，通过 sourceArchive/videoUrl 分离重资产)
├── index.html                  # 新增 3+ 模型 <select> 分屏选择器、4 段 URL Hash、源码压缩包与 MP4 展示链接
├── demos.json                  # 新增 chongqing-8d / biolume-abyss / leica-rangefinder 等 8 个新主题及 pocket-planet astra
└── play/
    ├── chongqing-astra/        # GPT-6.2 Astra 单文件产物 + source.zip (4,028 行 TS)
    │   ├── vite.config.ts
    │   ├── index.html
    │   └── src/{main,optics,water,audio,ambience,finishes,craft,architecture,ground,transit,life}.ts
    └── chongqing-neon/         # Gemini 4 Neon 单文件产物 + source.zip (9,829 行 TS + 5 个运维脚本)
        ├── PROMPT.md
        ├── scripts/{build-wall-bundle,sanity-check,art-qa,record-cinema,render-audio}.mjs
        └── src/{main,types,audio,ui,shaders,textures}.ts + scene/{diorama,mergeStatic,tierSkyRail,tierStreet,tierUnderground}.ts
```

## 核心实现源码级剖析（附文件路径与行号）

### 1. Model Lab 竞技场底座：双 `<iframe>` 并排对比、背景 GPU 让渡与 Git / CDN 分层

1. **宿主背景 Shader 与 GPU 算力让渡**：
   - `index.html#L78-L116` 声明全屏底层 `#gl-backdrop`、`.architectural-grid` 与 `.film-grain`。
   - `index.html#L2132-L2158` 定义 5 套调色板目标（`default` / `gemini` / `openai` / `kimi` / `split`），由 `setShaderMood()` 在悬停不同模型卡片或开启 A/B 分屏时平滑插值过渡。
   - `index.html#L2160-L2325` 的 `initBackdropShader()` 以 `dpr * 0.72`（上限 `1.5`）降采样渲染 5 层旋转 FBM 噪声（`mat2(0.80, 0.60, -0.60, 0.80)`）并叠加鼠标引力透镜形变 `lens = exp(-dist * dist * 5.5)`。关键工程细节在 `#L2308`：当 `!shaderState.enabled || shaderState.pausedForStage || document.hidden` 时直接停转 `requestAnimationFrame`；一旦 `openStage()`（`#L2764-L2786`）激活分屏舞台，`#L2772` 立即置 `shaderState.pausedForStage = true`，将 100% GPU 算力让渡给子 `<iframe>` 内的重型 3D WebGL 沙盘；关闭舞台 `closeStage()`（`#L2830-L2861`）时先将 `$('stage-frames').innerHTML = ''` 彻底销毁子 `<iframe>` 及其 WebGL 上下文，再恢复宿主背景渲染。

2. **Hero 与卡片级 A/B 光学帘幕对比器**：
   - `index.html#L2515-L2559`、`#L2658-L2678`、`#L2732-L2742` 实现了无需启动 `<iframe>` 即可在封面图上实时对比两模型画面的光学帘幕：通过指针坐标实时更新 CSS 变量 `--split` / `--card-split`（夹紧在 `8%..92%`）与 3D 视差倾角 `--rx` / `--ry`，让评审者直接在列表页拖拽/悬停扫描同一视角下两个模型的渲染差异。

3. **双 `<iframe>` 舞台、多变体 `<select>` 切换与 URL Hash 深链（Git vs 线上演化）**：
   - 仓库版 `index.html#L1676-L1803` 与 `mountStageFrames()`（`#L2830-L2861`）在 `split` 模式下固定对 `d.variants.slice(0, 2)` 建立 `grid-template-columns: 1fr 1fr`（移动端 `<820px` 回落为上下 `1fr / 1fr`）双面板，通过 `syncFromHash()`（`#L2888-L2894`）解析路由；`srcUrlFor(relPath)`（`#L2428-L2433`）将路径拼为 GitHub `blob/main/` 或 `tree/main/` 地址。
   - 对比 `lab.finiyang.com` 线上版（`live:index.html` 与 `live:demos.json`），平台已完成关键升级以应对 **3+ 模型同台**与**重资产脱钩**：
     - `live:demos.json#L1-L620` 显示线上从仓库的 `2026-11-15`（5 主题 / 8 构建）扩充到 `2026-11-26`（**13 主题 / 27 构建**），新增 `chongqing-8d`（`#L9-L54`）、`biolume-abyss`（`#L56-L100`）、`leica-rangefinder`（`#L102-L158`）、`polar-icebreaker`（`#L160-L216`）、`impasto-cape`（`#L218-L274`）、`tourbillon-horology`（`#L276-L332`）、`pujiang-dusk`（`#L334-L366`）、`brass-locomotive`（`#L368-L400`），并为 `pocket-planet` 补充第 3 个变体 `astra`（`#L478-L489`）。
     - 8 个新主题与后续变体**不再把 `demos/` 源码提交到 Git**，而是通过字段 `sourceArchive: "play/<slug>/source.zip"` 与 `videoUrl: "play/<slug>/showcase.mp4"`（配合 `#stage-video-link` 按钮，`live:index.html#L1821, #L2105`）将源码归档与演示视频托管在静态 CDN；`demoSourceUrl(d)` 与 `activeV.sourceArchive || srcUrlFor(...)`（`live:index.html#L2455-L2459, #L2853-L2858, #L2925-L2926`）按需路由至 ZIP 下载或 GitHub。
     - 为支持 `>=3` 个变体的任意两两 PK（例如 `pocket-planet` 的 Gemini / Codex / Astra），线上版在 `.pane-tag` 中引入了 `<select>` 下拉框与 `currentSplitPair` 状态（`live:index.html#L2418, #L2790-L2796, #L2868-L2906`），切换左右模型时直接原地改写对应 `frame.src` 而不重构另一侧 `<iframe>`，并写入 4 段式 URL Hash `#${d.id}:split:${leftKey}:${rightKey}`（`live:index.html#L2959-L2967`）。

4. **自动化收录、耗时计量与单文件交付验证**：
   - `scripts/register-demo.mjs#L1-L119`：读取各模型工作目录，按黑名单过滤 `node_modules` / `dist` / `dist-wall` / `.git` / 媒体文件 / `shot-*.png`（`#L38-L49`），拷贝 `dist-wall/index.html` 至 `play/<slug>/index.html`（`#L51-L65`），调用 `/opt/homebrew/bin/ffmpeg` 将截图缩放裁剪为 `960:540` `-q:v 4` 输出 `cover.jpg`（`#L67-L82`），并头插写入 `demos.json`（`#L84-L118`）。
   - 仓库样本（如 `demos/pocket-planet/gpt-6.1-sol/codex-timing.json` 记录 `elapsed_seconds: 2404.85`，配套 `scripts/verify-play.mjs` 与 `scripts/verify-delivery.mjs`）表明平台对“从 `PROMPT.md` 出发、带精确耗时、以 `play/<slug>/index.html` 通过 Playwright 验收交付”有一套标准评测闭环。

---

### 2. 零外链单文件构建体系：`vite-plugin-singlefile` vs IIFE + CSP 严格沙箱

评测铁律要求产出的 `dist-wall/index.html` 必须能在无网络、甚至 `file://` / 严格隔离 `<iframe>` 中运行，两版 Chongqing 8D 采用两种截然不同的 Vite 封装策略：

- **Astra (`chongqing-astra/source.zip`)**：极简声明式配置 `vite.config.ts#L1-L7`，直接启用 `vite-plugin-singlefile@^2.3.0`：设置 `base: './'`、`plugins: [viteSingleFile()]`、`build: { outDir: 'dist-wall', target: 'es2022', chunkSizeWarningLimit: 3000 }`，产出 `617 KB` 单文件。
- **Neon (`chongqing-neon/source.zip`)**：`vite.config.ts#L1-L8` 仅保留空壳默认配置，真正承担墙体单文件打包的是从平台前作复用的 `scripts/build-wall-bundle.mjs#L1-L85`（与 `demos/tp7-field-deck/scripts/build-wall-bundle.mjs#L1-L86` 同源）：
  1. 以 Node 编程方式调用 Vite `build()`，强制 Rollup 输出 `format: 'iife'` 与 `inlineDynamicImports: true`；
  2. 显式断言构建产物有且仅有 **1 个 JS chunk**；
  3. 从 `index.html` 剥离外部脚本标签，直接将 CSS 内联 `<style>`、将整份 IIFE JS 注入 `</body>` 之前，并在 `<head>` 注入严格安全策略 `<meta http-equiv="Content-Security-Policy" content="... connect-src 'none'">`（在浏览器层从机制上杜绝任何运行时外网请求），最终写入 `767 KB` 的 `dist-wall/index.html`。

---

### 3. 三维垂直空间（`+16m` / `0m` / `-10m`）程序化几何与 Draw Call 合批引擎

先对比两份重庆 8D 源码在关键工程维度的实现差异，再深入三层结构与批处理细节：

| 维度 | `chongqing-astra/source.zip` (GPT-6.2 Astra) | `chongqing-neon/source.zip` (Gemini 4 Neon) |
| --- | --- | --- |
| 产物规格 / 体量 | `617 KB` 单文件 · `4,028` 行 TS（1-Pass `33m 00s`） | `767 KB` 单文件 · `9,829` 行 TS + `1,212` 行脚本（V1–V3 `66m 42s`） |
| 单文件打包 | `vite-plugin-singlefile`（`vite.config.ts#L1-L7`） | 编程式 Rollup IIFE + `connect-src 'none'` CSP（`scripts/build-wall-bundle.mjs#L1-L85`） |
| 静态合批机制 | `bake(root)` 按 `(material, geometry)` 自动转 `InstancedMesh`（`>=5`）或顶点色 `mergeGeometries`（`src/craft.ts#L118-L183`） | `optimizeStaticGroup()` 按 PBR 属性桶合并无贴图几何（`src/scene/mergeStatic.ts#L4-L151`） |
| 汉字招牌系统 | 单张 `4096×4096` 共享 Canvas 图集 + UV 重映射（`src/craft.ts#L193-L277`） | 独立程序化 Canvas 纹理工厂按构件按需生成（`src/textures.ts#L1-L1130`） |
| 3 层尺度 & 爆炸偏移 | 1u = 2m，`top:+11.0 / street:+0.4 / under:-4.75`（`src/main.ts#L122-L134`） | 显式 `26.4×22.4` 底座，`sky:+3.85 / street:+0.3 / underground:-3.65`（`src/scene/diorama.ts#L650-L679`） |
| 后处理管线 | 94 行手写 `4×MSAA` + 12-tap Golden-Angle SSAO + Bloom（`src/optics.ts#L3-L94`） | Three `EffectComposer`（4x MSAA）+ `UnrealBloomPass` + `OutputPass`（`src/scene/diorama.ts#L287-L309`） |
| 湿路面镜像 | 真·`640×360` Lengyel 斜裁剪镜像 RT + 3 层波纹（`src/water.ts#L4-L66`, `src/ground.ts#L40-L69`） | 解析高斯霓虹光池 GLSL 近似（7 个光源高斯池，`src/shaders.ts#L12-L220`） |
| 地下剖面布局 | 同平面左右并行剖面（左地铁站 / 右防空洞，`src/ground.ts#L325-L509`） | 正交双剖面（前 `+Z` 地铁站 / 右 `+X=12.02` 防空洞，`src/scene/tierUnderground.ts#L899-L1566`） |
| 天气枚举契约 | `'rain' \| 'sun' \| 'snow'`（贴合题目契约，`src/ambience.ts#L4`） | `'rain' \| 'day' \| 'snow'`（存在字段名漂移，`src/types.ts#L3`） |
| 黄桷树叶量 | 3 棵 × `960` = `2,880` 簇 + `85` 落叶（`src/life.ts#L307-L398`, `src/ground.ts#L239-L254`） | `980 + 820 + 680` = `2,480` 交叉卡片 + `560` 落叶（`src/scene/tierStreet.ts#L2957-L3136`） |
| 音频工程 | 实时 WebAudio + `WaveShaper` 双曲正切限幅（`src/audio.ts#L1-L148`） | 实时 WebAudio + 64-bit `Float64Array` 离线渲染/RMS/Peak 校验（`src/audio.ts#L1-L359`, `scripts/render-audio.mjs#L1-L396`） |
| 自动化验片 | 仅暴露 4 个 `window.__*` Hook，无附带脚本（`src/main.ts#L491-L565`） | 附带 Metal ANGLE QA（`sanity-check.mjs` / `art-qa.mjs`）+ 60fps 锁帧录片（`record-cinema.mjs`） |

#### （a）Astra 的 `bake(root)` 自动化合批与 `4096²` 招牌图集
- `chongqing-astra/source.zip:src/craft.ts#L118-L183`：`bake(root)` 遍历整棵场景树，显式跳过带 `o.userData.rigid` 标记的刚体动态对象（如列车、缆车、人物）；随后按 `(material, geometry)` 分组统计——当同构实例数 `list.length >= 5` 时**自动升格为 `THREE.InstancedMesh` 并调用 `setColorAt` 写入每实例色差**；当 `< 5` 时则打平为非索引几何并烘焙 `color` 顶点属性，执行 `mergeGeometries` 的同时深拷贝材质上的 `onBeforeCompile` 与 `customProgramCacheKey`（`#L169-L171`），确保带自定义风吹/水波着色器的零散物件也能安全合批。
- `chongqing-astra/source.zip:src/craft.ts#L193-L277` 的 `sign()` 彻底避免几十张招牌产生几十个 WebGL 纹理绑定与 Draw Call：所有汉字店招、站牌、标语全部动态排版进**单张 `4096×4096` Canvas 图集**（`signM = MeshBasicMaterial({ map: atlasMap })`），每个招牌平面仅通过重映射 UV 子矩形读取各自文字区域。表面质感则由 `surface()`（`#L279-L391`）生成 `512×512` 的 `wood` / `stone` / `brick` / `rock` / `tile` / `plaster` Canvas2D 漫反射与 `bumpMap`。

#### （b）Neon 的 `optimizeStaticGroup()` PBR 分桶合批与载体局部裁剪面
- `chongqing-neon/source.zip:src/scene/mergeStatic.ts#L4-L151` 的 `optimizeStaticGroup()` 采用按属性指纹归类合并思路：跳过带贴图、`skipObjects`、`noMerge` 与 `InstancedMesh` 的节点，对纯色 PBR 静态网格按 `std|hex|rough|metal|...` 字符串键分桶后调用 `mergeGeometries` 合并（源码注释给出典型场景可从 ~5,000 Draw Calls 压降到 ~220）。
- 对于穿楼轻轨与穿梭出租车边界防止模型溢出沙盘底座的工程问题，Neon 在 `src/scene/diorama.ts#L198, #L250-L253` 开启 `renderer.localClippingEnabled = true`，为动态载具挂上 `vehicleClipPlanes`（`x = ±12.02` 对齐底座左右边界），车辆驶出亚克力切割盒边缘时会被 GPU 硬件无缝裁掉，不会像常规场景那样在沙盘外悬空露馅。

#### （c）三层（`+16m` 空中 / `0m` 街市 / `-10m` 地下）精细程序化建模细节
- **高空层（李子坝穿楼 + 长江索道）**：
  - Astra `src/architecture.ts#L220-L400` 的 `elevated()` 构建 7 层住民楼，`pass = j >= 2 && j <= 4` 镂空供单轨穿楼，内置 `14` 套室内 Canvas 房间切片、外挂防盗网笼、空调外机、晾晒衣物、盆栽与楼顶太阳能热水器及水箱；`src/transit.ts#L50-L276` 实现站台 `loft()` 与跨座单轨 `train()`；`#L425-L526` 实现长江索道 `cableway()`。
  - Neon `src/scene/tierSkyRail.ts#L25-L180, #L955-L1101, #L1200-L1225` 将李子坝大楼西移至 `x ∈ [-7.0, +1.6]` 以让出空中索道通廊，补全吸音隔声屏障、钢制龙门架、10 管太阳能集热器与防盗网/雨棚；`#L190-L514` 用 `ExtrudeGeometry` 挤出 4 节编组 CRT 2 号线列车；`#L524-L799, #L1456-L1495` 搭建 X 型交叉撑塔架与 4 轮滑车吊厢。
- **地面层（巴渝吊脚楼、小青瓦、黄桷树、重庆出租车）**：
  - **巴渝歇山顶与雪中瓦沟**：Astra `src/architecture.ts#L416-L546` 的 `chineseRoof()` 用 `Math.pow(Math.abs(xx / (w * 0.5)), 4)` 拟合四次方反翘飞檐，`oldStreet()`（`#L696-L769`）与 `shopRoom()`（`#L564-L680`）雕出吊脚楼木柱与“美人靠”；Neon `src/scene/tierStreet.ts#L60-L331, #L2824-L2852` 通过 `addBayuTiledRoof()` 配合实例化 `小青瓦` 真实铺排瓦垄。
  - **黄桷树 2,000+ 叶片与 85~560 片落叶**：Astra `src/life.ts#L307-L398` 用 3 棵黄桷树 × `960` = `2,880` 组 `InstancedMesh`（`128×128` 9 叶簇贴图，`alphaTest: 0.34`，顶点风摆 `breeze` `#L441-L449`）配合地面 `85` 片落叶（`src/ground.ts#L239-L254`）；Neon `src/scene/tierStreet.ts#L2957-L3136` 使用 `980 + 820 + 680` = `2,480` 交叉卡片叶簇（引用 `src/textures.ts#L457-L590` 的 `512×512` 28 叶高精度贴图）配合 `560` 片湿街落叶。
  - **动态人文与载具**：Astra `src/transit.ts#L278-L412` 出租车及锥形车灯 `beamMat`、`src/life.ts#L67-L280` 行人/灯笼/茶桌；Neon `src/scene/tierStreet.ts#L343-L1043` 倒角 `buildChongqingTaxi()`（含左舵司机细节，3 辆巡游）与 8 根伞骨的几何雨伞。
- **地下层（地铁站 + 1969 人防防空洞火锅）**：
  - Astra `src/ground.ts#L325-L509` 的 `subterranean()` 在 `34.64 × 15.48` 的单侧剖面同屏并置 `(渝) 洪崖雨巷站` 与 `★ 人防防空洞 · 1969 ★`（`caveX = 10.65, span = 5.59`），为防拱顶穿帮精确约束地铁顶部 `wire` 肋板止于 `z = 7.62`（`#L353-L369`），并以 `3 × 37 = 111` 块 8 顶点立体拱石砌筑防空洞券拱（`#L400-L428`）。
  - Neon `src/scene/tierUnderground.ts#L226-L1566` 在 `26.4 × 22.4` 基座上做**正交双面剖切**：正面 `+Z` 为 `洪崖雨巷站`（含背墙一体成型 `ribCurve` `#L899-L913`、`152` 个实例化黄色盲道凸点 `#L959-L970`、吸顶格栅灯带 `emissiveIntensity: 0.66` `#L990-L1024`、`38` 根轨枕 `#L1153-L1162` 与 3 节 `ExtrudeGeometry` 地铁列车 `#L226-L751`）；右切面 `+X = 12.02` 为人防洞火锅（`#L1180-L1566`），由 21 块外圈条石 + 19 块内圈红砖拱石沿切线法向 `Math.atan2(cos(a)/Rz, sin(a)/Ry)` 严格对齐砌筑（`#L1304-L1338`），洞内悬爱迪生串灯、摆 4 桌食客热锅，并外露砂岩基岩与黄铜法兰管线（`#L864-L884`）。

---

### 4. 自定义 GLSL、Chrome Metal ANGLE 安全规范与无白化光学调控

1. **Chrome macOS Metal ANGLE 零 NaN 与透明亚克力安全铁律**：
   - 在 macOS Chrome 默认的 Metal ANGLE 后端下，GLSL 中对零或微负底数执行 `pow(x, y)` 极易在边缘像素扩散整屏 NaN 黑块；两份源码不约而同执行全量防护：Neon `src/shaders.ts#L12-L450` 全文件 **12 处 `pow(...)` 全部写成 `pow(max(..., 1e-5), ...)`**；Astra 在车灯锥束 `beamMat` 写 `pow(max(vUv.y, 1e-5), 1.8)`（`src/transit.ts#L423`），在边缘光亚克力外框写 `pow(max(1. - abs(dot(normalize(nn), normalize(vv))), 1e-5), 3.)`（`src/ground.ts#L315-L324`）。
   - **彻底放弃 `MeshPhysicalMaterial({ transmission > 0 })`**：物理折射通道会导致全场景二次渲染离屏抓帧、吃光透明层后方霓虹并在部分 ANGLE 驱动下闪烁。两版沙盘底座亚克力剖切玻璃均用自定义 Fresnel Shader 替代：`transparent: true, depthWrite: false`——Astra（`src/ground.ts#L315-L324`）将 Alpha 控制在 `.008 + .095 * f`；Neon（`src/shaders.ts#L307-L345`）使用 `pow(..., 5.5)` + `border` 切边高光并限定 Alpha `<= 0.24`（`src/scene/tierUnderground.ts#L1570-L1580`），通透零遮挡且只耗单次前向绘制。

2. **湿润青石板街景：真实平面镜反射 vs 解析高斯霓虹光池**：
   - Astra `src/water.ts#L4-L66` 实现真正的 `640×360` `HalfFloatType` 平面镜反射通道，通过修改投影矩阵第 3 行 `pr[2], pr[6], pr[10], pr[14]` 完成 **Lengyel 斜截平面（Oblique Near-Plane Clipping）**（`#L44-L59`）以防止水面下方几何体穿帮倒影，并在相机静止时以 `0.115s` 节流刷新（`#L26`）；随后在 `src/ground.ts#L40-L69` 的 `wetMaterial` 中用 `reflected.xy / max(reflected.w, 1e-5)`（`#L59`）安全除透视，叠加 3 层同心雨滴涟漪 `rip()`、沥青颗粒与胎痕。
   - Neon `src/shaders.ts#L12-L220` 的 `createWetRoadMaterial()` 则走纯解析路线：在片元着色器中直接编码 7 个位置/颜色匹配的 2D 高斯霓虹倒影光池与动态水波纹，经过 Reinhard 式压缩 `reflRaw / (1.0 + reflRaw * 0.95)` 并 `clamp(..., 0.0, 0.88)` 防过曝，彻底省去第二遍镜面渲染开销。

3. **选择性辉光、手写 SSAO 与雪天“零过曝白墙（Zero-Whiteout）”策略**：
   - Astra 在 `src/optics.ts#L3-L94` 仅用 94 行代码手写整套后期管线：`4×MSAA` `HalfFloatType` `beauty` RT 伴随 `UnsignedIntType` `DepthTexture` → 1/4 分辨率提取高光 `smoothstep(.94, 1.48, l)` → 5-tap 横纵高斯模糊 → `final` 合并着色器内执行 **12-tap 黄金角（`2.39996` rad）斜率钳制屏幕空间环境光遮蔽（SSAO，`1. - oc * .069`）** + Bloom `gain` + `<tonemapping_fragment>` + `<colorspace_fragment>`。
   - Neon 在 `src/scene/diorama.ts#L287-L309` 装配 Three.js 官方 `EffectComposer`（`HalfFloatType, samples: 4` MSAA 靶）+ `RenderPass` + `UnrealBloomPass(threshold: 0.92, strength: 0.38, radius: 0.56)` + `OutputPass`，将 `threshold` 卡在 `0.92` 以上让普通漫反射砖墙绝不泛光，只点亮霓虹灯牌、车灯与火锅暖焰。
   - **雪天防白化**：当积雪面积增大时最易出现全屏雪白过曝；Astra 在 `applyWeather()`（`src/main.ts#L256-L282, #L450`）将雪天曝光微调压低至 `0.97`（对比晴天 `1.08`、雨夜 `1.02`）、把 Bloom 增益从 `0.185` 降到 `0.105`、隐藏地面落叶只显 `snowCaps`，并在瓦顶 `snowMat`（`src/architecture.ts#L402-L414`）用 `if (ridges + drift > .95) discard;` 刻意雕出凹槽露出深色小青瓦；Neon 在 `applyClimateVisuals()`（`src/scene/diorama.ts#L537-L648`）将雪天阈值抬升到 `0.98`、辉光压到 `0.30`、曝光压到 `0.96`，改用低饱和冷灰蓝哑光积雪 `0xc2d2e4`，并遍历全部 `emissiveMaterials` 与灯光按 `{ nightIntensity, dayIntensity, snowIntensity }` 三档精调对比度。

---

### 5. 3D→2D CAD 爆炸标注投影与双通道碰撞避让算法

在“剖面爆炸（Explode View）”模式下（Astra 层偏移 `top:+11.0 / street:+0.4 / under:-4.75`, `src/main.ts#L122-L132`；Neon 层偏移 `sky:+3.85 / street:+0.3 / underground:-3.65` + 3 个高程标尺框, `src/scene/diorama.ts#L317-L355, #L650-L679`），8 张固定在屏幕两侧的 CAD 标牌必须随镜头旋转实时更新 SVG 折线引线且互不重叠、不撞上下方 HUD 控件：

- **Astra `layout()`（`chongqing-astra/source.zip:src/main.ts#L336-L384`）**：动态读取 DOM 实际占位（`.intro`、`.climates`、`.dock` 的 `getBoundingClientRect()`）算出安全垂直区间 `[yMin, yMax]`，将 `annotations`（`#L136-L145`）按左右两列各 4 张分别沿锚点投影 Y 坐标排序，随后执行**正向单调下推 + 反向边界回顶压紧（Forward monotonic push + reverse clamp）**，并生成带水平引出段的 SVG 折线路径；在测试契约中甚至在 `__getDioramaMetrics()` 里实时拿着每张卡片和 5 个 HUD 节点做 `DOMRect` 碰撞检测，直接返回 `calloutOverlaps` 与 `calloutOutOfBounds` 计数（`#L491-L565`）。
- **Neon `updateCallouts()`（`chongqing-neon/source.zip:src/ui.ts#L187-L327`）**：对吊厢等动态目标每帧实时追踪投影锚点并对李子坝锚点限幅（`src/scene/diorama.ts#L686-L695`），随后对左右列各自施加专属顶栏避让下限（左侧躲开左上标题区 `leftMinY = 152`，右侧贴顶留白 `rightMinY = 92`，底部安全线 `maxY = vh - 96`，卡片最小间距 `minGap = 12`），同样经“下推 + 回压 + 顶部安全钳制”两遍扫描确定无交叠坐标。

---

### 6. `src/audio.ts` 零素材程序化 WebAudio 声景合成与响度边界控制

两份代码均遵循“零外链音频文件”，在浏览器里纯靠 WebAudio API 实时合成贴合山城雨夜的五声音阶音景与环境拟音：

- **Astra（`chongqing-astra/source.zip:src/audio.ts#L1-L148`）**：用确定性线性同余伪随机数 `LCG (seed = 173)` 生成 7 秒立体声粉红噪声，串接 `110Hz` 高通与 `1450Hz` 低通滤出细雨底噪；同时叠加 `[98, 146.83, 196]` Hz 低频环境嗡鸣、G 大调五声音阶 `196 * 2^(n/12)` 弹拨旋律与泛音比 `[1, 2.01, 2.98, 4.08]` 的铜铃/编钟共鸣；总线末尾通过 `DynamicsCompressor (-8 dB, 6:1)` → **4096 点 `WaveShaper` 软削波映射 `0.82 * tanh(((2*j/4096) - 1) / 0.82)`** → `output.gain = 0.762`，从算法上死锁输出峰值 `Peak <= 0.625`。
- **Neon（`chongqing-neon/source.zip:src/audio.ts#L1-L359` + `scripts/render-audio.mjs#L1-L396`）**：
  - 实时引擎使用 Paul Kellet 6 极点滤波法合成粉红雨噪，送入自算 2.4 秒指数衰减脉冲响应的 `ConvolverNode` 模拟山谷混响，叠加 `112/168Hz` 城市低频底噪、带滑音（Pitch Slide）的 D 大调/B 小调古琴与毡槌钢琴（Felt Piano）、`520Hz` 青铜风铃以及隐约电车鸣笛/`E5-C#5-A4` 三音报站和弦，末级过动态压缩器输出。
  - 更工程化的是配套的 **Node 离线 DSP 渲染器 `scripts/render-audio.mjs#L1-L396`**：用 `Float64Array` 重现 4 路阻尼梳状滤波器 + 2 路全通滤波器的混响网络直接导出 `.wav`，并内置严格响度归一化与防削波安全闸——目标均方根 `targetRms = 0.135`，经 `tanh(...) * 0.84` 软限制后强制 `clamp(-0.85, 0.85)`，确保后续合并视频流时绝不爆音破音。

---

### 7. 确定性评测 Hook 与无头 Chrome Metal ANGLE 全自动验片管线

Prompt 为自动化视觉审校定义了 4 个核心全局 Hook，两份代码分别展示了最小契约与工业级自动化脚本套件：

- **4 大核心 `window` 确定性 Hook（Astra `src/main.ts#L491-L565` vs Neon `src/main.ts#L78-L93`）**：
  - `window.__setDioramaState(opts)`：一键切换视角（`hero` / `top` / `street` / `underground`）、天气、爆炸展开与标注开关；
  - `window.__advanceSimulation(dt)`：传入步长手动推进轻轨、缆车、出租车、雨雪粒子、水面波纹与植物风摆，并在调用后将状态置为 `manual = true`（Astra `#L562`）主动冻结自由 `rAF` 时钟，实现毫秒级可复现帧截图；
  - `window.__setCameraPose(pos, target)`：直接瞬移并锁定轨道相机位姿；
  - `window.__getDioramaMetrics()`：吐出实时 `fps`、`triangles`、`drawCalls`、爆炸收敛度与标注包围盒统计。

- **Neon 附带的 3 套无头 Chrome Metal 自动化验片脚本（`chongqing-neon/source.zip:scripts/*.mjs`）**：
  - `scripts/sanity-check.mjs#L1-L151` 与 `scripts/art-qa.mjs#L1-L231`：通过 Playwright 启动带 `--use-gl=angle --use-angle=metal` 硬件参数的 Chrome 在 `1440×810` 分辨率加载 `dist-wall/index.html`，自动校验 **0 控制台报错、0 警告、0 外部网络请求**，抓取全景/昼雪/夜景/近景/爆炸等视口，并在 DOM 层面用 `__getDioramaMetrics()` 返回的 `calloutBounds` 几何比对 8 张 CAD 标牌是否越界或互撞。
  - `scripts/record-cinema.mjs#L1-L349`：高精度离线成片脚本——先通过 `page.addInitScript` 劫持覆盖页面 `requestAnimationFrame` 与时间函数使浏览器内部自由计时器完全静止，随后在 60fps 固定时间步长循环中驱动 **1,440 步** `window.__advanceSimulation(1/60)` + 运镜插值，逐帧截取无卡顿画面的 PNG 通过管道实时喂给 `ffmpeg -crf 17` 合成 24 秒电影级 Showcase MP4。

## 亮点设计 vs 局限/坑点

- **亮点设计**：
  1. **宿主与评测沙盒的 GPU 资源严格隔离**：`model-lab` 通过 `shaderState.pausedForStage` 与清空 `stage-frames.innerHTML` 确保宿主华丽动效绝不抢占重型 3D `<iframe>` 的显存与帧时间。
  2. **AI 单文件工程的三重护城河**：WebGL 上 `pow(max(..., 1e-5), ...)` + 假透视亚克力 + `UnrealBloomPass` 阈值/雪天降曝光彻底驯服 macOS Chrome Metal ANGLE；构建上 IIFE + `connect-src 'none'` CSP 验证真·零外链；评测上以 `window.__advanceSimulation` + `rAF` 劫持把极难测的实时 3D 交互变成了可回归的确定性截图与 60fps 影片流水线。
  3. **极致的单文件 Draw Call 压缩技巧**：无论是 Astra 的“全场景自动 `bake()` + 单张 `4096×4096` 招牌图集”，还是 Neon 的“按 PBR 指纹分桶合并 + 载具 `localClippingEnabled`”，都将数千个构件的复杂山城压进单个 `<800 KB` HTML。
- **局限 / 坑点**：
  1. **天气枚举字段契约漂移（真实 Bug）**：评测 Prompt 约定 `weather?: 'rain' | 'sun' | 'snow'`。Astra 按规范实现了 `'sun'`（`ambience.ts#L4`），而 **Neon 写成了 `WeatherMode = 'rain' | 'day' | 'snow'`（`types.ts#L3`）**；在 `applyClimateVisuals()`（`diorama.ts#L538-L595`）的 `if/else` 分支中，外部评测脚本传入 `{ weather: 'sun' }` 驱动 Neon 时会直接掉进最后的默认 `snow` 分支，导致“切晴天变下雪”。
  2. **`__getDioramaMetrics()` 返回 Schema 不一致**：Astra 直接在页面内计算并输出 `calloutOverlaps` 与 `calloutOutOfBounds` 整数计数（`src/main.ts#L491-L565`），而 Neon 仅输出原始 `calloutBounds` 坐标数组（`diorama.ts` / `art-qa.mjs`），要求外部评测脚本不能写死单一断言字段，必须做兼容适配。
  3. **双 `<iframe>` 竞技场的键盘焦点互斥与本地路径硬编码**：分屏模式下鼠标未点击聚焦的另一侧 `<iframe>` 无法同时响应方向键/WASD 漫游；Neon 源码中 `sanity-check.mjs#L4-L9` 与 `art-qa.mjs#L4-L10` 硬编码了作者本机路径 `/Users/fini/workspace/...` 与 `/Applications/Google Chrome.app/...`，直接复用前需改为环境变量或相对路径。
  4. **Git 仓库与线上资产同步存在代差**：GitHub `71e379c` 停留在 5 个早期主题且不含 `chongqing-8d` 与 3+ 变体选择器；重型视频（`showcase.mp4`）与 `source.zip` 通过 `lab.finiyang.com` CDN 旁路分发。

## 可复用的模块或设计模式

- **单文件离线强约束构建器（`build-wall-bundle.mjs` 模式）**：以 Rollup `IIFE + inlineDynamicImports` 验证单 chunk 并将 `connect-src 'none'` CSP 注入成品 HTML，可直接作为所有 AI 生成自包含互动 Demo 的交付门禁。
- **无痛 Chrome Metal ANGLE 3D 安全清单**：全着色器 `pow(max(x, 1e-5), y)` 防 NaN、`transmission: 0` + Fresnel 边缘轮廓替代物理折射玻璃、可控阈值 `UnrealBloomPass` + 雪天低曝光/哑光色阶，可直接沉淀为 Three.js 跨平台渲染规范。
- **`window.__*` 确定性仿真 + `rAF` 劫持验片管线**：任何复杂 WebGL/Canvas 交互页面都值得暴露 `__setDioramaState` / `__advanceSimulation(dt)` / `__setCameraPose` / `__getDioramaMetrics`，即可无缝对接 Playwright 无头 60fps 零掉帧录像与 DOM HUD 防遮挡 CI 检查。
- **动态 DOM 安全区两遍扫描 3D→2D 标牌排版算法**：通过读取四角浮动 UI 实际 `getBoundingClientRect()` 动态限幅，再做左右列单调下推 + 反向回顶，彻底消除窗口缩放或视角旋转时的标注打架。

---

- **关联 Pattern**：[cutaway-3d-diorama-metal-webgl-and-ab-harness](../patterns/cutaway-3d-diorama-metal-webgl-and-ab-harness.md)、[zero-asset-procedural-architecture-and-plan-walkthrough](../patterns/zero-asset-procedural-architecture-and-plan-walkthrough.md)、[deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md)、[anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md)
