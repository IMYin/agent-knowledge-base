---
title: "视频逆向拆解、三轨音频预分离、VIDEO.md 分层上下文与分路由局部复刻模式（Video Reverse Engineering & VIDEO.md Layered Context）"
date: 2026-11-30
tags:
  - pattern
  - video-reverse-engineering
  - video-forensics
  - audio-source-separation
  - videomd
  - progressive-disclosure
  - evidence-ledger
  - remake-routing
  - dtw-retiming
summary: "以容器/帧率/运动学取证+JEV拼格与防转码多数投票门控、UVR MDX-Net + BandIt v2 ONNX + 3D-Speaker 先三轨分离再测 F0/韵律、VIDEO.md L0–L4 渐进上下文（~ 观测推断隔离与 morluto/rea 证据账本谱系）及原语能力表+DTW 重装，实现参考视频低 Token 精准溯源与分路由低成本复刻，同时严守多协议许可与 POST-AAC/冻帧补位红线。"
sources:
  - "../repos/JuneYaooo__rea-video.md"
  - "../repos/kwatcharasupat__bandit-v2.md"
domain: "multimodal"
verdict: "以三轨分音、信号取证与四层拆片包实现参考视频精准复刻"
summary_en: "Unites signal forensics, 3-track audio separation, and L0-L4 VIDEO.md progressive packs with DTW retiming for low-token selective video remakes."
visibility: "public"
---

# 视频逆向拆解、三轨音频预分离、VIDEO.md 分层上下文与分路由局部复刻模式（Video Reverse Engineering & VIDEO.md Layered Context）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要对参考视频 / 竞品爆款 MP4（含微信/抖音/小红书二次转码件）做逐镜制作方式溯源（区分实拍、AI 生成、数字人、CG 3D、代码渲染、录屏、静图推拉、静帧、2D/定格动画、影视混剪及 7 类实拍 AI 二次加工），再按镜头类型路由到最省钱、最可控的复刻工具链（`FFmpeg` / `HyperFrames`·`Remotion` / `capsule-cinema` / 实拍排期）。
  - 拆解带背景音乐、拟音与多说话人的参考片并测算人声 F0 基频、气口停顿或唱/说特征（彻底消除 BGM 高频泛音串扰 `421.1 Hz` 假峰与混音拟音漏检）。
  - 向 Coding Agent 交付大型多视频或长剧拆片上下文，需把 `~190k–240k` token 原始 JSON 压进 `2k–4k` token 日常窗口，同时严格防止 VLM 幻觉污染下游制作提示词。
- **什么时候不该用（过度设计信号）**：
  - 手头已有运行态网页 URL / WebGL 源码（直走 [`NiazMorshed2007/reanimate`](../repos/NiazMorshed2007__reanimate.md) CDP 注入取 Shader 与曲线，免走像素猜测）或仅做自己多条未剪 Raw Takes 的口播粗剪（走 [`browser-use/video-use`](../repos/browser-use__video-use.md) 转写优先剪辑）。
  - 15 秒内一次性随拍口播或无参考片的纯从零创作（直接按 `code-rendered-ide-twin-and-expressive-explainer-voice` 与 [`hand-drawn-pixel-stylization-and-animation-remake-loop`](hand-drawn-pixel-stylization-and-animation-remake-loop.md) 生产）。

## 问题本质

- **直接将整片或大 JSON 塞给多模态大模型存在三重结构性失效**：
  1. **视觉画风幻觉与转码失真**：VLM 易把卡通 3D 风格 AI 视频误判为真 3D 渲染，或在实拍原片里编造“时钟数字乱码”；反过来，社交平台二次压缩抹平传感器噪点后，纯离线信号在未见带货（`46.4%`）与影视混剪（`15.5%`）上会大面积崩溃，而盲目用两路视觉读者“多数投票”推翻确定性帧律证据同样会让微信转码准确率从 `98.4%` 跌至 `91.9%`。
  2. **混音特征污染**：在未剥离配乐和音效的混音上测 F0、音高持续度或瞬态起音，会把乐器泛音算进人声（`0.44` vs 干声 `0.24`）且让纯信号音效检出率跌至随机水平（`~0.2`）。
  3. **上下文爆炸与推断混传**：全量特征包动辄 `190k–240k` token，且散文式报告将“镜头里真看到的”与“工具 41% 猜测的”混在同一段里，导致下游生成器把错误猜测当事实固化进昂贵的视频抽卡。

## 标准解法与最小实现骨架

```mermaid
flowchart LR
  MP4["参考 MP4"] --> Probe["1. 容器盒取证 + JEV 拼格 survey<br/>跳过 mdat · GB 45438 · 1568px/1.15MP"]
  Probe --> Audio["2. 音频 3-Stem 分离与聚类<br/>UVR MDX-Net + BandIt v2 ONNX + CAM++"]
  Probe --> Forensics["3. 确定性运动/纹理/封装取证<br/>转场 · RANSAC · Immerkær · 24→30 · 包装OCR"]
  Audio --> Gate["4. 转码感知分组融合门控<br/>_vlm_gate + _majority(禁盲改/禁无图反推)"]
  Forensics --> Gate
  Gate --> VMD["5. VIDEO.md L0–L4 分层包<br/>~ 观测/推断隔离 · 190k → 2k–4k token"]
  VMD --> Route{"6. 原语能力瀑布流 + DTW 重装"}
  Route -->|still_motion| LocalFF["本地 warpAffine ($0)"]
  Route -->|code_render| CodeVid["HyperFrames / Remotion"]
  Route -->|ai_video| GenUnit["edit→remix→keyframes→frames→text<br/>+ warp_map [1/1.25, 3.0]"]
  Route -->|live_action| Shoot["拍摄排期 + 12套布光 + assemble"]
  CodeVid --> QA["7. 补齐成片强制门禁<br/>freezedetect + POST-AAC ebur128(-14 LUFS/-2 dBTP)"]
  GenUnit --> QA
  Shoot --> QA
```

### 1. 容器与运动学确定性取证 + JEV 看图 + 防转码门控

基于 [`JuneYaooo/rea-video@0d0d1e1`](../repos/JuneYaooo__rea-video.md) 的多通道取证管线，遵循“先低成本容器与信号取证、再按需渐进看图、严守单/双读者否决权”：

1. **容器盒先于像素（`rea_video/probe.py#L69-L208`）**：`_scan_bytes()` 按 MP4/MOV 顶层 Box 结构精确跳过 `{b"mdat", b"free", b"skip", b"wide"}`（最多读 `8 MiB`）避免匹配压缩码流里的随机 ASCII；将 `FREE_TEXT_KEYS`（`title`/`description`/`comment`）与 `encoder`/`handler_name` 隔离防止标题提及模型名污染先验；解析 **GB 45438-2025** AIGC 隐式标识（`Label 1/2/3`、`ContentProducer`、`ProduceID`），且仅当 `c2pa`/`jumb` 与生成器弱签名共现时判为 AI（防误伤 Pixel/Leica 相机实拍）。同时由 `decode_fingerprint()` 隔离 `_FINALIZE_ONLY` 规则迭代、`media.py` 将 `ffmpeg stderr` 写入 `TemporaryFile` 防 64 KB 管道死锁。
2. **切镜、空间纹理、帧律与运动学（`shots.py`、`transitions.py`、`features.py`）**：
   - 在 `THUMB_W = 96` 提取自适应硬切、跳切（`JUMP_MIN_CHANGED=0.17, JUMP_RATIO=2.5, JUMP_QUIET=2, JUMP_MIN_RETURN=0.7`）与 `<=18 fps` 静物块断点，拟合 11 类转场并在裁剪黑边后的 `crop_box` 内做运动排伪。
   - 在 `ANALYSIS_W = 480` 提取 Immerkær 传感器噪声 `noise_sigma`、`8×8` 平坦块 `flat_ratio`（单列 `bmean < 28` `dark_std` 识别弱光压缩实拍）、24→30 重复帧与 GOP 清晰度自相关 `sharp_period_ac`、光流+RANSAC `kenburns_score`，以及 4 象限 Farneback 散度/`parallax_score`/梯度轮廓 `pose_change`（分出 `near_static`/`camera_only`/`anchored_pose`/`articulated_action`）。
   - 全片包装层走 `OCR_FPS = 2.0`（`OCR_MAX = 240`）+ `DENSE_FPS = 10.0`（`DENSE_MAX = 1800`）~`0.1s` 校准文字动画与 Lab 色（`ko` 韩文关闭方向分类器），并将 `user_assets`（`>=6` 处浅底小字嵌入截图等真实像素）与 `material.references` 严格分离。
3. **JEV（Judge-Each-Visual）三轮看图与零密钥宿主协同（`survey.py#L1-L80`, `JuneYaooo/rea-toon@c9574d0` `vlm.py#L45-L88`）**：
   - 按 `SHEET_SIDE = 1568`、`SHEET_PIX = 1_150_000` 防模型自动缩图拼出 `overview`（`120×68`），仅对 `transition`/`unsure` 缝隙 `>0.25s` 放大最多 3 轮（`144×81`），再定每镜 `detail` 关键帧；高光/穿帮用 `moments.py` 的 `REACT` 正则与 `SUDDEN_GRID = (16, 25)` 筛出 3–5 处再放大 slow-mo 校验（`check_explain()`）。
   - 无外部 VLM Key 时，`rea-video` 写 `status: "waiting"` 暂停；`rea-toon` 则用 `NeedAgent(BaseException)` + `Pool.map()` 等待本轮全阶段题集落盘后以 **退出码 `3`** 交给宿主 Coding Agent 批量看图填答再无损续跑（跨 Agent 严禁主上下文直读图时可由只读视觉子代理代答）。
4. **防转码融合与反幻觉门控（`classify.py#L156-L250`, `pipeline.py#L537-L753`, `eval/RESULTS.md`）**：
   - 识别 `PLATFORM_TRANSCODES`（微信 `Tencent CAPD MTS`/`Wxmm_`、抖音 `vid:v...` 等）后设 `transcode_degraded` 禁用“无噪声=AI”惩罚；30fps 全片 `>=70%` 时长无重复帧与清晰度周期时触发 `native30` 手机实拍加权。
   - 融合按 `P_final ∝ P_tools^(0.6 × trust) × P_vlm`（`static_hold 1.6`、`still_motion 1.4`、`code_render 1.0`、`live_action/ai_video/cg_3d 0.6`），再经大类分组防分票。**铁律**：① `UNMEASURED = ("anim_2d", "stop_motion", "film_footage")` 必须靠视觉读者触发；② 单 VLM 不可推翻 `>=0.65` 非清晰度周期的 24→30 硬帧律证据；③ **三方共存时禁止两视觉读者简单多数票联手推翻工具**（实测使微信转码组从 `98.4%` 暴跌至 **`91.9%`**）；④ **严禁无视觉能力文本模型**（如 DeepSeek V4.1 Flash）修改画面判断；⑤ 缺铁证时 `_ai_or_live_doubt()` 封顶置信度 **`0.7`**。

---

### 2. 三轨音频预分离后再测 F0 / 韵律 / 唱说与说话人聚类

针对以往直接在混音轨测 F0 出现 `421.1 Hz` 假峰及混音 SFX 检出率仅 `~0.2` 的顽疾，**凡声学测量必须先跑离线 3-Stem 分离再测量**：

1. **立体声人声/配乐主干（`rea_video/stems.py#L21-L78`）**：运行 `UVR-MDX-NET-Inst_HQ_3.onnx`（44.1 kHz 立体声，~67 MB，CPU `~0.6×` 实时）预测伴奏，以 `mix - instrumental` 得到高保真 `vocals.wav`（TTS+Suno 实测 SDR `19.7 dB`）。
2. **BandIt v2 ONNX CPU 三轨剥离音效（[`kwatcharasupat/bandit-v2@d5563d9`](../repos/kwatcharasupat__bandit-v2.md) + `rea_video/effects.py#L19-L108`）**：
   - 原仓 [`configs/models/bandit-mus64.yaml`](../repos/kwatcharasupat__bandit-v2.md) 采用 48 kHz 单声道 STFT（`n_fft=2048, hop=512, hann, reflect, normalized`）→ 64 带 MIDI 重叠 `MusicalBandsplitSpecification` + `NormFC` → `2×8` 交错时频 `ResidualRNN`（`BiGRU`, `emb_dim=128, rnn_dim=256`，非类默认 `12/LSTM`）→ `OverlappingMaskEstimationModule` + `L1SNR`（`~nan_filter` 防静音 NaN），但原生代码耦合 CUDA 且**无 ONNX 导出脚本**。
   - 工程落地采用 30 行纯 NumPy 复现 `48 kHz` STFT/iSTFT + `8s/4s` Hann 重叠滑窗驱动社区导出 `bandit-v2-multi.onnx`（~149 MB，SHA-256 校验，CPU `onnxruntime` `~1.5×` 实时），将 `effects.wav` 检出率从 `1/12` 拉至 `8/12`，并在最终 `music.wav` 中扣除高置信 SFX 时段防串音（因 BandIt v2 为单声道输入，人声与音乐仍由立体声 MDX-Net 主供）。
3. **干声后置测量与两阶段说话人聚类（`audio.py`, `speech.py`, `speakers.py`）**：
   - 仅在 `vocals.wav` 上测 `sustained_note_ratio > 0.3`、`chorus_repeat_share > 0.1`、纯 NumPy HPSS / Krumhansl 调性 / 3–8 Hz 音节包络；本地 Silero VAD + `sherpa-onnx` SenseVoice-int8（~160 MB）转写。
   - **抛弃 pyannote 原生聚类**（多人快切极易混声）：仅取 `pyannote-segmentation-3.0` 边界（`clustering.threshold=0.3` 故意过切）→ 1.5s `3D-Speaker CAM++` 向量聚类（`PIECE_SIMILARITY = 0.42`）→ 同组全音拼接池化重提长向量二次合并（`MERGE_SIMILARITY = 0.62`）输出 `voice_S1.wav..`。
   - **声学边界认知**：短促键盘/点击瞬态仍可能漏入 `vocals.wav`；**Suno 器乐与曲库 BGM 在纯声学信号上不可区分**，普通口播配乐必须降级标注“待听歌识曲或 `--meta` 核实”。

---

### 3. `VIDEO.md` L0–L4 渐进上下文与 `morluto/rea` 证据账本谱系

对比思想源头 `morluto/rea@7025845`（`rea-agents` v`6.10.1`）与文件化落地标准 `videomd/videomd@0837221`（Spec v1 / pkg `1.2.0`），形成两条明确适配路径：

| 抽象层 | `morluto/rea`（高保障 MCP 运行时账本） | `VIDEO.md` + `rea-video`（零服务端静态包） |
|---|---|---|
| **上下文预算分层** | `detail: "summary"` 返回轻量摘要 + `parent_evidence_id` 锚定内存全量 `Evidence` + `rea://evidence/{id}` / `inspect_analysis_view`（UTF-16 流式 `evidence-json` 分页）+ `hot-cold` 4+1 工具发现（275 工具/1 MiB SSE 游标） | **L0 Card**（100–300 tok：`videomd/name/description/source/shots/lang`）→ **L1 Map**（1–2k tok：`````videomd-map```` `path\|tokens\|about`）→ **L2**（`video/scenes.md`、`timeline.md`/`timeline/*.md` ~4k、`x-*`）→ **L3**（`shots/<n>.md` 数百 tok）→ **L4**（`transcript.vtt`/`breakdown.json` 默认不读） |
| **观测 vs 推断隔离** | 强类型三字段：`confidence`（`observed/derived/inferred`）× 5 级 `authority` + `unk_<sha256>` `ResidualUnknown` 五态修订链（`revision` 锁 + `supporting`/`contradicting` 反证） | 三层契约：① DSL 键尾缀 **`~`**（`made~`, `material~`）；② Shot Frontmatter `inferred.{made, p, alternatives, decided_by}`；③ 正文分栏，且约定 **“frames win”** |
| **防篡改与防注入** | `ev_<sha256>` 排除展示路径哈希 + `parseEvidence()` 入账验真 + `TARGET_CONTENT_RESULT_META` 标脏 | `videomd.check()` 仅跑 11 项格式/正则（`TIME_TOLERANCE=0.06`、100% Map 覆盖、`WEBVTT`）；防注入依赖消费者（如 `capsule-cinema` `video_package.py` `DATA_NOTICE` + `safe_path()` + `12000` tok 预算） |

> **多集短剧扩展约定**：`JuneYaooo/rea-toon@c9574d0` 在 `videomd.check()` 兼容位复用 `x-feel`/`x-say`/`x-drama`/`x-report` 与 `SERIES.md`，以 `prior_of()` 硬限制 `recap_eps=3`、`PRIOR_CAST=24` 人脸表、`UNIFY_ALL=64` 跨集合并及 `emotion.py`（`HITS` + `BRIDGE=3.0s` + `DEAD_GAP=30.0s` + `憋→爽`债务账）控制百集爆炸。

---

### 4. 能力原语路由、Episode 隔离与 DTW `warp_map` 重装

1. **三层解耦能力注册中心（`rea_video/capabilities/` + `scripts/validate_capabilities.py`）**：以 `primitives.yaml`（47 原语 × 16 指标）作为稳定中间层隔离 `routing.yaml`（R01–R21/A01–A05/S01–S07）与 120 条 `models/*.yaml` + 50+ `prompting.yaml` 正反正则 Linter，配合 `STALE_DAYS = 90` 过期检查与 `~/.rea-video/capabilities/models/*.yaml` 本地覆写。
2. **成本与可控性优先路由瀑布流（`generation.py`, `remake.py`, `capsule-cinema`）**：
   - **`still_motion` / `static_hold`**：直走本地 `render_still_motion()`（FFmpeg/OpenCV `warpAffine` 复现平移缩放），`$0` API 消耗。
   - **`code_render` / 软件 UI**：导出 `frames/scenes.json` + `packaging/timeline.json` 交由 `HyperFrames` 或 `Remotion` 代码重建（参考 `code-rendered-ide-twin-and-expressive-explainer-voice`），严禁拿生成视频模型凭空画中文 UI。
   - **`ai_video` 单元打包瀑布流**：按机型上限依次选择 **`edit`**（原片改画）→ **`remix`**（原片或 `drive.py` 深度/双尺度 Canny 参考）→ **`keyframes`**（`is_discontinuous_montage()` 防串脸）→ **`frames`**（首尾帧强守 `exclusive_inputs`，严禁重绘首帧配原始尾帧 `capsule_cinema.py#L417`）→ **`text`**；调用前强制过 `no_real_faces`、模型禁词（如 Seedance 2.5 参考模式禁出现 `"修改/延长"`）及 `capsule-cinema` 的 `--dry-run` / `capsule_preflight`（fail-closed + `--accept-preflight-changes`）/ `task_fingerprint` 断点续收 / `image_automatic_retries: 0` 与 `capsule_content_scope.py` `forbidden_reusable_literals` 跨期防污染扫描。
   - **`live_action` + `user_assets`**：聚合同机位生成拍摄排期表 + 12 套布光方案（仅限 `OWN_FILMED` 镜头）+ `assemble --overlays` 回拼。
3. **重切与 DTW 动态时间规整重装（`unit_split.py`, `remake.py#L105-L205`, `remake_assembly.py#L93-L227`）**：对打包生成的多镜片段按硬切与 DP 相似度拆回单镜（裁掉 `<0.4s` 边缘闪烁），在 `WARP_W = 96` 提取 `12×8` 分块 `motion_curve()`，在 **`[1/1.25, 3.0]`**（`MAX_SLOWDOWN=1.25, MAX_SPEEDUP=3.0`）速度窗口内求 DTW `warp_map()` 把 AI 动作峰谷对齐原片整数帧网格，用 `clip_ass()` 剥离残段 `\fade(...)` 后无损混入原音轨与 `compare.mp4`。

---

### 5. 核心工具选型决策矩阵（含 `hypit@e4abc8b` 源码核查修正）

| 工具 / 仓库（`owner/repo@sha`） | 输入前提与适用场景 | 核心工作机制与优势 | 硬边界 / 源码核查修正（2026-11-30） |
|---|---|---|---|
| **[`JuneYaooo/rea-video@0d0d1e1`](../repos/JuneYaooo__rea-video.md)** + `capsule-cinema@864d862` | **任意成品参考 MP4**（含二次转码件），需先摸清底层拍法/素材清单再精准局部复刻与省钱路由 | 容器/运动学取证 + 3-Stem 音轨分离 + `VIDEO.md` L0–L4 + 120 模型能力地图 + DTW `warp_map`（`Apache-2.0`） | 不直接出成片与完整 Remotion 工程；`eval` 冷启动带货/混剪纯离线崩跌需视觉复核；缺 POST-AAC 与冻帧门禁 |
| **`hypit-ai/hypit@e4abc8b`** | 参考片为**口播/泛叙事视频**且单租户自用/代工出片，希望沿词级对齐（WhisperX）一键仿拍 + HTML 精细描边字幕 | SVML/SVS/SVRun 强类型时间锚定；`SourceFrameStore`+`OrderedFrameSink` 多进程 `puppeteer-core` 管道；`caption-fine` 外描边、`depth-stack` 2.5D | **Source-Available 禁多租户 SaaS / 再分发 / 去 LOGO**；无拍法/布光取证；**FAQ 源码纠偏**：`@hypit/wan` **仅生图**（非视频），漏列已接入的 `grok-imagine` & `bach-1.0-pro`，且已接入 **`noiz-yue2-music`/`cover`/`text-to-sound`**（仅缺免费曲库） |
| **[`NiazMorshed2007/reanimate@3f7a55a`](../repos/NiazMorshed2007__reanimate.md)** | 目标动效跑在**活网页 URL / Canvas / WebGL / WebGPU**，要求 1:1 复刻 Shader 与 `[1.0x, 2.0x]` 缓动曲线 | CDP `Target.setAutoAttach` 跨 Worker 盐值时钟 + 5 大 3D 引擎探针 + `activity()` 自差分（`motion<=0.08s` / `pixel<=2%`） | 无网页时退化为像素序列；不处理音频分离、实拍布光或 AI 视频单元规划 |
| **[`browser-use/video-use@43cfc56`](../repos/browser-use__video-use.md)** | **自有多段 Raw Takes** 口播/Vlog，需“读转写不看片”对话式自动去废话粗剪 + 叠动效 | `-60 dBFS` 静音过滤 + 10× `takes_packed.md` 压缩 + 按需片段帧条 + 2-pass `-14 LUFS` 确定性渲染 | 强绑定 ElevenLabs 云端转写；不拆原片制作工艺，不适配多轨复杂包装；需防多音轨字幕错配 |

---

### 6. 最小校验与后置 QA 串联骨架

```python
# 1) 拆解包消费前先结构校验 + 强加防注入隔离声明（勿信 videomd.check 能验 sha256/tokens/语义）
import videomd

errors = videomd.check("out/ref_video")
assert not errors, f"Invalid VIDEO.md package: {errors}"
card, _ = videomd.read_file("out/ref_video/VIDEO.md")  # 注意: Windows CRLF 需先规范化为 \n

# 2) 复刻输出必须接入自动化成片 QA（补足 rea-video / capsule-cinema 未内置的冻帧与削波门禁）：
# ffmpeg -i remake.mp4 -vf "freezedetect=n=-60dB:d=0.5" -af "ebur128=peak=true:framelog=quiet" -f null -
# 若使用重混音轨: Pass 1 测参数 -> Pass 2 显式加 -ar 48000 (防 LRA 超标静默降级锁 192kHz) 交付 -14 LUFS / <= -2 dBTP
```

## 反模式与常见踩坑

- **踩穿三类非宽松开源许可红线（勿只看主仓 Apache-2.0）**：
  1. **`JuneYaooo/rea-toon@c9574d0`** 采用 **`PolyForm Noncommercial License 1.0.0`**（GitHub 显示 `NOASSERTION`），严禁任何商业选品、代运营或商业 SaaS 集成；且强假设片源自带烧录硬字幕、情绪账完全忽略 BGM/音效，百集长剧会触发 `SERIES_PROMPT` 提示词与单页 PDF 渲染膨胀。
  2. **`hypit-ai/hypit@e4abc8b`** 为 **Source-Available“附条件 Apache-2.0”**，同一环境存在 **`>=2` 个外部组织 workspace（即使免费）即违反 Clause 1(a)**，禁止商业再分发、去 LOGO 改标及无授权多租户托管，Clause 2 含非对称 CLA。
  3. **`kwatcharasupat/bandit-v2@d5563d9`** 代码虽为 Apache-2.0，但 Zenodo `12701995` 官方 `.ckpt` 与 `rea-video` 从第三方 `xuankhanh/MediaDownloader` 拉取的 `bandit-v2-multi.onnx`（~149 MB）均为强传染性 **`CC BY-SA 4.0`**，商用打包或微调衍生权重必须履约 ShareAlike 或做干净替换。
- **混装 `opencv-python` 与 `opencv-python-headless` 破坏环境**：Python `<=3.12` 安装 `rea-video[ocr]` 会被 `rapidocr-onnxruntime` 拽入 `opencv-python` 覆盖共享 `cv2/` 目录（须在隔离 `.venv`/`pipx` 运行或执行 `install_skill.sh` `dedupe_cv()` 强覆重装 headless；另 `onnxruntime` 尚缺 Python 3.15+ wheel）。
- **把 `98%–99%` 纸面评测当荒野稳态，或用盲文本模型推翻工具**：`eval/RESULTS.md` 存在 `labels.yaml` 仅 `16s` 实拍、`0` 条 `anim_2d`/`stop_motion`、按片段而非作者切分与规则后调泄露，且冷启动带货/混剪纯离线跌至 **`46.4%` / `15.5%`**；必须保留 Agent 视觉复核，严禁纯文本 LLM 盲改工具判断，也禁在转码片上直接放行两路视觉多数票覆盖工具。
- **盲目克隆 `capsule-cinema` 的 exact 工作流或忽略隐蔽外联**：`exact_media_channels.py` 与 `cat_life_exact.py` 硬编码导入 `.gitignore` 忽略的 `local_*_adapter*.py` 并引用未随仓的 `capsules/cat_life.capsule/`；`rea-video` 的 `chatcut.md` 含无校验 `curl | sh` / `irm | iex` 安装指示，`vlm.py` 对明文 `http://` 网关仅告警不阻断，Gemini `>14 MiB` 文件失败时会留存 Google 服务器至多 `48h`。
- **误以为 `videomd.check()` 与 `rea-video compare` 等价于工业成片 QA**：`videomd.check()` 不核查 `tokens`、`source.sha256`、时间越界与 `~` 语义泄漏（且 `read_file` 不容忍 CRLF、Map 不容路径空格）；`rea-video` 自身亦缺 `OCR_MAX=240` 长片抽帧衰减提示、`to_ass()` `Sans` 占位字体替换、尾部冻帧检测（`vf_freezedetect` EOF 闭合）及成片 **POST-AAC `192 kHz` `ebur128` 削波与 `-14 LUFS`** 校验——成片交付前必须叠加 `automated-motion-and-loudness-qa` 与 [`hand-drawn-pixel-stylization-and-animation-remake-loop`](hand-drawn-pixel-stylization-and-animation-remake-loop.md) 的 `Motion.selfTest()`/`G5`/`look.py` 硬门禁。

## 源码锚点与参考

- 源码实例：
  - [`JuneYaooo/rea-video@0d0d1e1`](../repos/JuneYaooo__rea-video.md) · `videomd/videomd@0837221` · `JuneYaooo/capsule-cinema@864d862` · `JuneYaooo/rea-toon@c9574d0`
  - `hypit-ai/hypit@e4abc8b` · `morluto/rea@7025845` · [`kwatcharasupat/bandit-v2@d5563d9`](../repos/kwatcharasupat__bandit-v2.md)
- 协同与强制互补模式：automated-motion-and-loudness-qa（POST-AAC `192 kHz` `ebur128` & `vf_freezedetect` EOF 闭合） · [hand-drawn-pixel-stylization-and-animation-remake-loop](hand-drawn-pixel-stylization-and-animation-remake-loop.md)（`reanimate` 活网页 CDP 逆向 & `motionmaxxing` `G5`/`look.py` 门禁） · code-rendered-ide-twin-and-expressive-explainer-voice（`code_render` IDE 数字孪生与 F0 分层韵律配音）
