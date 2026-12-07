---
title: "纸艺立体书 three.js 微缩短片与页内 WebCodecs 确定性出片模式（Papercraft three.js Diorama Film & WebCodecs Capture）"
date: 2026-11-28
tags:
  - pattern
  - threejs
  - papercraft
  - code-rendered-video
  - deterministic-capture
  - webcodecs
  - agent-skill
sources:
  - "../repos/xikhar__papercraft.md"
summary: "用「领域 Skill 固化质感与出片 + Agent 现写场景与叙事」做纸艺/微缩立体书短片：哑光纸 BRDF（wrap + 阴影透世界色 + 背光透射）、带厚度与印刷切边的挤出卡片、PCSS 接触硬化软影、屏幕高度×深度双驱动移轴 CoC；铰链只转不缩 + FlapSpring 锁存弹簧揭示，glideSchedule 积分相机轨道 + checkContinuity 渲染前预检；固定时钟 step + 无头 GPU Chrome + 页内 WebCodecs H.264 + 色块校准帧 + ffmpeg BT.709 / −16 LUFS 混音，把 PNG 截帧 ~3fps 提到 60–200fps 且跨机器无偏色。"
domain: "multimodal"
verdict: "纸艺质感配页内 WebCodecs 出片，告别慢截帧偏色"
summary_en: "Pairs a papercraft BRDF/hinge-spring Skill with in-page WebCodecs H.264 capture and color calibration, boosting 3fps PNGs to 60-200fps."
visibility: "public"
---

# 纸艺立体书 three.js 微缩短片与页内 WebCodecs 确定性出片模式

> 基线：`xikhar/papercraft@30e9aaf`（three.js r187，审计 2026-11-28）+ X @xikhar「The paper rails. Opus 5.5 + three.js」39s 1080p30 一镜到底成片逐帧实测。

## 触发场景（When to Use）

- 什么时候应当采用本模式：
  - 要让 Agent（Opus / Gemini）用 three.js 产出**纸艺、立体书、微缩模型、桌面 diorama** 质感的短片/海报/循环动图，且要求画面不出现"塑料 CG"（高光、灰黑影、零厚度平面、缩放弹入）。
  - 叙事是**"揭示前沿"**：白纸/线稿随时间轴逐格立起、上色，一镜到底沿轨道推进（铁轨、河流、日历格、命盘格）。
  - 需要**逐帧可复现**的审片循环（`restart(); step(T)` 抽任意帧比较），以及比 `page.screenshot` PNG 往返快一个数量级的浏览器内编码出片。
- 什么时候不该用（过度设计信号）：
  - 2D 扁平动效、字幕卡、数据图表 —— 走 Remotion / HyperFrames / `code-rendered-film` 即可（见 [deterministic-code-film-contract](deterministic-code-film-contract.md)）。
  - 写实建筑/剖面沙盘（金属、玻璃、霓虹）—— 纸 BRDF 会把一切压成哑光，改走 [cutaway-3d-diorama-metal-webgl-and-ab-harness](cutaway-3d-diorama-metal-webgl-and-ab-harness.md)。
  - 无 GPU 的容器渲染：PCSS + 40-tap DOF 走软件 WebGL 会极慢且 WebCodecs 硬编不可用。

## 问题本质

- **质感漂移**：LLM 每次现写材质参数，风格不可复现；本模式把材质 12 律、起始数值表、伪纸禁用清单固化在 Skill（`SKILL.md#L35-L121`、`references/look.md` §11–§12），Agent 只写 `scene.js` 与叙事，一致性由 import 的代码保证。
- **动势穿帮**：缩放/淡入出场立刻读成 CG；纸只能绕折痕旋转，过冲与落地拍击由物理弹簧给出。
- **镜头事故整片重渲**：相机瞬移/NaN 只能在渲染后发现 → 改为纯函数相机 evaluator + 渲染前逐帧静态扫描。
- **出片 I/O 瓶颈与偏色**：逐帧 PNG 截图 ~3fps 且 ffmpeg 二次编码；不同机器编码器写入的 YUV range/matrix 未标记导致黑位压缩/偏色 → 页内 WebCodecs + 首帧色块校准自动判读。

## 标准解法与最小实现骨架

```mermaid
flowchart LR
  A["paper spec<br/>BRIEF/PALETTE/LIGHT/LENS/FORMAT/LAYOUT/MOTION"] --> B["scene.js（Agent 现写）<br/>makeCard / hinge / crossCard / boxFold"]
  B --> C["纸材质 + PCSS + PaperPost 移轴<br/>（Skill 原样 import）"]
  B --> D["H.cue 时间线 + FlapSpring 揭示<br/>H.mixMood 昼夜"]
  B --> E["cam(t) 纯函数<br/>glideSchedule + polarCameraPos"]
  E --> F{"checkContinuity ok?"}
  F -- no --> E
  F -- yes --> G["restart() → step(1/fps)×N<br/>无头 GPU Chrome"]
  C --> G
  D --> G
  G --> H["页内 VideoEncoder H.264 QP16<br/>帧0 色块校准 / 512KB 分块 POST"]
  H --> I["ffmpeg libx264 CRF18 BT.709 yuv420p faststart<br/>纸声+配乐 −16 LUFS / ffprobe 帧数回读"]
```

1. **核心步骤 / 接口契约**：
   1. **纸面与 BRDF**：`paperSheet()` 程序化 512px 纤维纹理 + 灰度求 `normalMap()`（`paperkit-3d.js#L18-L35`）；`MeshLambertMaterial.onBeforeCompile` 替换 `lights_lambert_pars_fragment`：wrap 光 `saturate((nl+wrap)/(1+wrap))`（day 0.3 / night 0.42）、**阴影 `mix(uPaperLeak,1,gPaperShadow)` 透世界色永不纯黑**、背光 `back*trans*transTint` 薄卡透射；零 specular / 零 env（`paperkit-3d.js#L37-L98`）。
   2. **卡片**：`makeCard(pts,{thickness=0.08,folds,back,contact})` 用 `ExtrudeGeometry` 按纸厚挤出、三组材质（正面印刷 / 压暗侧边 / kraft 背面），Canvas 印刷接地 contact 暗化 + `P.rim()` 仅受光侧浅色切边、折线不描边、±4% 纸批色调抖动（`paperkit-3d.js#L128-L221`）。
   3. **软影**：`enableSoftShadows()` 注入 PCSS（Vogel 盘 blocker 16 + filter 24），半影 ≈0.2–0.3×gap，贴地锐离地虚；`fitShadow()` 阴影相机跟随目标（`paperkit-3d.js#L960-L1043`）。
   4. **移轴后期 `PaperPost`**：tilt-shift DOF → 世界影色 SSAO → 光衰 → 剪影深度线 → ACES → 显示空间雾 → 暖暗角 → 确定性颗粒；CoC = `mix(uv.y-focusY, (z-focusZ)/focusZ*uKD, depthWeight)`，40-tap 黄金角螺旋（`paperkit-3d.js#L1045-L1240`，默认 `LENS_DEFAULTS #L1049-L1067`）。
   5. **揭示 cue**：`hinge()` 只写 `pivot.rotation.x`，绝不缩放/淡入（`paperkit-3d.js#L311-L337`）；`FlapSpring` 上升软弹簧 → 越过直立锁入 4.5Hz 硬颤（8–15% 过冲、~1s 静止），落下先外翻 twitch，240Hz 子步与帧率无关（`paper-motion.js#L157-L216`）；`H.cue(t,fn)` + `setOpen()` 按 flat-stack `order` 错峰 0.09s/件并 `recordFlap()` 记录空间化纸声事件（`harness.js#L575-L595`）；昼→夜 `H.mixMood(a,b,k)` 线性光混合（`harness.js#L503`）。
   6. **相机轨道**：`glideSchedule({duration,fps,holdStart,easeIn,easeOut,holdEnd,dips})` 先算逐帧速度权重（smootherstep + 高斯地标减速）再**积分**成进度表；`polarCameraPos()` 叠 0.62/0.85Hz 三脚架呼吸；`checkContinuity(cam,{cuts,loop})` 扫瞬移/角度跳变/NaN，必须 `ok` 才渲（`paper-motion.js#L25-L151`）；控制器 `H.setCameraController((t,dt,ctx)=>…)` 内 `ctx.setFocus` + `ctx.fitShadow`（`harness.js#L801-L817`）。
   7. **确定性出片**：实时 dt 钳 [0,0.05]（`harness.js#L888`）；`window.__papercraft.step(sec,fps)` 停实时循环、固定步推进后渲一次（`harness.js#L961-L966`）；`capture.py` 起 `--enable-gpu --ignore-gpu-blocklist` 无头 Chrome（`#L578-L580`），WebCodecs 快路径 QP16 硬编、GOP=fps/2、背压 + 512KB 分块 POST（`#L311-L433`），帧 0 色块由 `detect_colour()` 在 pc/tv×bt709/bt601 四解读中取最小误差（`#L389-L396`、`#L436-L455`）；HTML 覆盖/奇数尺寸/无 WebCodecs 回退 PNG（`#L660-L674`）；`encode_mp4()` libx264 High CRF18 BT.709 limited `+faststart` 精确 `-frames:v`，纸声峰值压音乐 −18dB、整体一次增益到 −16 LUFS 不压缩（`#L458-L535`）；ffprobe 帧数不符即失败。
2. **最小骨架示例**：

```js
// scene.js —— Agent 只写这一层；harness.js / paperkit 原样 import
const H = createHarness({ autoOpen:false, roam:true, view:{pitch:44, dist:40} });
const station = H.popup(stationPts, paint);            // makeCard + hinge
const trees = treePts.map(p => H.popup(p, treePaint));
H.cue(0.3, () => trees.forEach((h,i) => H.fold(h, true, i*0.06)));
H.cue(1.4, () => H.fold(station));
const glide = glideSchedule({ duration:39, fps:30, holdStart:1.5, dips:[{t:18,depth:.5}] });
const cam = t => polarCameraPos({ target: railSpline.getPointAt(glide(t)), azim:-30, pitchDeg:44, dist:18, time:t });
console.assert(checkContinuity(cam, { duration:39, fps:30, cuts:[] }).ok);   // 渲染前门禁
H.setCameraController((t, dt, ctx) => {
  ctx.camera.position.copy(cam(t)); ctx.setFocus(ctx.target); ctx.fitShadow(ctx.lights, ctx.target);
  H.mixMood('day', 'night', smoothstep(24, 34, t));
});
// 出片：python scripts/capture.py <proj> rails:timeline=39,30 --size reel --audio --verify-frames 4
```

### 通用管线迁移参考

| 常见传统管线 | 借鉴点 | 落地动作 |
|---|---|---|
| 多进程无头 Chrome `page.screenshot` PNG → ffmpeg | 页内 WebCodecs + 分块 POST（文档称 ~3fps → 60–200fps，`references/formats.md#L150-L153`） | 统一 `window.__hook = { restart, step(sec,fps), ready }`；分片时每片 `restart(); step(start)` 定起点（`capture.py#L397-L398`）；保留 PNG 母版路径 |
| 不同机器出片偏色/黑位压缩 | 帧 0 色块校准 + ffprobe 帧数回读 | 加进浏览器逐帧出片尾门 |
| `code-rendered-film` / 铜版凹印风格靠 Prompt 描述 | 质感写成可 import 模块 + 数值表 + 禁用清单 | 把纸纹/错版/切边/颗粒/移轴固化为模块，Agent 每期只写场景 |
| 代码渲染片镜头事故需整片重渲 | `checkContinuity` + 1fps 接触表（`process.md#L246-L247`） | 所有代码片渲染前强制预检 |
| 重批量渲染 | 依赖 GPU Chrome + WebCodecs 硬编 | 短片本地 Mac（Metal/VideoToolbox）快路径；批量可在云端 GPU（如 L4）上按 `timeline=` 分片渲染，先验证 L4 上 ANGLE/EGL GPU 与 H.264 硬编可用，否则会静默回退 PNG 慢路径并回传产物 |

## 反模式与常见踩坑

- **以为装上 Skill 就能一键出同款**：仓库不含 paper rails 场景源码，轨道样条与"白线稿→彩色"逐片翻转（前沿距离场换贴图）需自己写。
- **缩放/淡入出场、给纸加 specular/env**：立刻读成塑料 CG；只转不缩，阴影透世界色。
- **抓自由运行帧审片**：必须 `restart(); step(T)`（`references/process.md#L213-L245`）；负 dt 会让弹簧倒跑。
- **在 canvas 上叠 HTML 字幕**：触发 WebCodecs 快路径回退慢路径（`capture.py#L318-L327`）；字幕应画进 canvas 或后期 ffmpeg 叠加。
- **升级 three 版本**：`paperLightsChunk` 依赖内部 chunk 字符串定位，r187 以外可能静默降级（`paperkit-3d.js#L66-L77`）。
- **直接上 1080p 全质量迭代**：PCSS + 40-tap DOF 逐帧很重，先 720p / 低采样预览获批再渲终版。
- **照抄示例乡村世界配色/部件**：Skill 明令禁止（`SKILL.md#L254-L257`），PALETTE 8–12 hex 必须从主题推导。
- **无 GPU 云容器盲跑**：软件 WebGL + 无硬编，速度与画质都崩；先打印 `WEBGL_debug_renderer_info` 与 `VideoEncoder.isConfigSupported` 自检。

## 实战验证与高频踩坑补遗（2026-11-28 · Apple M4 38s 1080p30 实测）

> 已在 `/path/to/artifacts`（38s / 321 部件 / 892 次印刷）全链路跑通并固化为个人技能 `~/.agents/skills/<skill-name>`：无头 `Google Chrome Beta` 无头 `--use-angle=metal` 下 `1140` 帧 WebCodecs 硬编耗时 `25.11 s`（**`45 fps`**），首帧色块校准 `limited-range bt709` 误差仅 **`0.3`**；`ebur128` 复测 **`-16.0 LUFS` / `-3.1 dBFS`**。

1. **离线 vendoring 必须双文件齐全**：`three@0.187.0/build/three.module.js` 运行期会 `./three.core.js` 相对导入，本地离线封装必须同时拷入 `three.module.js` 与 `three.core.js` 并去掉 `<body>` 上任何 HTML 浮层（否则退回 PNG 慢路径）。
2. **`H.popup` 双重坐标偏移 & `boxFold` 缺底/背墙**：把 `node` 传给 `H.popup(null, null, { node, x, z, yaw })` 时 `node` 必须留在局部原点；且 `boxFold` 无背墙和底面，斜角观察的桥塔/吊篮/360° 建筑必须改用封闭四角 `prismFold`（配水平底板卡）。
3. **反斜视角纸片变"细杆"（Anti-Edge-On）**：在 `42°` 俯拍下，升起 `0.82 rad`（47°）的桥叶与视线近乎平行而变成一根细杆——桥叶仰角限至 **`0.56 rad`（32°）** 并加双侧直立红陶护栏；小船船舷外张 **`>= 0.52 rad`** 且必须加水平甲板卡；`P2.pathLine` 按**弧长**采样而非控制点序号；叠层悬崖/灯塔上层铰链须用 `lowerHinge.p > 0.45` 控制显隐，避免尚未翻起时平躺卡片悬空。
4. **草图显色边界与夜景门禁**：双画布 `onBeforeCompile` 显色着色器（`uTrail[32]` + 2-octave fbm 撕纸毛边 + 湿墨边）必须在入夜前将 `uGlobalReveal` 推至 `1.0`，否则远景未显色的米白草图会在月光与雾效下在画面顶部拉出亮白条带；灯塔探照光束需用 2D `destination-in` 纵向高斯遮罩羽化四边并从塔身半径外起算，消除硬边白多边形穿模；夜场配光实测安全基线为 `ki=0.84 / fi=0.48 / si=0.56 / leak=#20367c / exposure=0.82 / hazeEnd=135`（`measure.py --profile night` `lumaP50 ≈ 0.21–0.24` 且深蓝绿树冠不死黑）。
5. **720p 关键帧 + 盲审子代理门禁**：`fovY=26°` 下纵向半跨度仅 `0.231 * dist`，中景跟踪需 `dist=40..54`、终幕俯瞰 `dist=108`（同步扩 `shadow.camera` 至 `115`）；先出 8 张 720p 关键帧过 `measure.py` 与只读 `research` 子代理盲审无裁切，再烧 1080p30 成片并用 `1fps` 36 格接触表做终验。

## 源码锚点与参考

- 源码实例：[`xikhar/papercraft@30e9aaf`](../repos/xikhar__papercraft.md) —— `skills/papercraft/assets/lib/paperkit-3d.js#L18-L1240`（纸面/BRDF/卡片/铰链/PCSS/PaperPost）、`assets/lib/paper-motion.js#L15-L244`（glideSchedule/polarCameraPos/checkContinuity/FlapSpring/windSway/固定步时钟）、`assets/templates/popup-3d/harness.js#L61-L966`（cue/mood/相机控制器/`__papercraft.step`）、`scripts/capture.py#L59-L674`（GPU Chrome/WebCodecs/校准/encode_mp4/PNG 回退）
- 相关模式：[deterministic-code-film-contract](deterministic-code-film-contract.md) · [cutaway-3d-diorama-metal-webgl-and-ab-harness](cutaway-3d-diorama-metal-webgl-and-ab-harness.md) · procedural-world-and-camera-rig-pipeline · [agentic-video-and-3d-toolchain-matrix](agentic-video-and-3d-toolchain-matrix.md) · [colab-gpu-offload-and-headless-comfyui-video-pipeline](colab-gpu-offload-and-headless-comfyui-video-pipeline.md)
