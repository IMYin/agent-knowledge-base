---
title: "xikhar/papercraft"
date: 2026-11-28
repo: "xikhar/papercraft"
commit: "30e9aaf"
tags:
  - agent-skill
  - threejs
  - code-rendered-video
  - papercraft
  - deterministic-capture
summary: "一个 Agent Skill：用 three.js（r187）+ 自带 paperkit 把任意主题搭成「立体书纸艺」世界——哑光纸 BRDF 补丁、带厚度与印刷切边的卡片、FlapSpring 铰链翻起、PCSS 彩色软影、倾斜移轴后期链，再用 Playwright 无头 Chrome 固定时钟逐帧 + WebCodecs GPU 编码 + ffmpeg 出片，并附离线纸声/配乐混音与自检门。"
domain: "multimodal"
verdict: "立体书纸艺Three.js套件，固定时钟编码直出视频"
summary_en: "Agent skill building Three.js r187 pop-up papercraft worlds (matte BRDF, FlapSpring hinges, PCSS shadows) rendered via Playwright WebCodecs."
visibility: "public"
---

# xikhar/papercraft

> 仓库地址：https://github.com/xikhar/papercraft · 审计版本：`xikhar/papercraft@30e9aaf` · 审计日期：2026-11-28

## 定位与解决的真问题

- **核心定位**：不是一个渲染器，而是一份 Agent Skill（`npx skills add xikhar/papercraft`，`README.md#L1-L40`），教 Agent「如何让 three.js 画面读起来像一张被拍摄的纸模型」，并附可 import 的管线代码（paper / card / hinge / light / lens / walk / life / sound）与确定性截帧脚本。SKILL frontmatter 声明：three.js r187 via CDN，脚本需 Python3 + numpy/Pillow，`capture.py` 需 Playwright+Chrome 与 ffmpeg，**不需要图像生成**（`skills/papercraft/SKILL.md#L1-L16`）。
- **相比常规做法的痛点**：LLM 直接写 three.js「纸风格」通常得到塑料感 CG（高光、灰黑影、零厚度平面、缩放弹入）。本 Skill 把一款已上线纸艺游戏在多轮 critic/用户反馈中验证过的 12 条材质法则（`SKILL.md#L35-L121`）、起始数值表（`references/look.md` §11）、伪纸穿帮禁用清单（`look.md` §12）固化下来，并配 `measure.py` 指标门 + blind A/B（`references/process.md#L254`、`SKILL.md#L281-L286`）。
- **注意**：仓库中**没有**推文里 "paper rails" 那条片子的源码；它是用户按 Skill 现场让 Opus 写出的一个场景（画廊里只有方向帧 `assets/gallery/range/railway-rising.jpg`）。复现靠的是「Skill 方法 + harness + 你自己写的 scene.js」。

## 技术栈与核心目录结构

- **语言 / 运行时**：浏览器 ES Module + three.js r187（importmap 指向 jsDelivr，`tests/pages/film/index.html#L8`）；Python 3（Playwright、numpy、Pillow）；ffmpeg/ffprobe。
- **关键目录**（`skills/papercraft/`）：
  - `SKILL.md`（359 行）：材质模型 12 律、方向设定、paper spec 模板、构建路径路由表、工作流、渲染检查清单。
  - `references/*.md`：`look.md`（光/镜头/调色/数值表/禁用清单）、`motion.md`（翻页弹簧、相机语言、§11 影片接线）、`formats.md`（尺寸/安全区/视频导出）、`process.md`（确定性截帧、测量、critic 循环）、`structures.md`/`mechanisms.md`（结构类型）、`sound.md`、`three-js.md` 等。
  - `assets/lib/`：`paperkit-3d.js`（1343 行，材质/卡片/铰链/阴影/后期）、`paperkit-2d.js`（Canvas 纸张与分层印刷）、`paper-motion.js`（弹簧、相机路径、连续性校验、固定步长时钟）、`paper-sound.js`/`paper-music.js`（离线合成纸声与钢琴配乐）、`paper-life.js`（天气/飞鸟/生物）。
  - `assets/templates/popup-3d/`：`harness.js`（1008 行，原样使用）+ `scene.js`（示例乡村世界，**应替换**）。
  - `scripts/`：`capture.py`（确定性截图/视频）、`measure.py`（画面指标门）、`ab_sheet.py`（盲测对比图）、`paper_textures.py`（给 Godot/Unity/UE 的无缝纸纹理）、`extract_cutouts.py`。
  - `tests/`：`browser.py`、`unit.mjs`、`tests/pages/film/index.html`（无主角影片的接线测试页）。

## 核心实现源码级剖析（附文件路径与行号）

1. **纸张表面：程序化纤维纹理**（`assets/lib/paperkit-3d.js#L18-L35`，`assets/lib/paperkit-2d.js#L99`、`#L146`）：`paperSheet()` 在 Canvas 上生成 512px 可平铺纸（fibres/mottle/tooth/inclusions），`normalMap()` 由其灰度求法线；`paperTextures()` 包成 `CanvasTexture`，按 `unitsPerTile=6` 平铺，注释要求纤维在微距距离下仍保持几个屏幕像素宽。

2. **死哑光纸 BRDF（shader 补丁）**（`paperkit-3d.js#L37-L98`）：基于 `MeshLambertMaterial`，在 `onBeforeCompile` 里替换 `lights_lambert_pars_fragment`：
   - wrap 光照 `front = saturate((nl + wrap)/(1+wrap))`，软明暗交界（day 0.3 / night 0.42）（`#L50-L53`）；
   - **阴影不变黑**：`mix(uPaperLeak, 1, gPaperShadow)`，阴影里透出「世界色」（暖地面琥珀、雪地淡紫蓝、夜晚藏青）（`#L40`、`#L53`）；
   - 背光透射 `back * trans * transTint` 模拟薄卡透光（`#L54-L55`）；
   - `paperLightsChunk()` 用字符串定位改写 three 的 `lights_fragment_begin`，把 `getShadow()` 结果截流进 `gPaperShadow`，three 版本变动时降级告警（`#L66-L77`）。无 specular / 无 env 反射——掠射角任何光泽都会读成塑料。

3. **卡片 = 挤出轮廓 + 印刷切边**（`paperkit-3d.js#L128-L221`）：`makeCard(pts, {paint, thickness=0.08, edgeWidth, folds, back, contact})` 用 `ExtrudeGeometry` 按纸厚挤出（无倒角）（`#L148-L151`），拆三组材质：正面印刷 / 侧边（印刷色压暗，`edgeColorFor` `#L115-L119`）/ 背面（kraft 或镜像）（`#L152-L158`、`#L204-L214`）。印刷在 Canvas 上完成：接地处 contact 渐变暗化（`#L172-L177`），`P.rim()` 画「深色剪影线 + 仅受光侧的浅色高光」，折线（`folds`）不画边（`#L179`、`paperkit-2d.js#L701`）。每张纸 ±4% 色调抖动模拟不同纸张批次（`#L184-L185`）；发光窗格走 emissiveMap，HDR>1 在镜头模糊里变散景圆（`#L195-L199`）。分层拼贴印刷由 `paperkit-2d.js#L532 printCard` 与 `#L638 layer()`（每层投短暖影 + 受光唇边）实现。

4. **铰链 + 翻起弹簧（纸只绕折痕转）**（`paperkit-3d.js#L311-L337`，`assets/lib/paper-motion.js#L171-L216`）：`hinge()` 用 yaw Group + pivot Group 包住卡片，`pivot.rotation.x = flat + (rest-flat)*p - sway*p`（`#L328`）——**只有旋转，绝不缩放/淡入**。`FlapSpring` 是带「锁存」的分段弹簧：上升软弹簧（kUp, cUp）→ 越过直立即锁入 4.5Hz 硬颤（含空气阻尼 dragL 与折痕摩擦 fricL），8–15% 过冲、约 1s 静止；落下先有外翻 twitch（`antic`）再 0.5Hz 柔落，触地 1–2% 拍击（`paper-motion.js#L178-L215`）。所有弹簧 240Hz 子步积分，与帧率无关（`#L157-L163`、`#L197`）。`windSway(t,x,z)` 是纯函数（两道行进阵风前沿），加在**同一折线角**上，每次截帧完全一致（`#L218-L234`）。

5. **按 flat-stack 顺序整体翻起 / 单件 cue**（`assets/templates/popup-3d/harness.js#L575-L595`）：`fold(h, open, delay)` 在铰链开始时 `H.recordFlap()` 记录带空间 pan/distance 的纸声事件供离线混音；`setOpen()` 按 `h.order` 交错（升 0.09s/件、合 0.045s/件）+ 固定 per-piece 抖动 `h.jit`，保证重放一致。

6. **PCSS 接触硬化软影**（`paperkit-3d.js#L960-L1011`）：`enableSoftShadows()` 改写 `shadowmap_pars_fragment` 注入 `papercraftPCSS`（Vogel 盘 blocker search 16 次 + filter 24 次），半影随卡片与地面间隙变宽（≈0.2–0.3×gap），实现「贴地处锐、离地渐虚」。`paperLights()` 搭侧低主光 + 正面 1/4–1/3 补光（`#L1011`），`fitShadow()` 让阴影相机跟随目标（`#L1035-L1043`）。

7. **微距镜头后期链 `PaperPost`**（`paperkit-3d.js#L1045-L1240`）：顺序为 tilt-shift DOF → SSAO 接触遮蔽（世界影色着色）→ 画面光衰 → 剪影深度线 → ACES 调色 → 显示空间雾 → 暖暗角 → 颗粒（`#L1046`、默认值 `LENS_DEFAULTS #L1049-L1067`）。
   - **CoC 同时由屏幕高度与深度驱动**：`c = mix(uv.y - focusY, (z - focusZ)/focusZ * uKD, depthWeight)`，再按 `focusBand`/`ramp` 平滑，近景增益 1.6（`#L1081-L1087`）——这就是「上下都糊、中间一条清晰带」的移轴微缩感。
   - DOF gather：40 taps 黄金角螺旋、白噪声旋转避免对角网纹，亮部加权出散景（`#L1094-L1116`）；焦内加轻微 unsharp（`#L1171-L1176`）；
   - 绿色去饱和成「纸绿」（`#L1199-L1202`），暗部抬向 shadowTint 永不纯黑（`#L1203-L1204`），雾只按远离相机的地面距离加（`#L1205-L1210`）；颗粒按 `floor(uTime*60)` 逐帧确定、模糊区不加（`#L1214-L1217`）。

8. **影片接线：cue 时间线 + 相机控制器**（`harness.js#L61-L71`、`#L483-L489`、`#L801-L817`）：`H.cue(t, fn)` 在时钟到达 t 时触发一次，`restart()` 时全部重置（`#L816`、`#L889-L900`）；`H.setCameraController((time, dt, ctx)=>…)` 每步接管相机，`ctx` 含 `camera/target/post/lights/fitShadow/setFocus`（`#L801`）；`H.mixMood(a,b,k)` 在线性光中混合主光/补光/影色/灯/雾/调色，实现昼→夜（`#L503`）。用法示例见 `references/motion.md#L520-L541`。

9. **相机轨道工具（"rails" 的关键）**（`paper-motion.js#L15-L151`）：
   - `glideSchedule({duration,fps,holdStart,easeIn,easeOut,holdEnd,dips})` 先按帧计算速度权重（smootherstep 入/出 + 高斯 `dips` 在地标处减速），再**积分**成 0..1 进度表，返回 `t => progress`（`#L25-L71`）——驱动镜头沿任意路径匀滑推进；
   - `polarCameraPos()` 轨道位置 + 0.62/0.85Hz 的「三脚架呼吸」漂移（`#L78-L87`）；
   - `checkContinuity(evalFn,{cuts,loop})` 渲染前逐帧扫描位置瞬移、yaw/pitch/dist 跳变与 NaN，允许声明的剪辑点，`loop` 时比较首尾帧（`#L101-L151`）。

10. **确定性时钟与捕获钩子**（`harness.js#L888`、`#L961-L966`；`paper-motion.js#L236-L244`）：实时循环 dt 钳到 [0, 0.05]s（负 dt 会让弹簧倒跑）（`#L888`）；`window.__papercraft.step(sec,fps)` 先 `auto=false` 停掉实时循环，再以 `sec/n` 固定步推进并渲染一次（`#L963`）；`restart()` 让所有铰链平躺、cue 复位、mood 复位、paper-life 种子重放（`#L889-L900`）。审片规则：每张图都是 `restart(); step(T)`，禁止抓自由运行帧（`references/process.md#L213-L245`）。

11. **`capture.py`：无头 Chrome 逐帧 → MP4**（`scripts/capture.py`）：
    - 启动带 GPU 的 headless Chrome（`--enable-gpu --ignore-gpu-blocklist`）（`#L578-L580`），本地起 HTTP 服务并接收分块上传（`#L105-L141`）；尺寸预设 `reel`=1080×1920、`4k` 等（`#L59-L60`）。
    - **快路径 WebCodecs**（`#L311-L433`）：页面内检查无 HTML 覆盖 canvas（`#L318-L327`），`VideoEncoder` 优先固定量化器 QP16 + 硬件加速（`#L331-L343`）；第 0 帧编码一组色块做**颜色校准**（`#L389-L396`），随后 `P.restart()` → 每帧 `P.step(1/fps)` → `new VideoFrame(canvas)` → encode，GOP=fps/2，编码队列背压、512KB 分块 POST 回 Python（`#L397-L424`）。文档称 60–200fps 而 PNG 截图约 3fps（`references/formats.md#L150-L153`）。
    - `detect_colour()` 在 pc/tv × bt709/bt601 四种解读下解码校准帧，取误差最小者，解决「编码器写的 range/matrix 未标记导致黑位压缩、偏色」（`#L436-L455`）。
    - 慢路径/回退：`--png-frames` 或奇数尺寸、HTML 覆盖、无 WebCodecs 时，逐帧 `step(1/fps)` + `pg.screenshot`（`#L660-L674`、`#L634`）。
    - `encode_mp4()`：libx264 High / CRF18 / yuv420p / BT.709 limited / GOP 0.5s / `+faststart`，精确 `-frames:v n`（`#L458-L535`）；音频：纸声峰值压在音乐峰值下 18dB，整体一次增益到 −16 LUFS、不压缩，纸声 <1.5kHz 能量 <78% 时自动低通变暖（`#L485-L522`）。完成后 ffprobe 回读帧数不符即失败，`--verify-frames N` 抽帧供人眼检查（`references/formats.md#L164-L165`）。

12. **离线纸声**（`assets/lib/paper-sound.js#L144`、`#L403`）：`synthFlap()` 用噪声颗粒合成翻纸声，`renderOffline(events, duration)` 按 harness 记录的事件时间离线渲染（同一时间窗事件合并、≥0.55s 间隔），与画面帧完全对齐；配乐由 `paper-music.js` 的 `renderScoreOffline` 提供（`motion.md#L516-L518`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **"Skill = 方法 + 数值 + 管线代码 + 自检门"** 四件套：规则写在 SKILL.md，数值下沉 references，代码只做 plumbing，并明确禁止照抄示例世界的配色/部件（`SKILL.md#L254-L257`），对抗 LLM 复用示例的惰性。
  - **确定性优先**：种子 RNG、纯函数风、固定步长 `step()`、cue 随 `restart()` 重置——任何一帧都能 `restart(); step(T)` 精确复现，让「抽帧审片 → 修 → 再渲」可比较。
  - **WebCodecs 进浏览器内编码 + 颜色校准帧**：绕开逐帧截图的 IPC 瓶颈，且用一帧色块解决跨机器 YUV range/matrix 不确定问题——这是本仓最可迁移的工程细节。
  - 渲染前 `checkContinuity` 静态检出相机瞬移；ffprobe 帧数回读硬失败。
  - 风格靠**物理化约束**而非滤镜：只转不缩、阴影透世界色、切边仅受光侧高亮、CoC 双驱动。
- **局限、隐含假设与潜在坑点**：
  - shader 补丁依赖 three 内部 chunk 字符串（`paperLightsChunk` 定位失败会降级），锁定 r187（`paperkit-3d.js#L69-L72`）。
  - 快路径只录 canvas，任何叠在其上的 HTML 字幕/UI 都会触发回退慢路径（`capture.py#L318-L327`）。
  - 需要 GPU 的有头能力 Chrome；无 GPU 的云端容器可能 WebGL 走软件渲染，慢且 WebCodecs 硬编不可用。
  - 示例场景只有一个乡村世界；"rails" 这类片需要自己写轨道 leading line、桥/栈道等 built ground（`references/mechanisms.md` §14）。
  - `engines.md` 的非浏览器引擎移植注明"untested"（`SKILL.md#L235-L236`）。

## 如何复现 paper rails 这类视频

> 以下流程全部基于上方源码锚点；"rails" 指一条铁轨作为画面 leading line、镜头沿轨道推进的纸艺立体书短片。

1. **Prompt → paper spec**：先按 `SKILL.md#L182-L212` 填 BRIEF/PALETTE(8–12 hex，从主题推导)/LIGHT/LENS(fov 24–32、俯角 40–55)/FORMAT(如 1080×1920@30, 10s)/LAYOUT(轨道即唯一 leading line，弯两次以上，`SKILL.md#L319-L320`)/MOTION/LIFE/QA。可直接把这段 spec 交给 Opus 写 `scene.js`。
2. **Scene（世界搭建）**：复制 `assets/templates/popup-3d/`，`harness.js` 原样、重写 `scene.js`。`createHarness({ autoOpen:false, roam:true, crossTurn:40, view:{pitch:44,dist:40,target:[…]} })`（`motion.md#L523`）；地面印刷进页面，树用十字插卡（`crossCard`），车站/房子用 `boxFold`/`prismFold`，铁轨/桥/栈道作为 built ground（`structures.md`、`mechanisms.md` §14）；每件 `H.popup(pts, paint)` 返回 handle，印刷用 `P.layer` 分层拼贴 + `P.rim` 切边。
3. **Camera rail（相机轨道）**：写一个纯函数 evaluator `cam(t)`：`u = glideSchedule({duration:10,fps:60,holdStart:1.5,…})(t)` 作为沿轨进度，把 u 映射到样条/轨道曲线上的 target，再用 `polarCameraPos({target, azim, pitchDeg, dist, time:t})` 求机位（`paper-motion.js#L25-L87`）；在地标处用 `dips` 减速。渲染前 `checkContinuity(cam,{duration:10,fps:60,cuts:[…]})` 必须 `ok`（`#L101-L151`）。在 `H.setCameraController` 中设置机位、`ctx.setFocus` 到主体、`ctx.fitShadow(ctx.lights, ctx.target)`，并按镜头调 `ctx.post.o.focusBand/ramp/maxBlur`（`motion.md#L498-L506`、`#L555-L558`）。
4. **Choreography（翻起节奏）**：`H.cue(0.3, ()=>trees.forEach((h,i)=>H.fold(h,true,i*0.06)))`、`H.cue(1.4, ()=>H.fold(station))`（`motion.md#L537-L538`）；只在第一个镜头从全平展开，之后镜头已立起并有风摆/生命（`motion.md#L589`）；昼夜变化用 `H.mixMood` 在控制器里随 eased k 调（`#L562-L565`）。小火车可作为沿同一轨道曲线移动的纸偶（硬约束：只转不缩）。
5. **Paper look（材质与镜头）**：沿用 `paperMaterial`（wrap 0.3 + leak 世界影色）、`enableSoftShadows`、`PaperPost` 默认值（`paperkit-3d.js#L1049-L1067`）；先用 `?test` 单卡验证哑光、接触影色、切边、清晰带（`SKILL.md#L264-L267`）。
6. **Deterministic frame capture**：`python scripts/capture.py <project> shot1:time=2.5 shot2:time=6` 先出每个镜头的静帧审片（`motion.md#L566-L567`）；`python scripts/measure.py frame.png` 过指标门。
7. **→ MP4**：`python scripts/capture.py <project> rails:timeline=10,30 --size reel --audio --verify-frames 4`（`formats.md#L141`）：restart → 每帧 step(1/30) → WebCodecs H.264 → 颜色校准 → ffmpeg 封装 BT.709/yuv420p/faststart + 离线纸声与配乐混到 −16 LUFS；母版用 `--png-frames`。之后 `ffmpeg -vf "select='not(mod(n\,30))',tile=3x2"` 做 1fps 接触表检查（`process.md#L246-L247`）。

## 可复用的模块或设计模式

- **跨管线迁移参考**：
  - **vs `code-rendered-film`（numpy 逐像素 + PIL + ffmpeg）**：CPU 逐像素合成方案，papercraft 是 GPU 实时 3D + 后期 shader。可直接借鉴其「纯函数 evaluator + `checkContinuity` 预检 + 1fps 接触表」作为 code-rendered-film 的通用 QA 步骤；`windSway`/`FlapSpring` 是引擎无关的纯 JS，可移植到 Python。
  - **vs 多进程无头 Chrome PNG 逐帧渲染管线**：同属「页面暴露确定性 step 钩子 + 无头浏览器逐帧」范式。可移植三点：① 统一 `window.__hook = { restart, step(sec,fps), ready }` 约定；② 用 **WebCodecs 在页面内编码 + 分块 POST** 替代 `page.screenshot` PNG 往返（文档宣称 ~3fps → 60–200fps）；③ **首帧色块校准** + ffprobe 帧数回读，修复不同机器 YUV range/matrix 导致的偏色。多进程分片时每片 `restart(); step(start)` 定位起点即可（`capture_webcodecs` 已支持 `start`，`capture.py#L397-L398`）。
  - **Colab 卸载**：`capture.py` 依赖 headless Chrome + GPU；L4 上需确认 Chrome 可用 GPU（ANGLE/EGL）与 WebCodecs H.264 硬编，否则自动回退 PNG 慢路径。可在云端 GPU（如 L4）上按 `timeline=` 分片渲染并回传产物；本地 Mac（Metal/VideoToolbox）快路径可能已足够，短片不必卸载。
  - **纸艺材质可单独复用**：`paperMaterial` 的 wrap+leak+trans 补丁与 `PaperPost` 的「屏幕高度×深度」CoC 移轴，可用于任何 three.js 微缩场景（插画动效、产品 3D 展示）。
- **关联 Pattern**：[papercraft-threejs-diorama-film-and-webcodecs-capture](../patterns/papercraft-threejs-diorama-film-and-webcodecs-capture.md)、[deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md)、[cutaway-3d-diorama-metal-webgl-and-ab-harness](../patterns/cutaway-3d-diorama-metal-webgl-and-ab-harness.md)
