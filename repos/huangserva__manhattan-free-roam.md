---
title: "huangserva/manhattan-free-roam"
date: 2026-11-26
repo: "huangserva/manhattan-free-roam"
commit: "bb92af6"
tags:
  - 3d-city
  - threejs
  - openstreetmap
  - procedural-generation
  - blender-cycles
  - headless-rendering
  - deterministic-film
summary: "基于 OpenStreetMap + Three.js 的曼哈顿中城浏览器实时漫游引擎与无头 Blender Cycles 2K 成片管线，通过单四边形 6 类程序化立面着色器、无万向节死锁弧长样条相机导播台、浏览器/Blender 共享纯数学灯光秀时间表（含 580 架无人机编队）与自动 VRAM 避让渲染队列，打通从 Web 3D 交互预演到离线光追成片的闭环。"
domain: "frontend"
verdict: "前端实时取景直出烘焙，零依赖共享数学模块对齐光追成片"
summary_en: "OSM + Three.js Manhattan explorer feeding spline shots and shared math light-shows into a VRAM-guarded headless Blender Cycles 2K pipeline."
visibility: "public"
---

# huangserva/manhattan-free-roam

> 仓库地址：https://github.com/huangserva/manhattan-free-roam · 审计版本：`huangserva/manhattan-free-roam@bb92af6` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：基于真实 OpenStreetMap 地理数据构建曼哈顿中城（约 23 街至 72 街，20,077 栋楼、14,730 段道路、32,407 棵树、45 座 AI 地标模型），兼具**浏览器 60fps 步行/驾驶/飞行交互漫游**与**无头 Blender 4.5 Cycles 2560×1440 光追短片渲染**的双模态三维城市与成片工程（`package.json#L1-L32`、`README.md#L12-L20`、`tools/area.mjs#L3-L10`）。
- **相比常规做法解决的关键痛点**：
  1. **OSM 裸轮廓“火柴盒化”与平面图层 Z-Fighting**：普通 OSM 仅含多边形轮廓与高度；项目按纽约建筑形制自动推导退台（Setback）、裙房（Podium）、设备百叶冠顶（Crown）与 6 类室内视差立面，并在浏览器用关闭深度测试的固定 `renderOrder`（`-50..-44`）、在光追端用 `1 cm` 物理抬升 + 边界垂裙（`addSkirts`）分别根治地面图层闪烁与缝隙（`tools/build-city.mjs#L426-L547`、`src/city.js#L3-L6`、`tools/export-blender.mjs#L55-L58`、`tools/export-blender.mjs#L207-L247`）。
  2. **AI 生成 3D 地标失真与浏览器内存爆炸**：AI 模型直接进网页过重，而帝国大厦顶部被按街区拉伸后桅杆变成 `16 m × 8 m` 扁椭圆软泥状；项目通过 `@gltf-transform` + `meshoptimizer` 双档减面（锁死包围盒极值点与 UV 接缝）控制全量模型在 ~110 MB，并在 Blender 端于 81 层退台（`299 m`）处截断，用 `bmesh` 按真实建筑测绘重建塔冠与天线（`tools/build-models.mjs#L80-L185`、`tools/blender_empire.py#L1-L50`、`tools/blender_empire.py#L368-L406`）。
  3. **浏览器取景易、DCC 调机位难**：直接在浏览器漫游中用 `B/K/P/Z` 摆机位、预演和直出样片，再把同一套无奇点样条相机轨迹、车流/行人与灯光秀状态逐帧烘焙为 JSON 喂给无头 Cycles，彻底省去在 Blender 重做动画与物理仿真（`src/director.js#L279-L485`、`src/director-ui.js#L436-L458`、`tools/bake-shots.mjs#L258-L299`）。
  4. **跨引擎特效漂移与云显卡无人值守崩溃**：将激光扇与无人机编队抽成零渲染依赖的纯数学模块 `src/showfx.js`，在 Three.js 与 Node 烘焙器间字节级复用；远端渲染队列自动轮询 `nvidia-smi` 显存余量并校验 PNG `IEND` 尾部块剔除残帧，支持 `PAUSE` 文件随时启停续跑（`src/showfx.js#L1-L184`、`tools/render/queue_cut.sh#L15-L83`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：运行时仅依赖 `three@^0.170.0`（纯 ES Modules，零前端 UI 框架）；构建与资产管线使用 Node.js 20.9+、Vite `^5.4.11`（含内置 `/__capture` FFmpeg 流式录屏中间件）、`@gltf-transform/*@^4.5.1`、`meshoptimizer@^1.3.0`、`draco3dgltf@^1.5.9`、`sharp@^0.35.5`；离线成片使用 Blender 4.5 Python（`bpy`、`bmesh`、`mathutils`、`numpy`）、Pillow（广告牌合成）与 FFmpeg / `ffprobe`（`package.json#L8-L32`、`vite.config.js#L13-L103`）。
- **关键目录树与职责划分**（基于 `huangserva/manhattan-free-roam@bb92af6` 源码盘点）：
  - `src/`：浏览器实时引擎——`main.js`（启动、自适应画质调节器与主循环）、`city.js`（分块建筑网格与道路丝带构建）、`shaders.js`（统一日夜光照、6 类程序化立面、室内射线盒、时代广场屏幕、VAT 骨骼纹理与烘焙街灯贴图）、`landmarks.js`（地标定向包围盒配准与屏幕像素高度 LOD）、`roofs.js`（屋顶机房与木质水塔实例化）、`trees.js`（近景树枝/远景视向树冠图集 LOD）、`people.js`（运行时蒙皮转 VAT 纹理动画）、`shadows.js`（动态跟随相机的 4096×4096 太阳阴影图）、`director.js` + `director-ui.js` + `recorder.js` + `post.js`（相机导播台、子帧快门运动模糊与多级 Bloom 调色）、`lightshow.js` + `showfx.js`（光球碰撞、冲击波、楼顶激光扇与无人机编队）。
  - `tools/`：数据与离线管线——`area.mjs` + `fetch-osm.mjs` + `build-city.mjs` + `plant-trees.mjs`（Overpass 拉取与 `public/city.json` 编译）、`build-models.mjs`（GLB 减面与近/远双模构建）、`record.mjs`（无头 Chrome CDP + Metal 命令行录屏）、`export-blender.mjs` + `bake-shots.mjs`（Node 端复用 `src/` 导出 `city.glb`/`scene.json` 与逐帧动态要素 JSON）、`blender_scene.py` + `blender_facade.py` + `blender_empire.py` + `blender_extras.py`（无头 Cycles 材质节点树重建、帝国大厦塔冠建模、积分图远景城市与预积分层云）、`make_ads.py`（虚构品牌巨幅海报图集生成）、`render/film.sh` + `render/queue_cut.sh`（GPU 显存门禁排队渲染）、`assemble.mjs` + `mix_soundtrack.py`（FFmpeg EDL 剪辑合成与 NumPy 旁白闪避/卷积尾音混音）。
  - `shots/`：成片实际使用的镜头关键帧、负时间轴事件表与剪辑表（`trailer3.json`、`lightshow3.json`、`film-cut.json`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **OSM 城市摄取、纽约退台/裙房/冠顶体块推导、6 类单四边形视差立面与帝国大厦测绘塔冠**
   - **Overpass 多镜像拉取与局部米制投影**（`tools/area.mjs#L3-L10`、`tools/fetch-osm.mjs#L8-L87`、`tools/build-city.mjs#L9-L177`、`tools/build-city.mjs#L238-L283`、`tools/build-city.mjs#L626-L632`）：
     - `fetch-osm.mjs` 轮询 3 个 Overpass 实例拉取 `buildings`/`roads`/`nature` 原始 JSON；`build-city.mjs` 以包围盒中心为原点按 `MX = 111320 * cos(lat0)`、`MZ = 110574` 投影为局部米制坐标（`+x` 东、`+z` 南），拼接 `multipolygon` 环（`assemble`）并用 Sutherland–Hodgman（`clipRing`）裁剪边界。
     - 通过 `120 m` 空间网格将 `building:part` 归属到最小包含外轮廓 `parent`；当 `partArea >= 0.3 * area` 时按 OSM Simple 3D Buildings 规范跳过父轮廓避免重影。
   - **道路丝带斜接、桥梁坡道图松弛与零 Z-Fighting 地面分层**（`tools/build-city.mjs#L656-L786`、`src/city.js#L215-L313`、`src/city.js#L327-L427`、`src/shaders.js#L655-L781`）：
     - 从地面机动车道路节点出发做标签修正最短路松弛（`SLOPE = 0.06`、每层 `LAYER_H = 9 m`），让高架桥从街面自然起坡；`city.js` 在度数 `>= 3` 的路口（`NODE_KEY`）切分路段，计算斜接角（限幅 `2.2 * hw`）并把横向偏移、里程、车道数与路口掩码写入顶点属性 `aMarkA`/`aMarkB`，由 `flatMaterial` 用 `fwidth` 抗锯齿实时绘制虚线、路侧停车线、双黄线与停止线，远景小于 1 像素时自动淡出防闪烁。所有 `y = 0` 平面层开启 `decal: true`（`depthTest: false, depthWrite: false`）按 `renderOrder -50..-44` 画家序叠画。
   - **6 类立面风格分类与程序化退台 / 裙房 / 设备冠顶生成**（`tools/build-city.mjs#L201-L232`、`tools/build-city.mjs#L426-L547`、`tools/build-city.mjs#L598-L654`、`src/roofs.js#L45-L108`）：
     - `tame(c)` 将过暗（亮度 `< 42`）或过曝（`> 236`）的 OSM 颜色拉回可读区间；`styleOf()` 按材质、色相、饱和度与高度将建筑归为 6 类：`0` 战前石材砌体、`1` 红砖多层公寓、`2` Art Deco 摩天楼、`3` 玻璃幕墙、`4` 战后带状窗、`5` 深色金属玻璃格栅。
     - 对无子部件的独立高楼（`h >= 45 m`、顶点数 `<= 12`、凸度 `area / hullArea >= 0.9`、短边 `W >= 14 m`），`massing()` 调用沿法向内缩边并求交的 `inset(ring, d)`（校验面积符号与最小边长防自交翻转）：风格 `0/2` 生成 `1–4` 级阶梯退台（标记 `nr: 1` 禁止 `src/roofs.js` 在露台上乱放木质水塔，Art Deco 顶层 `45%` 概率追加铜绿金字塔尖顶 `last.r`）；现代塔楼（`h >= 70 m`）生成 `16–30 m` 街廓裙房、`150 m` 以上中段退台，以及内缩 `1.2–2.7 m`、高 `6–12 m` 的顶层百叶设备层（`cr: 1`）。百老汇与第七大道交汇 `78 m` 走廊内的建筑额外打标 `ts: 1`（时代广场巨幕）。
   - **单四边形立面着色器：凹陷窗框视差、解析室内射线盒与顶视烘焙街灯贴图**（`src/city.js#L39-L161`、`src/city.js#L437-L459`、`src/shaders.js#L197-L247`、`src/shaders.js#L277-L650`）：
     - 全城按 `500 m × 500 m` 分块合并网格，每面外墙仅用 **1 个四顶点平面（2 个三角形）**，在顶点属性紧凑编码开间数、层高区间、`seed`、`style + 8*cr + 16*ts` 与开间米宽。
     - `buildingMaterial` 在片元内完成：① **近景砖缝/石缝与雨痕**（`70 m` 内启用错缝网格）；② **凹陷窗洞视差**（按切空间视线偏移 `slide = vt.xy / vt.z * recess / vec2(bayM, fh) * near` 分离外墙开口 `opening` 与退后玻璃 `pane`，露出受法向光照的窗侧壁 `reveal`，`src/shaders.js#L442-L450`、`src/shaders.js#L488-L490`）；③ **解析射线-包围盒室内空间 `room()`**（`src/shaders.js#L335-L374`，无需贴图求交 `2.4 m` 进深房间后墙家具剪影、办公室吸顶灯带与随机高度百叶窗 `blind`）；④ **微倾玻璃反射**（每块玻璃叠加随机法向扰动 `gn`，反射由 `bakeClouds` 预烘焙的平铺云层与 `mirrored()` 程序化天际线）；⑤ **首层商铺/雨棚/大堂与时代广场 4 类动态 LED 广告**（`src/shaders.js#L541-L626`）；⑥ **夜间街灯与大屏漫反射贴图 `bakeStreetLight`**（启动时一次性用实例化衰减四边形将全城路灯与时代广场彩光渲染进 `2048×2048` `HalfFloatType` 俯视贴图 `uStreet`，片元按高度指数衰减采样，`src/shaders.js#L162-L167`、`src/shaders.js#L197-L247`）。
   - **45 座地标配准、双模像素高度 LOD 与帝国大厦 81 层以上测绘重建**（`tools/build-city.mjs#L289-L424`、`src/landmarks.js#L90-L215`、`tools/build-models.mjs#L80-L185`、`tools/blender_empire.py#L25-L406`）：
     - `tightBox()` 遍历轮廓每条边求最小外接有向矩形，`fitMatrix()` 结合 `FACING` 真实朝向方位角、`SUNK` 入地比例与 `TURNS` 四分之一圈修正生成 4×4 矩阵，保证浏览器与 Blender 落位完全一致；`switchLandmarksBeforeRender` 投影包围盒 8 角点至裁剪空间，在屏幕高度 `<= 240 px`（含 `10%` 迟滞带防抖）或太阳正交阴影 Pass 时自动切换至锁死包围盒极值与 UV 接缝的 `.far.glb` 低模。
     - 在 Cycles 端，`blender_empire.py` 用 `cut_above(objs, CUT=299.0)` 删除 AI 模型 `299 m` 以上失真顶点，铺设石灰岩底座遮盖切口，再用 `Shape`（`bmesh`）按 `FLOOR = 3.72 m` 逐层构建 81–85 层竖向石柱与钢窗棂、`320 m` 处 86 层观景台与钢栏杆、86–87 层亭楼、八角形铝板飞艇系留塔（`337–370 m`，含四角七级阶梯翼片与内透光玻璃条）、102 层圆形观景层与阶梯穹顶、三段式广播天线阵与红色航标灯（直达 `443 m`），赋予 8 种独立风化 PBR 材质。

2. **浏览器内 `B/K/P/Z` 镜头关键帧导播台、无奇点姿态样条与子帧快门录屏**
   - **交互工作流与面板持久化**（`src/director-ui.js#L107-L554`、`src/main.js#L538-L556`）：
     - 按 `B` 呼出镜头面板（实时同步 `localStorage` `manhattan.director.v1`，支持拖拽导入 `shots.json`，按 `J` 同时导出原始关键帧 `shots.json` 与 60fps 烘焙帧表 `shots-baked.json`）；飞至目标视角按 `K` 打关键帧、`U/I` 跳转、`R` 原地覆写、`,/.` 调 FOV、`-/=` 增减 `0.5 s`、`L` 切换缓动（`linear`/`in`/`out`/`inout`）、`P/O` 隐藏 HUD 试播单镜或全片、按 `Z`（由 `main.js#L555` 通过 `extras` 注入）启动帧精确录制。
   - **无万向节死锁姿态分解与保单调弧长样条编译**（`src/director.js#L49-L382`）：
     - **四元数半角对直接反解 YXZ**（`addKey`，`src/director.js#L308-L322`）：不调用易在俯仰 `±90°` 锁死的 `Euler.setFromQuaternion`，而是由 `a = hypot(w+x, y-z)`、`b = hypot(w-x, y+z)` 直接求 `pitch = 2*atan2(a-b, a+b)` 与 `sum/difference`，垂直俯冲入城镜头亦能精确保留航向角与横滚角。
     - **向心三次 Hermite 位置曲线 + 5 点 Gauss-Legendre 弧长二分反求**（`positionSegments` / `positionAt`，`src/director.js#L66-L144`）：以弦长平方根 `knots = lengths.map(Math.sqrt)` 加权切线消除尖点与过冲；每段预积分为 `32` 格弧长表后，采样时在格内对 5 点高斯积分做最多 `32` 次二分搜索（容差 `1e-11`），彻底消除常规线性查表在分格边界的速度折角。
     - **保单调 Hermite 速度与 FOV 插值**（`monotoneRates`，`src/director.js#L49-L64`、`src/director.js#L249-L254`、`src/director.js#L364`、`src/director.js#L379-L380`）：相邻斜率反向或为零时强制导数归零，同向时取加权调和平均，确保运镜速度与推拉变焦绝不过冲回弹。
     - **$S^3$ 大圆切平面四元数三次 Bézier 旋转样条**（`rotationTangent` / `rotationControls`，`src/director.js#L180-L213`、`src/director.js#L227`、`src/director.js#L367-L377`）：先翻转点积为负的相邻四元数保证最短路径；在切空间取前后转角平分线并以 `1.5 * min(leftSpeed, rightSpeed)` 限速构造控制点，避免急转弯前后反向回摆。
     - **Kahan 补偿时钟与切点去重烘焙**（`src/director.js#L423-L451`、`src/director.js#L469-L484`）：实时播放维护 `#elapsedError` 消除浮点累加漂移；`bake(fps)` 严格采样 `0 .. round(duration * fps) - 1` 帧，避免硬切镜头首尾重帧。
   - **子帧快门曝光运动模糊 + HTTP 背压无损管道录屏**（`src/recorder.js#L133-L218`、`src/post.js#L210-L282`、`vite.config.js#L13-L101`、`tools/record.mjs#L48-L149`）：
     - `recorder.record()` 先跑 `lead = 6 s` 预热让街道填满车流，随后将每帧拆为 `sub = round(samples / shutter)` 个固定微步（默认 `16 / 0.5 = 32` 步/帧）：前 `16` 步闭快门仅推进物理，后 `16` 步开快门调用 `post.renderExposure()`，每次按 `Halton(2, 3)` 序列微移相机 `setViewOffset` 并在叠加均值前单独提取高光送入 8 级 Bloom 金字塔，一次完成空间抗锯齿、180° 快门运动模糊与拖影高光保留。
     - `gl.readPixels` 读回的裸 RGBA 字节经 `POST /__capture/frame` 直写 Vite 开发服子进程 `ffmpeg` `stdin`（管道满时 `req.pause()` 等待 `'drain'` 实现端到端背压，经 `vflip` + `lanczos` 缩放到目标分辨率并以 BT.709 `+faststart` 编码）；CLI 端 `tools/record.mjs` 启动独立无头 Chrome（`--use-angle=metal --js-flags=--expose-gc`），每 6 帧主动触发 `globalThis.gc()` 释放巨型帧缓冲防 OOM。

3. **Three.js 与 Blender 共享的灯光秀时间表（统一色板、避让式楼顶激光扇、580 架 `MANHATTAN` 无人机编队）**
   - **支持负时间戳的事件时间表契约**（`shots/lightshow3.json#L31-L184`、`src/recorder.js#L148-L181`、`tools/bake-shots.mjs#L111-L157`）：
     - 镜头 JSON 内嵌 `events: [{ t, fire, from, burst, drones }]`，允许 `t < 0`（如终章 `t: -12` 提前引爆冲击波、`t: -1.5` 提前放飞无人机），`recorder.js` 与 `bake-shots.mjs` 用完全一致的 `3 m` 步进碰撞检测与负帧预演循环保证第 `0` 帧起画面状态严丝合缝。
   - **全城冲击波场与统一色板双端同构实现**（`src/shaders.js#L149-L159`、`src/shaders.js#L634-L645`、`tools/blender_facade.py#L25-L147`）：
     - 冲击波以 `WAVE_SPEED = 230 m/s` 扩散（波前宽 `34 m`、按 `exp(-0.1 * age)` 衰减、持续 `42 s`）；`blender_facade.py` 用运算符重载类 `class E`（内置常量折叠与 `*1`/`+0` 死节点消除）将 GLSL 逻辑 1:1 编译为 Cycles 材质节点树。
     - 当开启统一色板（`uShowPalette = 1` / `SHOW_PALETTE = 1`）时，按建筑种子锁定 `12%` 塔楼为暖金色（`hue = 0.11`），其余 `88%` 在青—蓝—紫—粉（`0.53..0.93`）区间缓慢往复漂移，并按种子三等分驱动整栋呼吸脉冲、爬升光带与分列频谱柱三种律动。
   - **纯数学 `src/showfx.js`：会自动给文字“让路”的激光扇与 `145 × 4 = 580` 架无人机**（`src/showfx.js#L21-L184`、`src/lightshow.js#L15-L171`、`tools/blender_scene.py#L1024-L1127`）：
     - **楼顶激光扇（`beamsAt`）**：在帝国大厦、中央公园塔（各双交叉扇）及范德比尔特一号、克莱斯勒等 8 座摩天楼顶布置最多 `10 × 9 = 90` 道光束（每束 `BEAM_STRIDE = 11` 个浮点数）。当无人机文字即将成形（`gather = smooth(3.3, 5.8, tau)`）时，所有激光扇自动转向垂直于观众视线（`formation.plan.right`），熄灭中央光束与副扇，射程从 `1500 m` 收短至 `300 m`，并向两侧压低折叠至 `72°–86°` 低空喷射角，主动把夜空中央留给文字。
     - **580 架无人机编队（`planDrones` / `dronesAt`）**：内置 `5×7` 点阵字库 `FONT`——字符串 `"MANHATTAN"` 9 个字母共含 `18+18+17+17+18+11+11+18+17 = 145` 个亮格，每格展开为 `2×2` 子阵（`du, dv ∈ {-0.25, +0.25}`），精确生成 **`145 × 4 = 580` 架无人机**。无人机从中央公园草坪（`from: [350, -1450]`）`25×25` 地面方阵（间距 `3 m`）按 `1.6 s` 随机错峰起飞，经向外甩开 `60–220 m` 的二次 Bézier 弧线与五次多项式缓动在 `5.8 s`（`DRONES_READY`）拼出 `1800 m` 宽巨字，到位后叠加 `0.5 m` 三轴正弦悬停微晃，并在两端统一按 `clamp(dist / 1000, 0.22, 3.0)` 随视距补偿半径保持远景光点可读。

4. **Three.js -> 无头 Blender Cycles 导出与远端渲染、虚构品牌广告图集及 FFmpeg EDL 混音组装**
   - **Node 无 GPU 几何直出与防穿帮仿真烘焙**（`tools/export-blender.mjs#L48-L310`、`tools/bake-shots.mjs#L42-L299`）：
     - `export-blender.mjs` 在 Node 中直接运行 `src/city.js`、`roofs.js`、`bridges.js` 与 `surroundings.js`，将浏览器端同高图层按 `1 cm` 阶梯抬升（`0.00..0.06 m`），调用 `addSkirts()` 找出只出现一次的外边界边向下拉出接地侧裙消除街景黑缝，做 `c^2.2` 线性化后将多组着色器参数塞入 `COLOR_0` 与 `TEXCOORD_0..4`，手写二进制 GLB（`writeGlb`）输出 `export/city.glb` 与 `scene.json`。
     - `bake-shots.mjs` 临时接管 `Math.random` 为确定性 Mulberry32 种子，预热 `24 s` 后逐帧推进车流与行人；子类 `ShotTraffic` 根据相机视线落地投影圈（`planViews`）**禁止视野内死胡同车辆凭空消失或新刷车辆突然闪现**，并对急弯换道单帧位移做 `MAX_CAR_SPEED * dt` 限幅，最后用生成器流式写入临时文件再原子 `rename`。
   - **无头 Cycles 场景重建、光追降噪技术与远端显存守护队列**（`tools/blender_scene.py#L82-L1484`、`tools/blender_facade.py#L439-L619`、`tools/blender_extras.py#L107-L642`、`tools/render/film.sh#L10-L24`、`tools/render/queue_cut.sh#L16-L83`）：
     - 统一用 `GAME_TO_BLENDER` 完成坐标系转换并在 `uv_pair` 还原 glTF 翻转的 `1 - v`；`blender_facade.apply()` 将合并建筑网格按 `(roof, style, plant, screens)` 拆分为独立材质槽避免巨型分支节点树拖慢光追，且时代广场巨幕改按**世界空间墙面平面哈希**（`plane`，`blender_facade.py#L449-L455`）排布节目，防止共面建筑块互相穿插闪屏。
     - 树木、停放/行驶车辆、光球、激光束、无人机及预先烘焙为 `64 静 + 48 走 = 112` 帧静态网格库的 6 类行人，全部采用 **Geometry Nodes `Instance on Points` + 每帧 `refill()` 替换顶点属性点云**驱动，配合 `use_persistent_data = True` 常驻静态城市 BVH。
     - **光追抑噪与曝光锁定**：`seen_only()`（`ShaderNodeLightPath.Is Camera Ray`）让 580 架无人机、90 道激光管与太阳炫光“仅相机可见而不照亮街道”，车头大灯则相机直视 `700`、照路 `4000`，彻底根除海量细小发光体造成的满街噪点萤火虫；首/中/尾三帧先渲 `384×216` 16 采样 `OPEN_EXR` 探针求几何平均亮度锁定全镜曝光（防画面呼吸闪烁）。`blender_extras.py` 用二维积分图 `_LandMask` $O(1)$ 判空铺设 `50 万` 面远景城区，并将 `24` 层体积积云沿阳光方向预积分为 `Non-Color` 透射贴图在单平面内光线步进。
     - `film.sh` + `queue_cut.sh` **只渲染剪辑实际用到的帧区间**（全片 11 镜共约 3,450 帧，日景 128 采样、夜景 96 采样），开跑前连续检测 `nvidia-smi` 剩余显存 `>= 16000 MiB`，运行中低于 `300 MiB` 主动退让杀进程，重启前调用 `drop_broken` 检查近 15 分钟内 PNG 末尾 12 字节是否含 `IEND` 块以清掉半截残帧，支持 `touch PAUSE` 无损暂停续跑。
   - **零侵权程序化广告海报图集**（`tools/make_ads.py#L12-L177`、`tools/blender_facade.py#L473-L490`）：
     - 用固定种子 `random.Random(11)` 为 `NOVELLE`、`LUMARA` 等 32 个虚构品牌生成 `8×4` 共 32 张海报（先按 `2×` 超采样 `1024×1024` 绘制 `wordmark`、`split`、`sale` 32 角爆炸贴、`show` 百老汇衬线光晕、`product` 手机/易拉罐卡片、`bars` 撞色字条 6 种版式，再 Lanczos 缩至 `512×512` 拼成 `4096×2048` `ads.png`）；着色器端按屏幕宽高比四舍五入整数倍重复（`ROUND(shape)`），保证横屏/竖屏巨幕上的文字永不拉伸变形。
   - **FFmpeg 分段硬切+叠化 EDL 组装与 NumPy 卷积尾音混音**（`tools/assemble.mjs#L34-L115`、`shots/film-cut.json#L1-L24`、`tools/mix_soundtrack.py#L26-L94`）：
     - `assemble.mjs` 用 `ffprobe` 校验时长并统一 `AVTB` 时基，**先将连续硬切镜头合并为 `concat` 段（`runs`），再仅在带 `dissolve` 的段落间串联 `xfade`**（避免全片逐镜 `xfade` 导致滤镜图内存暴涨），末尾通过 `tpad` 补黑场与 `drawtext` 动态 alpha 表达式叠印中文字幕卡，输出 BT.709 `+faststart` MP4。
     - `mix_soundtrack.py` 在 `48 kHz` 下自动裁掉音频尾部 `-50 dB` 静音，对中途切断的配乐用末 `1.5 s` 片段与指数衰减双声道高斯噪声做 **FFT 快速卷积合成自然余响（`ring`）**，支持折线音量包络 `ride`、旁白前后 `0.3 s` 斜坡 `-7 dB` 自动闪避、有效语音 `-20 dB` RMS 归一以及 `tanh(1.25x)/1.25` 软限幅防削波。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **浏览器与离线光追“同源几何 + 双后端材质编译”**：Node 导出脚本直接调用浏览器 `src/` 建城函数，而材质端在浏览器用单 Shader、在 Cycles 用带常量折叠的 Python 算子图按风格拆槽生成节点树，兼顾实时 60fps 与电影级光追反射。
  - **`Is Camera Ray` 视觉发光与照明解耦 + 3 点 EXR 探针锁曝光**：用极低采样成本驯服夜景上千光源噪点与镜头曝光呼吸。
  - **视锥落点保护区（`ShotTraffic`）与 PNG `IEND` 残帧自愈**：专门针对离线动画烘焙消除“镜头里车突然消失/刷出”和“抢占式云 GPU 中途被杀留下损坏 PNG”两大工程顽疾。
- **局限、隐含假设与潜在坑点**：
  - **色彩空间双轨制易踩坑**：浏览器端全链路直接在显示空间（sRGB）手写光照且关闭 Three.js 色彩管理（`src/shaders.js#L3`），导出到 Blender 时必须对顶点色与车漆显式做 `c ** 2.2` 伽马转换并翻转 glTF `1 - v` UV（`tools/export-blender.mjs#L59`、`tools/blender_facade.py#L15`、`tools/blender_facade.py#L225`），漏转任一处都会导致严重发白或上下颠倒。
  - **特定城市与 macOS 字体硬编码**：地标白名单、时代广场斜向走廊坐标、城外河岸延伸与 `make_ads.py` 的 `/System/Library/Fonts/` 字体路径针对曼哈顿和 macOS 定制，迁移新城市或 Linux 生成海报需替换配置与字体回退链（`README.md#L79`、`tools/make_ads.py#L14-L34`）。
  - **远端排队脚本与软限幅细节**：`README.md#L142` 坦承 `tools/render/` 通用化改写版仅做过语法检查未在新机重跑全流程；`mix_soundtrack.py#L30-L31` 对非 `48 kHz` 素材采用线性插值重采样（大倍率变采样率会产生混叠），且未做最终 AAC 编码后的 `-14 LUFS / -2 dBTP` 真峰值复测。

## 可复用的模块或设计模式

- **如何迁移到未来项目（重点面向 `OumuaTown` 等 2.5D 等轴测 Web 街景与通用 3D/视频管线）**：
  1. **中位数帧耗时自适应画质调节器 + 指数退避（迁移至 `OumuaTown` 性能降级前哨）**：`OumuaTown` 现有 `< 30 fps` 持续 3 秒切回纯列表的兜底机制，可前置引入 `src/main.js#L295-L339` + `src/post.js#L94-L99` 的 `quality` 状态机——每 30 帧取中位数耗时动态微调 PixiJS `resolution`（DPR 缩放）与近景气泡/粒子开关，升档失败后将等待耐心期从 `4 s` 指数翻倍至 `60 s` 防反复横跳，辅以轻量锐化补偿低分辨率模糊。
  2. **俯视烘焙单张夜景漫反射贴图（`bakeStreetLight`）+ 单参数日夜过渡（`uNight`）**：为 `OumuaTown` 街道增加昼夜/节庆氛围时，无需给每家 Skill 店铺挂实时动态光源，可在店铺审批上街或视口初始化时将路灯、霓虹店招一次性渲染进单张低分辨率加法混合离屏纹理（复刻 `src/shaders.js#L197-L247`），地面与立面按 `uNight` 采样即可零额外 Draw Call 点亮整条街。
  3. **基于店铺种子的 `2×` 超采样程序化店招与海报图集（`make_ads.py`）**：`OumuaTown` 新审核通过的 Skill 店铺若无定制美术图，可在 `art:gen` / 后台 Worker 中直接移植 `tools/make_ads.py#L12-L175` 的多版式合成器——用店铺 `slug` 哈希固定种子，从 `wordmark`/`split`/`sale`/`bars` 等版式中选定构图、用 `fitted()` 自动收敛字号绘制 `short_name` 与标签，`2×` 超采样绘制后 Lanczos 缩入 WebP 图集，兼顾清晰度与零版权风险。
  4. **纯数学共享编排层 + 浏览器确定性宣发录屏管线（`showfx.js` + `director.js` + `recorder.js`）**：正如 `OumuaTown` 在 SSR SVG 与 PixiJS 间共享同一套几何模块，可将街道漫游运镜（`Director` 保单调样条）与开业庆典/集章动效抽成无 DOM 纯函数，再接入 `recorder.js` + `vite.config.js` 的固定 `1/fps` 步进 + HTTP 背压 `ffmpeg` 裸帧流，使后台或 CLI 能一键把新开业的 Skill 店铺自动录成 60fps 2K 宣传短片。
  5. **二维积分图占地判空（`_LandMask`）与锁极值包围盒配准（`fitMatrix` + `extrema`）**：当 `OumuaTown` 从单条街道扩展为多街区小镇、自动摆放新店铺/树木/装饰物时，复用 `tools/blender_extras.py#L107-L186` 的前缀和积分图可在 $O(1)$ 时间内完成任意矩形地块冲突检测；引入外部生成美术资产时锁死包围盒极值（`tools/build-models.mjs#L80-L90`），确保远/中/近三档 LOD 切换绝不漂移错位。
  6. **通用 Web 3D 与云 GPU 批渲染复用**：`src/director.js` 可零修改抽作独立 Three.js 相机轨迹库；`tools/assemble.mjs` 的“硬切归并 `concat` + 跨段 `xfade`”与 `tools/render/queue_cut.sh` 的“`nvidia-smi` 显存门禁 + PNG `IEND` 完整性自检”可直接复用于 Colab L4 / 云显卡批渲染管线。
- **关联 Pattern**：[procedural-world-and-camera-rig-pipeline](../patterns/procedural-world-and-camera-rig-pipeline.md) · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · automated-motion-and-loudness-qa
