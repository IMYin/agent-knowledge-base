---
title: "程序化三维世界构建、浏览器导播台与光追热插拔成片管线（Procedural World, Camera Rig & Cycles Hot-Swap Pipeline）"
date: 2026-11-26
tags:
  - pattern
  - procedural-generation
  - threejs
  - blender-cycles
  - camera-rig
  - glb-lod
  - cosyvoice
  - comfyui
  - ffmpeg
summary: "打通浏览器 60fps 程序化世界漫游与云端无头 Blender Cycles 2K 光追成片的双轨架构：涵盖程序化体块/内凹视差立面与 AI 地标减面/代码重建混合法则、无万向节死锁弧长样条 B/K/P/Z 导播台、纯函数共享演出时间表、Is Camera Ray/EXR/IEND 守护队列及 EDL 热插拔合成。"
sources:
  - "../repos/huangserva__manhattan-free-roam.md"
  - "../repos/mrdoob__three.js.md"
  - "../repos/EL4CTEO__blender-skills.md"
  - "../repos/FFmpeg__FFmpeg.md"
domain: "frontend"
verdict: "纯函数共享演出表与无锁弧长导播台贯通 Web 与光追双轨"
summary_en: "Bridges 60fps procedural Three.js and headless Cycles 2K film via shared pure timelines, gimbal-free splines, and EXR/EDL hot-swapping."
visibility: "public"
---

# 程序化三维世界构建、浏览器导播台与光追热插拔成片管线（Procedural World, Camera Rig & Cycles Hot-Swap Pipeline）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 构建大规模程序化三维城市/街区沙盒（数千至数万栋建筑与动态交通），或演进 `OumuaTown` 等 2.5D/3D Web 街景，需要同时兼顾浏览器 60fps 实时漫游与电影级光追宣发短片交付。
  - 将“浏览器毫秒级取景与节奏锁定”拆离于“云端 RTX 4090 / Colab L4 无头 Blender Cycles 重渲染”，并在同一管线内混用 OSM 地理几何、Tripo/TripoSG AI 3D 地标、ComfyUI 图像、CosyVoice 旁白与 FFmpeg 总装。
- **什么时候不该用（过度设计信号）**：
  - 仅用于单一物体的多视角展示或简单 360° 转台录屏（优先使用 `3DCellForge` 类别感知舞台或 `EL4CTEO/blender-skills` `turntable.py`），或纯 2D 科普/SVG 动画（走 [deterministic-code-film-contract](deterministic-code-film-contract.md) 即可）。

## 问题本质

- **双轨割裂、AI 资产失控与离线渲染脆性**：直接在 Blender/DCC 中为两万栋建筑摆机位试错极其缓慢，而浏览器 WebGL 又无法支撑多弹射玻璃折射与柔和全局光；同时，裸 OSM 多边形拉伸会沦为均质“塑料火柴盒”，`octree_depth=9` 隐式场 AI 模型未经减面与近景兜底会在浏览器爆出百万微三角面并在特写穿帮，常规相机欧拉插值会在俯冲时万向节锁死或在样条格边界产生速度折角；进入无人值守光追后，数百个微发光体会制造满屏萤火虫噪点与帧间曝光呼吸闪烁，抢占式云 GPU 则会留下损坏 PNG 残帧或迫使全片推倒重渲。
- 本模式将工程链路解耦为四道确定性契约：**程序化几何 + AI 资产预算边界**、**无奇点 `B/K/P/Z` 浏览器导播台**、**零 DOM 共享演出 JSON + Cycles 抑噪守护队列**、以及**自适应前端画质与 EDL 十分钟热插拔总装**。

## 标准解法与最小实现骨架

### 1. 程序化城市体块、切空间室内视差 + 顶视夜景贴图与 AI 地标混合兜底

1. **程序化体块分级与地面零 Z-Fighting 策略**（[`huangserva/manhattan-free-roam@bb92af6`](../repos/huangserva__manhattan-free-roam.md)）：
   - **体块造型规则**：按材质/高度/色相归类 6 大立面家族（`styleOf`，`tools/build-city.mjs#L201-L232`）；对独立高楼（`h >= 45 m`、凸度 `>= 0.9`、`W >= 14 m`）执行法向内缩 `inset(ring, d)` 与 `massing()`（`tools/build-city.mjs#L426-L547`），为战前/Art Deco 生成 `1–4` 级退台（设 `nr: 1` 禁放屋顶水塔，顶层 `45%` 概率追加尖顶 `last.r`），为 `h >= 70 m` 现代塔楼生成 `16–30 m` 裙房、中段退台与顶层百叶设备冠顶（`cr: 1`）。
   - **地面分层双解与占地判空**：全城按 `500 m × 500 m` 合并为**单四边形外墙（每面仅 4 顶点 / 2 三角形）**；浏览器端地面贴花关闭深度测试按 `renderOrder -50..-44` 画家序叠画（`src/city.js#L3-L6, #L39-L161`），导出 Blender 时改用 `1 cm` 物理阶梯抬升（`0.00..0.06 m`）+ `addSkirts()` 沿外边界下拉接地裙边消除黑缝（`tools/export-blender.mjs#L55-L58, #L207-L247`）；远景或新增地块摆件使用二维前缀和积分图 `_LandMask` 做 $O(1)$ 矩形判空（`tools/blender_extras.py#L107-L186`）。
2. **切空间室内视差 + 去塑料感法线扰动 + 单张顶视夜景贴图**（`src/shaders.js#L197-L247, #L335-L374, #L442-L490`）：
   - 片元内通过切空间视线偏移 `slide = vt.xy / vt.z * recess / vec2(bayM, fh) * near` 实现物理凹窗与窗侧壁（`reveal`），配合解析射线-包围盒函数 `room()` 渲染 `2.4 m` 进深室内剪影、吸顶灯带与随机百叶。
   - 为每片窗玻璃注入随机法向微倾角 `gn` 打破整块墙面的镜像塑料感；夜景点亮无需为每盏路灯/店招挂动态光源，而是在初始化时用实例化衰减四边形将全城路灯与霓虹一次性渲染进单张 `2048×2048` `HalfFloatType` 俯视贴图 `uStreet`，所有地表与立面随单一 `uNight` 标量指数采样。
3. **AI 3D 地标面数封顶、包围盒锁死 LOD 与近景代码重建**（`VAST-AI-Research/TripoSG@fc5c409` · `huangserva/3DCellForge@df56957` · [`huangserva/manhattan-free-roam@bb92af6`](../repos/huangserva__manhattan-free-roam.md)）：
   - **百万面爆炸根因与减面红线**：`TripoSG` 默认锁定 `octree_depth=9`（`504³`/`512³` 体素步长 `~0.004`）且 `scripts/inference_triposg.py#L30` 默认 `--faces -1` 不减面，对大表面积或平直建筑立面会机械切出 `0.8M–2.1M` 个微三角面（如 `1.94M` 面帝国大厦）。生成后必须按镜头景别设 QEM 预算（配景 `3000–10000` 面、中近景 `15000–40000` 面），调用 PyMeshLab `meshing_decimation_quadric_edge_collapse` 时务必补齐 `planarquadric=True, preservenormal=True, preserveboundary=True` 防平直立面退化成狭长碎面（`triposg/inference_utils.py#L319-L479`、`scripts/inference_triposg.py#L43-L66`）。
   - **入城质检与双精度 LOD**：上游多厂商接口经 Node 代理收敛并用 `.tmp` 流式写盘 + `'glTF'` 魔数校验原子落盘，前端经 `inspectModelUrl` + `calculateScore`（0–98 分）过滤无贴图或残缺网格（`server/model-store.mjs#L72-L138`、`src/lib/modelQuality.js#L5-L134`）。入城配准先求轮廓最小有向包围盒（`tightBox` + `fitMatrix`），再用 `@gltf-transform` + `meshoptimizer` 生成**锁死包围盒极值点与 UV 接缝**的 `.far.glb`（全套压缩至 ~110 MB），在裁剪空间屏幕高度 `<= 240 px`（加 `10%` 迟滞防抖）或阴影 Pass 自动降级（`tools/build-models.mjs#L80-L185`、`src/landmarks.js#L90-L215`）。
   - **近景特写程序化兜底**：AI 生成纯白模在贴脸环绕特写下极易在细长尖顶坍塌。一旦近景穿帮，立即在建筑退台接缝处截断 AI 网格（如 `tools/blender_empire.py#L25-L406` 在 81 层 `cut_above(objs, CUT=299.0)` 切除塔顶），改用 `bmesh` 按真实测绘尺寸重建上层退台、栏杆、桅杆与航标灯。

### 2. 浏览器内 `B/K/P/Z` 关键帧摄影机导播台与 Halton 子帧快门背压录屏

1. **零外部软件导播流与“留手柄切中间稳态”原则**（`src/director-ui.js#L107-L554`、`src/main.js#L538-L556`）：
   - 在实时漫游器内按 `B` 展开面板、`K` 打关键帧、`U/I` 跳转、`R` 覆写、`,/.` 调 FOV、`-/=` 增减 `0.5 s`、`L` 切缓动、`P/O` 隐藏 HUD 试播单镜或全片、`Z` 直接录屏，并实时持久化至 `localStorage` 与 `shots/*.json` / `shots-baked.json`。
   - 飞行轨道前后故意拉长手柄（Overshooting Handles），先录浏览器全片样片锁定情绪与音画节奏，剪辑时只截取速度最匀称的中间 `4–10 s`。
2. **无万向节死锁弧长样条编译**（`src/director.js#L49-L382, #L423-L484`）：
   - **四元数半角对反解 YXZ**：俯冲入城经过 `-90°` 俯仰角时，不用易死锁的 `Euler.setFromQuaternion`，而是直接由四元数分量求半角对得出 `pitch = 2*atan2(a-b, a+b)`。
   - **向心 Hermite + 5 点 Gauss-Legendre 弧长二分**：位置轨以弦长平方根 `Math.sqrt(len)` 为节点计算向心切线，每段预建 `32` 格弧长表后，采样时在格内对 5 点高斯积分做最多 `32` 次二分反求（容差 `1e-11`），彻底消除线性查表的速度折角；速度时间重映射与 FOV 经 `monotoneRates`（同向取加权调和平均、异向归零）严格抑制过冲；旋转轨翻转点积为负的相邻四元数后，在 $S^3$ 切空间以 `1.5 * min(leftSpeed, rightSpeed)` 限幅构造三次 Bézier 控制点。
   - **时钟与帧域**：实时播放用 Kahan 补偿器（`#elapsedError`）消浮点漂移；离线 `bake(fps)` 严格遍历 `0 .. round(duration * fps) - 1` 半开区间（对齐 [deterministic-code-film-contract](deterministic-code-film-contract.md)）。

```javascript
// 无万向节死锁 YXZ 提取 + 保单调斜率 + Gauss-Legendre 弧长二分核心骨架（摘编自 director.js）
export function quatToYxzSafe(q) {
  const a = Math.hypot(q.w + q.x, q.y - q.z);
  const b = Math.hypot(q.w - q.x, q.y + q.z);
  const sum = 2 * Math.atan2(q.y + q.z, q.w - q.x);
  const diff = 2 * Math.atan2(q.y - q.z, q.w + q.x);
  return { pitch: 2 * Math.atan2(a - b, a + b), yaw: 0.5 * (sum + diff), roll: 0.5 * (sum - diff) };
}

export function monotoneRates(t, v) {
  const d = new Array(v.length).fill(0), h = [], s = [];
  for (let i = 0; i < v.length - 1; i++) {
    h[i] = t[i + 1] - t[i];
    s[i] = (v[i + 1] - v[i]) / h[i];
  }
  for (let i = 1; i < v.length - 1; i++) {
    if (s[i - 1] * s[i] > 0) {
      const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1];
      d[i] = (w1 + w2) / (w1 / s[i - 1] + w2 / s[i]);
    }
  }
  d[0] = s[0] ?? 0; d[v.length - 1] = s[s.length - 1] ?? 0;
  return d;
}

export function invertArcLengthGL5(targetLen, u0, u1, speedAtU, gl5Nodes, gl5Weights) {
  let lo = u0, hi = u1;
  for (let iter = 0; iter < 32 && hi - lo > 1e-11; iter++) {
    const mid = 0.5 * (lo + hi), half = 0.5 * (mid - u0), center = 0.5 * (u0 + mid);
    let arc = 0;
    for (let k = 0; k < 5; k++) arc += gl5Weights[k] * speedAtU(center + half * gl5Nodes[k]);
    if (half * arc < targetLen) lo = mid; else hi = mid;
  }
  return 0.5 * (lo + hi);
}
```

3. **Halton 子帧快门曝光 + HTTP 背压 FFmpeg 直写**（`src/recorder.js#L133-L218`、`src/post.js#L210-L282`、`vite.config.js#L13-L101`、`tools/record.mjs#L48-L149`）：
   - 录屏前预跑 `lead = 6 s` 填满街区车流；每帧拆为 `sub = round(samples / shutter)` 微步（默认 `16 / 0.5 = 32` 步）：前 `16` 步闭快门推进物理，后 `16` 步开快门叠加 `Halton(2, 3)` 亚像素 `setViewOffset` 采样并逐子帧单独提取高光送入 8 级 Bloom 金字塔。
   - `gl.readPixels` 裸 RGBA 经 `POST /__capture/frame` 直写 FFmpeg `stdin`，当内核缓冲区满时由 `req.pause()` 等待 `'drain'` 形成真背压；命令行端 `record.mjs` 以 `--use-angle=metal --js-flags=--expose-gc` 启动无头 Chrome，每 6 帧手动 `globalThis.gc()` 防巨型帧缓冲 OOM。

### 3. 跨引擎纯函数演出控台（JSON）与无头 Blender Cycles 抑噪/锁曝/防残帧管线

1. **零 DOM 纯函数演出编排与视锥防闪现烘焙**（`src/showfx.js#L1-L184`、`shots/lightshow3.json#L31-L184`、`tools/bake-shots.mjs#L42-L299`）：
   - 将冲击波（`WAVE_SPEED = 230 m/s`）、楼顶激光扇与 `580` 架（`5×7` 字库 `145` 格 × `2×2` 子阵）`MANHATTAN` 无人机群抽为零渲染依赖纯函数 `showfx.js`，在浏览器与 Node 烘焙器间字节级复用；时间表支持 `t < 0` 预热事件（如 `t: -12` 爆波、`t: -1.5` 无人机从中央公园草坪起飞）。
   - **空间避让与统一色板**：放弃逐楼随机变色引发的“廉价彩虹”，锁定 `12%` 塔楼暖金 + `88%` 青—蓝—紫—粉循环；当无人机于 `3.3–5.8 s` 聚集拼字时，`beamsAt` 自动将 8 座楼顶激光扇转向垂直于视线、射程由 `1500 m` 收至 `300 m` 并压低至 `72°–86°` 净空；无人机半径两端统一按 `clamp(dist / 1000, 0.22, 3.0)` 补偿，保证远景光点可读。
   - **视锥落点保护区（`ShotTraffic`）**：烘焙端临时将 `Math.random` 替换为 Mulberry32、预热 `24 s`，依据相机落地投影圈（`planViews`）禁止视野内死胡同车辆凭空消失或新刷车辆闪现，限幅单帧急弯位移并原子 `rename` 写盘。
2. **双后端同构材质编译与 Cycles 三大生产门禁**（`tools/blender_facade.py#L25-L147, #L439-L619`、`tools/blender_scene.py#L82-L1127`、`tools/render/queue_cut.sh#L15-L83`）：
   - **材质编译与实例化**：`blender_facade.py` 用带常量折叠与死节点裁剪的运算符重载类 `class E` 将 GLSL 1:1 编译为 Cycles 节点树，按 `(roof, style, plant, screens)` 拆槽防巨型分支，时代广场巨幕按世界墙面哈希 `plane` 分配节目防穿插；树、车、无人机与预烘焙 `112` 帧行人库全部通过 Geometry Nodes `Instance on Points` + 每帧 `refill()` 驱动，配 `use_persistent_data = True` 复用静态城市场景 BVH。
   - **门禁一：`Is Camera Ray` 视觉发光与照明解耦（`seen_only`）**：使用 `ShaderNodeLightPath.Is Camera Ray` 让 `580` 架无人机、`90` 道激光管与太阳炫光“仅相机可见而不照亮街道”（车头灯区分相机直视 `700` 与照路 `4000`），彻底消灭多小光源引发的满街萤火虫噪点。
   - **门禁二：单帧上下拼图 & 3 点 `OPEN_EXR` 锁曝光**：修改参数后严禁直跑整段（单 5 秒镜需 1 小时+），必先跑 `--frames f:f+1:1` 与旧图上下拼图复核；正式渲染前对首/中/尾三帧渲染 `384×216` 16 采样 `OPEN_EXR` 探针，取几何平均亮度锁死整镜曝光消除亮度呼吸。
   - **门禁三：显存门禁 + PNG `IEND` 尾部块自愈**：远端队列脚本 `queue_cut.sh` 仅渲染 EDL 实际裁剪区间；启动前查 `nvidia-smi` 空闲显存 `>= 16000 MiB`，运行中低于 `300 MiB` 主动退让；重启续跑前执行 `drop_broken` 检查近 15 分钟内 PNG 末尾 12 字节是否含 `IEND` 块剔除残帧，并支持 `touch PAUSE` 无损挂起。

### 4. 自适应 DPR 指数退避、`2×` 超采样店招图集、多模态门禁与 EDL 热插拔合成

1. **30 帧中位数耗时自适应画质调节器与指数退避**（`src/main.js#L295-L339`、`src/post.js#L94-L99`）：
   - 面向浏览器沙盒及 `OumuaTown` 等 2.5D 街景，以每 30 帧的帧耗时中位数驱动 `quality` 状态机降级 DPR（`resolution`）与近景特效，防止瞬间掉帧直接退回纯列表；**每次升档失败后将尝试冷却期从 `4 s` 指数退避翻倍至 `60 s`** 杜绝画质反复横跳，并辅以轻量锐化滤镜补偿低 DPR 模糊。
2. **种子驱动 `2×` 超采样虚构品牌图集**（`tools/make_ads.py#L12-L177`、`tools/blender_facade.py#L473-L490`）：
   - 商业街区广告严禁使用真实商标。以确定性种子（如店铺 `slug` 哈希或 `Random(11)`）驱动多版式（`wordmark`/`split`/`sale`/`show`/`product`/`bars`）+ 自动缩字函数 `fitted()`，在 `2×` 分辨率（`1024×1024`）绘制后 Lanczos 下采样至 `512×512` 拼为 `4096×2048` 图集；着色器端按屏幕宽高比 `ROUND(shape)` 整数倍平铺，确保横竖巨幕文字不拉伸变形。
3. **ComfyUI 并发锁 / 连续性账本与 `CosyVoice3` 离线旁白防雷规约**（`huangserva/servasyy_skills@9172d9e` · `QwenAudio/CosyVoice@074ca6d`）：
   - **ComfyUI 防踩踏与哈希账本**：多 Agent 共享 GPU 生图必套 `comfy_submit_lock.mjs#L27-L205`（原子 `mkdirSync` 目录锁 + 死锁 PID tombstone 回收 + 规范化工作流 SHA-256 `.receipt.json`，超时置 `submission_unknown` 冻结防重投）；分镜交付校验 `validate_release_ledger.py#L66-L497` 硬绑定真实图片尺寸、主图哈希 `one_face`、ArcFace `>= 0.80` 及静帧 `hold_of`/`hold_reason`。
   - **CosyVoice3 离线旁白生产铁律**：批产旁白锁定 `Fun-CosyVoice3-0.5B` + `stream=False`（绕开 `cosyvoice/cli/model.py#L360` 将 `self.token_hop_len` 永久从 `25` 翻倍写死成 `100` 的实例污染 Bug，以及 `stream=True` 下 Flow DiT/CausalHiFT 对前缀做 $O(N^2)$ 重复计算与无 `speed` 控制）；预缓存 `<= 15 s` 参考音 `add_zero_shot_spk`（硬上限 `<= 30 s`，`frontend.py#L97`）；由于正文一旦含 `<|endofprompt|>` 等 `<|...|>` 控制符会触发 `text_frontend = False` 并跳过数字转读与自动切句（`frontend.py#L131-L135`），**必须在调用前于外部完成数字转写与按意群切句（不少于参考文本一半长度）**，并用 `[j][ǐ]` 音素标记热修复多音字；避开 DiT TensorRT FP16 精度异常（`cosyvoice.py#L219-L220`）与 Apple MPS 下 `CausalHiFTGenerator` 的 `float64` 报错（`generator.py#L715-L717`）。
4. **EDL 十分钟热插拔组装与卷积尾音混音**（`shots/film-cut.json#L1-L24`、`tools/assemble.mjs#L34-L115`、`tools/mix_soundtrack.py#L26-L94`）：
   - `assemble.mjs` 先把连续硬切镜头归并成 `concat` 分段（`runs`），仅在含 `dissolve` 叠化的段落间串联 `xfade` 防止整条片全接 `xfade` 导致滤镜图内存爆炸；重渲单个 `.cut.mp4` 放回原位即可 10 分钟重装全片，并将精排版实拍图硬编码写入**第 0 帧**锁定社交平台缩略图。
   - `mix_soundtrack.py` 支持截取 BGM 重拍起点（如第 `18 s` 起拍）、对截断音乐用末 `1.5 s` + 衰减高斯噪声做 FFT 卷积延音（`ring`）、旁白前后 `0.3 s` 斜坡 `-7 dB` 闪避与 `tanh(1.25x)/1.25` 软限幅；成片交付前按 automated-motion-and-loudness-qa 补齐 AAC 编码后 `-14 LUFS / <= -2 dBTP` 真峰值验收。

## 反模式与常见踩坑

- **湿滑镜面马路过曝陷阱**：光追管线盲目开启高反光湿地面会把高强天空光镜面反射成一片白茫茫，彻底淹没沥青与人行道纹理；应保持干爽粗糙地面材质。
- **跨引擎色彩空间与 UV 漏转**：Three.js 关掉色彩管理在 sRGB 手写光照（`src/shaders.js#L3`），若导出 Blender 漏做顶点色/车漆 `c ** 2.2` 线性化与 glTF `1 - v` UV 翻转，会导致严重发白或贴图倒置。
- **把 `octree_depth=9` 原始 AI 白模直接塞入城市与欧陆分发盲区**：`TripoSG` 默认 `--faces -1` 直出百万面并受 Tencent Hunyuan License 约束——**明确排除欧盟境内使用与分发**；近景主角建筑若不截断代码重建必在环绕镜头穿帮。
- **跳过单帧对照、同步调多变量与全片逐镜 `xfade`**：一次同时改天光、立面与广告牌既无法归因又成倍浪费 GPU 机时；FFmpeg 滤镜图对全片逐镜串联 `xfade` 会爆内存，必须先合并连续硬切 `concat` 段。
- **`CosyVoice` 长文本直接拼 `<|endofprompt|>` 或无锁并发 ComfyUI**：控制符会静默关闭内置文本前端导致数字漏读与 OOM；无磁盘目录锁并发调用单卡 ComfyUI 会因超时重投导致显存踩踏。

## 源码锚点与参考

- 源码实例：[`huangserva/manhattan-free-roam@bb92af6`](../repos/huangserva__manhattan-free-roam.md) · `VAST-AI-Research/TripoSG@fc5c409` · `huangserva/3DCellForge@df56957` · `huangserva/servasyy_skills@9172d9e` · `QwenAudio/CosyVoice@074ca6d` · [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md) · [`EL4CTEO/blender-skills@1a1cc6c`](../repos/EL4CTEO__blender-skills.md) · [`FFmpeg/FFmpeg@94cafa1`](../repos/FFmpeg__FFmpeg.md)
- 相关模式：[deterministic-code-film-contract](deterministic-code-film-contract.md) · automated-motion-and-loudness-qa
- 2026-11-28 增补：[papercraft-threejs-diorama-film-and-webcodecs-capture](papercraft-threejs-diorama-film-and-webcodecs-capture.md)（`glideSchedule` 速度权重积分进度表 + 高斯地标减速 + `checkContinuity` 渲染前相机连续性预检）
