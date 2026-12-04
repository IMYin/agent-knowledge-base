---
title: "JuneYaooo/rea-video"
date: 2026-11-30
repo: "JuneYaooo/rea-video"
commit: "0d0d1e1"
tags:
  - video-reverse-engineering
  - forensics
  - videomd
  - onnx
  - prompt-engineering
  - remake-planning
  - agent-skills
summary: "面向编码 Agent 的视频制作方式逆向拆解与复刻规划工具（Apache-2.0），以“容器元数据 + 帧率/噪声/运动学确定性取证 + JEV 渐进看图 + VLM/Agent 分组贝叶斯融合”逐镜判定 11 类画面来源与实拍 AI 二次加工，并沉淀分层按需加载的 VIDEO.md 包与 120 个模型能力地图驱动的复刻/DTW 重装管线。"
domain: "multimodal"
verdict: "确定性运动取证融合贝叶斯判源，沉淀分层VIDEO.md"
summary_en: "Video-forensics planner fusing kinematics checks and Bayesian VLM scoring to classify 11 visual sources into tiered VIDEO.md packs."
visibility: "public"
---

# JuneYaooo/rea-video

> 仓库地址：https://github.com/JuneYaooo/rea-video · 审计版本：`JuneYaooo/rea-video@0d0d1e1` · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：面向在 Claude Code、Codex 等编码 Agent 中工作的视频创作者、剪辑师与 AI 视频工程团队的「参考视频逆向工程与可执行复刻规划 CLI + Agent Skill」（`pyproject.toml#L6-L8`, `skills/rea-video/SKILL.md#L1-L18`）。在作者生态中，它与 JuneYaooo/capsule-cinema（生成与时间线执行端）、JuneYaooo/rea-toon（多集短剧工作流）及开放包规范 videomd/videomd 分工协作：`rea-video` 专注于从成片像素、容器盒、音轨和包装层反推“每一镜究竟如何制成”，并把结论编译为大模型易读、省 Token 且可校验的复刻工程契约。
- **相比常规做法解决的关键痛点**：
  1. **直接把视频整段喂给 VLM 既烧钱又容易“凭画风幻觉”**：多模态大模型常把卡通 3D 风格的 AI 视频误判成真 3D 渲染、把含 24→30 抽帧节奏的 AI 片在转码后看成实拍、或编造不存在的手指形变证据（`rea_video/pipeline.py#L670-L729`, `eval/RESULTS.md#L80-L91`, `skills/rea-video/references/setup.md#L65`）。`rea-video` 先在 CPU 本地抽取低成本确定性特征，再对高不确定片段触发 JEV 分级看图和融合仲裁。
  2. **原始 JSON 拆解包动辄数十万字，直接塞给 Agent 上下文爆炸**：通过输出遵循 `videomd>=1.2` 的 `VIDEO.md` L0–L4 分层上下文包（L0 名片 ~150 tokens → L1 地图 ~1k tokens → L2 按主题分文件 / `timeline.md` → L3 逐镜 `.md` → L4 原始数据与媒体），并用字段名后缀 `~`（如 `made~`、`material~`）严格区隔“画面/仪器直接观测”与“工具/模型推断”（`rea_video/videomd.py#L1-L12,L43-L44`, `skills/rea-video/SKILL.md#L44`）。
  3. **拆解与复刻模型能力脱节、提示词和参数跨模型失效**：内置三层独立的数据化能力地图（47 个原语 × 16 项验证指标 × 120 个模型条款及 50+ 份模型专属 `prompting.yaml` 规范），在真正调用生成 API 前完成分单元打包、参考冲突排查（`exclusive_inputs`）与提示词 Linter 预检（`rea_video/capabilities/README.md#L8-L58`, `rea_video/generation.py#L948-L1162`）。
- **开源协议**：**Apache-2.0**（`LICENSE#L1-L200`, `Copyright 2026 JuneYaooo`, `pyproject.toml#L11`）；注意内置运行时自动拉取的 BandIt v2 权重遵循 **CC BY-SA 4.0**（`rea_video/effects.py#L5-L7`, `README.md#L292`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python `>=3.10`（`pyproject.toml#L10`），核心依赖 `numpy>=1.24,<3`、`opencv-python-headless>=4.8,<5`、`Pillow>=9.0`、`PyYAML>=6.0`、`videomd>=1.2`、`onnxruntime>=1.16`（`pyproject.toml#L12-L19`）；可选 `[ocr]` 依 Python 版本分流 `rapidocr-onnxruntime>=1.3,<2`（`<3.13`）与 `rapidocr>=3.4,<4`（`>=3.13`）（`pyproject.toml#L25-L28`）；可选 `[asr]` 引入 `sherpa-onnx>=1.12`（`pyproject.toml#L31`）；系统依赖 `ffmpeg` / `ffprobe`（`scripts/install_skill.sh#L8-L10`）；输出 PDF 额外调用本机 Chrome / Chromium / Edge（`rea_video/pdf.py`）。
- **关键目录树与职责划分**：
  - `rea_video/cli.py`（1,219 行）、`cli_en.py`（192 行）、`pipeline.py`（1,235 行）、`probe.py`（208 行）、`survey.py`（1,112 行）、`memory.py`（309 行）、`media.py`（331 行）、`clean_paths.py`（179 行）、`util.py`（339 行）、`i18n.py`（140 行）：CLI 子命令入口、端到端编排、`decode_fingerprint()` 增量失效控制、MP4/MOV 容器盒与 GB 45438-2025 AIGC 解析、JEV 多轮分格看图、跨视频纠偏记忆及环境/路径清洗。
  - `rea_video/shots.py`（564 行）、`transitions.py`（634 行）、`features.py`（665 行）、`classify.py`（675 行）、`motion.py`（477 行）、`layers.py`（553 行）、`overlay.py`（278 行）、`faces.py`（110 行）、`assets.py`（273 行）、`visual.py`（176 行）、`vlm.py`（604 行）、`gemini.py`（138 行）、`review.py`（394 行）：切镜与转场拟合、噪声/平涂/24→30 抽帧/Ken Burns/3D 运动学提取、11 类制作方式打分与 VLM/Agent 融合仲裁、RapidOCR/YuNet 检测及双模态读者接入。
  - `rea_video/stems.py`（240 行）、`effects.py`（210 行）、`audio.py`（633 行）、`sound_source.py`（301 行）、`speech.py`（323 行）、`speakers.py`（445 行）、`prosody.py`（153 行）、`performance.py`（235 行）：UVR MDX-Net 两轨人声分离、BandIt v2 三轨音效分离、纯 NumPy HPSS/节拍/Krumhansl 调性、SenseVoice / 孟加拉语 zipformer ASR、pyannote+3D-Speaker 说话人聚类与表演路由。
  - `rea_video/aspects/`（`__init__.py`、`base.py`、`lighting.py`、`camera.py`、`framing.py`、`grade.py`、`editing.py`、`fmt.py`、`subject.py`、`vocab.py`，共 1,351 行）、`reveal.py`（403 行）、`moments.py`（1,181 行）、`dance.py`（388 行）、`entities.py`（215 行）、`narrative.py`（88 行）：可扩展实拍技法测量维度、魔术揭秘/反转/高潮/穿帮三阶段抓帧与慢放图解、舞蹈动作驱动识别、角色/场景表与 8 类叙事作用。
  - `rea_video/videomd.py`（581 行）、`packaging.py`（1,966 行）、`report.py`（1,454 行）、`pdf.py`（55 行）：`VIDEO.md` + `video/` 分层包生成器、全片两遍 OCR 字幕/花字/贴纸/画中画追踪、ASS/SRT 生成、无 JS CSP 安全 `report.html` 与 `report.pdf`。
  - `rea_video/capabilities/`（`schema.json`、`primitives.yaml`、`routing.yaml`、`prompting.yaml`、`MATRIX.md`、`README.md`、`models/*.yaml`）、`plan.py`（444 行）、`production.py`（715 行）、`generation.py`（1,387 行）、`remake.py`（629 行）、`code_remake.py`（157 行）、`redraw.py`（254 行）、`unit_split.py`（183 行）、`drive.py`（632 行）、`playbook.py`（545 行）、`integrations/`（`capsule_cinema.py` 450 行、`run_remake.py` 213 行、`to_capsule.py` 61 行）：能力地图、多模型分单元打包与提示词 Linter/Rewriter、DTW 动作重定时重装、多镜头生成片重切、`code-remake` 与 `capsule-cinema` 桥接。
  - `rea_video/evaluate.py`（407 行）、`eval/RESULTS.md`（187 行）、`skills/rea-video/`（`SKILL.md` 155 行 + 13 篇 `references/*.md`）、`.agents/plugins/`、`.claude-plugin/`、`.codex-plugin/`、`scripts/`（`validate_capabilities.py` 239 行、`install_skill.sh` 118 行、`bench_{speakers,transitions}.py`、`render_flow_svg.py`）。

## 核心实现源码级剖析（附文件路径与行号）

> 基于真实源码阅读，覆盖全部分析、分离、包装、能力地图、复刻重装与技能分发子系统。

1. **CLI 隔离安全、端到端编排与 JEV 分级看图**（`rea_video/cli.py#L18-L35,L381-L409`, `pipeline.py#L39-L70`, `probe.py#L69-L195`, `survey.py#L41-L80`, `media.py#L213-L253`）：
   - **安全环境加载与路径清洗**：`cli.py#L18-L35` 显式禁止从当前工作目录加载 `.env`（防止在他人仓库运行 `rea-video` 时通过 `.env` 劫持 `REA_VLM_BASE_URL` 或 `CAPSULE_CINEMA_PYTHON`），仅读取包内 `.env` 或显式 `--env-file` / `prefs env_file`；`_capsule_command()`（`cli.py#L381-L396`）同样只认 CLI `--capsule-root` 或用户 `prefs`，拒绝信任外部 `jobs.json` 内嵌的 `capsule_root`。`media.py#L223-L253` 将 `ffmpeg` 的 `stderr` 重定向到 `tempfile.TemporaryFile()` 而非 `PIPE`，避免损坏视频打印超 64 KB 解码错误导致 `stdout` 死锁。`pipeline.py#L65-L70` 维护 `_FINALIZE_ONLY` 集合计算 `decode_fingerprint()`，调整分类/报告/复刻规则时免重新解码视频。
   - **容器层先于像素取证（`probe.py#L69-L208`）**：`_scan_bytes()`（`#L72-L100`）按 MP4/MOV 顶层 Box 结构精确跳过 `{b"mdat", b"free", b"skip", b"wide"}`（最多读 `8 MiB`），避免扫描压缩码流里偶发的随机 ASCII 串（如 `"vEo"`）；将 `FREE_TEXT_KEYS`（`title/description/comment` 等用户自填文本）与工具写入的 `encoder/handler_name` 分开，防止标题里提到某生成器名称误拉高 AI 概率（`#L55-L56,L165-L185`）；支持解析中国 **GB 45438-2025** AIGC 隐式标识 JSON（`Label 1/2/3`、`ContentProducer`、`ProduceID`，`#L109-L163`），并将 `c2pa`/`jumb` 盒子与生成器弱签名共现才判为 AI 凭证，以免误伤自带 C2PA 签名的 Pixel/Leica 相机实拍（`#L187-L193`）。
   - **JEV（Judge-Each-Visual）三轮由粗到细看图（`survey.py#L1-L80`）**：将采样图拼满 `SHEET_SIDE = 1568`、`SHEET_PIX = 1_150_000`（对齐 Claude 等模型无缩放输入上限），首轮按变化曲线与等距各半采样生成低清总览（`overview` `120×68` 面积），仅对答 `transition`/`unsure` 且间距 `>0.25s` 的缝隙做最多 3 轮密帧 `zoom`（`144×81`），最后对每镜出 `detail` 定关键帧角色与外观。无 `--vlm` 时写入 `status: "waiting"` 暂停文件由多模态 Agent 填答继续。

2. **切镜检测、视觉运动学取证与三方仲裁融合**（`rea_video/shots.py#L16-L80`, `features.py#L21-L80,L566-L665`, `classify.py#L32-L73,L156-L250`, `pipeline.py#L537-L753`, `vlm.py#L163-L220`, `gemini.py#L23-L100`）：
   - **多模态切镜与转场几何拟合**：`shots.py` 在 `THUMB_W = 96` 灰度/直方图轨迹上同时检测自适应硬切、跳切（`JUMP_MIN_CHANGED = 0.17, JUMP_RATIO = 2.5, JUMP_QUIET = 2, JUMP_MIN_RETURN = 0.7`）以及 `<=18 fps` 低帧率静物块突变（`_rest_breaks`，`#L24-L26`）；`transitions.py` 对非硬切边界拟合成对单调线性渐隐/叠化、直线边缘运动（`wipe/push/cover/reveal`）、环形缩放或抖动/甩镜/故障（`moving_kind`），且通过 `crop_box` 在黑边裁切后的有效画面内做全局运动排伪。
   - **空间纹理 + 时域帧律 + 3D 运动学（`features.py#L21-L80,L566-L665`）**：在 `ANALYSIS_W = 480` 下计算 Immerkær 非边缘像素传感器噪声 `noise_sigma`（`#L36-L49`）、`8×8` 平坦块比例 `flat_ratio`（并分离暗部 `bmean < 28` 的 `dark_std`，识别弱光转码压黑实拍而非渲染纯色底，`#L72-L80`）、24→30 重复帧周期与 GOP 清晰度周期自相关 `sharp_period_ac`、光流 + RANSAC 相似变换 `kenburns_score`。`kinematics_summary()`（`#L566-L665`）结合 4 象限 Farneback 光流径向散度、视差四分位距 `parallax_score` 以及多尺度中心梯度轮廓模板匹配 `pose_change`，将每镜划分为 `near_static` / `camera_only` / `anchored_pose` / `articulated_action`。
   - **转码降级防护与融合门控（`classify.py#L156-L250`, `pipeline.py#L537-L753`）**：
     - 11 类底层画面中，`UNMEASURED = ("anim_2d", "stop_motion", "film_footage")` 没有任何确定性像素打分依据，只能由视觉读者触发（`classify.py#L34-L35`, `pipeline.py#L690-L691`）。
     - `video_context()`（`classify.py#L156-L180`）识别微信/抖音/快手/小红书/YouTube 等 `PLATFORM_TRANSCODES` 后禁用“无传感器噪声=AI”惩罚并标记 `transcode_degraded`；同时若 30fps 文件中实拍类画面 `>=70%` 时长无重复帧且无清晰度周期，标记 `native30` 为手机实拍加权。
     - `_vlm_gate()`（`pipeline.py#L670-L729`）与 `_majority()`（`#L732-L753`）在只有单一视觉读者时执行严格门控（`VLM_WEIGHT = 0.7`）：允许看图在 `cg_3d / code_render / screen_capture` 等“渲染大类”内部改判或通过 `big_face`/`lowlight` 救回近景人物，但在工具拥有高置信 `>=0.65` 且非纯清晰度周期的 24→30 帧率硬证据时拒绝单方面把 AI 改为实拍；三方同时存在时采用组级多数票（且故意禁止两个视觉读者联手推翻工具，实测联合改判会让转码集准确率从 98.4% 掉到 91.9%，`eval/RESULTS.md#L91`）。无明确 AIGC 标识或原生 30fps 实证的 AI/实拍歧义镜头由 `_ai_or_live_doubt()`（`pipeline.py#L537-L592`）强制置信度封顶 `0.7` 并附带不确定原因。
   - **VLM 双通路（`vlm.py#L163-L220`, `gemini.py#L23-L100`）**：`VLMClient` 按请求+媒体哈希做 SHA1 磁盘缓存，并在 `http://` 非本地网关发送 Bearer Key 时记录明文警告（`vlm.py#L179-L180`）；`GeminiClient` 默认使用 `gemini-3.7-flash`（`gemini.py#L24`），`<=14 MiB` 内联传递、超出走 Files API 上传并在 `finally` 块尝试 `_delete()`（失败记录 48 小时自动过期警告，`#L25,L86-L100`）。

3. **音频 3-Stem 分离、纯 NumPy DSP、本地 ASR 与两阶段说话人聚类**（`rea_video/stems.py#L21-L78`, `effects.py#L19-L100`, `speech.py#L30-L100`, `speakers.py#L36-L100`）：
   - **双模型互补分离与音效减法**：`stems.py` 使用 `UVR-MDX-NET-Inst_HQ_3.onnx`（44.1kHz Stereo，约 67 MB，从 `TRvlvr/model_repo` 拉取）预测伴奏并用 `mix - instrumental` 反算人声干声（实测 TTS+Suno BGM 分离 SDR 19.7 dB，`eval/RESULTS.md#L54`）；针对混音起音检测在咸鸭蛋评测中精率仅 ~0.2 的短板，`effects.py` 引入 **BandIt v2 多语种 ONNX**（48kHz 8s 滑窗交叉淡入，输出 `speech / music / effects` 三轨，约 149 MB，CC BY-SA 4.0 权重托管在 `xuankhanh/MediaDownloader` Release `#L20-L24`），且 `stems.py` 在构造最终 `music.wav` 时扣除高置信音效命中时段避免配乐轨串入拟音。
   - **纯 NumPy 音乐分析与安全缓存下载**：`audio.py` 不依赖 `librosa`/`madmom`，自行实现 HPSS 谐波打击分离、3–8Hz 音节调制包络、自相关 BPM（含半速/倍速候选）、Krumhansl 调性轮廓与干声持续音高/副歌重复率（辨别“唱/说”及 MV/曲库先验）；所有外部模型下载均通过 `ensure_file()` 或独立解压临时目录实现 **SHA-256 强校验**、`.part` 原子重命名以及 `tarfile` 白名单文件单抽防路径穿越（`stems.py#L40-L59`, `speech.py#L88-L100`, `speakers.py#L76-L84`）。
   - **本地 ASR 与抛弃原生聚类的说话人重嵌入**：`speech.py` 以 Silero VAD 切分后调用 `sherpa-onnx` SenseVoice-int8（中/英/日/韩/粤 ~160 MB；遇到孟加拉语可通过 `--asr-lang bn` 切换 ~90 MB 流式 zipformer `#L40-L44`）；`speakers.py#L6-L19,L36-L100` 指出 pyannote 原生聚类在多人快切对话易混人声，因而仅保留 `pyannote-segmentation-3.0` 的发言边界（`clustering.threshold=0.3` 故意过分），再以 1.5s 片段抽取 `3D-Speaker CAM++` 向量聚类（`PIECE_SIMILARITY = 0.42`），随后将同一组全部音频拼接池化重抽一次长音频向量做二次合并（`MERGE_SIMILARITY = 0.62`）与短片段归并，分别导出 `stems/voice_S1.wav`…。

4. **可扩展拍法维度（Aspects）与魔术/高光三阶段揭秘**（`rea_video/aspects/lighting.py#L1-L80`, `docs/dev/aspects.md#L1-L17`, `rea_video/moments.py#L1-L80`, `rea_video/reveal.py#L1-L80`）：
   - **声明式 Aspect 插件注册（`docs/dev/aspects.md#L1-L17`）**：`framing`、`camera`、`lighting`、`editing`、`format` 等维度实现统一 `Aspect` 接口（`measure -> shot_fields/video_fields -> interpret -> summarize -> check`），其中 `lighting.py#L59-L80` 按鼻梁中线/焦点框两侧在线性光空间测光比、明暗过渡宽度（`HARD_TRANSITION = 0.16` 判定硬光）与上下光比（`FROM_BELOW_TB = 0.85` 识别屏幕底光），映射到 `SETUPS` 器材方案并在输出中严格区分「测量 / VLM / Agent 看图」三列来源而非求平均；但仅对 `OWN_FILMED` 镜头给出实拍布光单，AI/3D 镜头明确标注“非拍摄方案，仅供写提示词”。
   - **特殊时刻 `find -> pin -> explain` 与反幻觉校验（`moments.py#L1-L80`, `reveal.py#L1-L80`）**：`moments.py` 结合人声情绪/感叹词正则 `REACT`、背景静帧突发变化块网格 `SUDDEN_GRID = (16, 25)` 生成免费候选线索，只对极少数重点片段（~3–5 次 VLM/Agent 调用）生成密集放大图，再用 `reveal.py` 裁切局部焦点框（`ASPECT = (0.6, 1.8)`）、绘制标红圆圈逐帧图解与 1/3~1/10 倍速揭秘短片；`check_explain()` 验证解说步骤引用帧与局部变化不晚于切镜/反应。

5. **`VIDEO.md` 分层上下文包与全片包装/安全报告管线**（`rea_video/videomd.py#L1-L100,L494-L581`, `rea_video/packaging.py#L25-L80,L1618-L1690`, `rea_video/overlay.py#L23-L80`, `rea_video/report.py#L175-L230`）：
   - **Token 预算驱动的渐进文件契约**：`videomd.write()`（`videomd.py#L494-L565`）先清空旧 `video/` 防止不同镜数残留，写入 `VIDEO.md` L0 Frontmatter（总览名片）与 L1 `videomd-map`（每行附 `tokens(body)` 估算值，方便 Agent 评估是否打开），`timeline.md` 用单行键值对串联全片（`story/seen/act/.../made~/material~/remake/flag`），最后写入每镜 `.md`、主题文件与 `transcript.vtt`，在 macOS 下自动执行 `dot_clean -m` 清理 AppleDouble 文件（`#L563-L564`）并用 `videomd.read/check` 做规范合宪验证（`#L570-L581`）。
   - **全片两遍 OCR + 贴纸运动补偿 + ASS/CSP 报告**：`packaging.py#L39-L46` 以 `OCR_FPS = 2.0`（全片封顶 `OCR_MAX = 240` 帧）结合 `DENSE_FPS = 10.0`（`DENSE_MAX = 1800`）测量字幕/花字/标题入场动画与 Lab 聚类填充/描边色，对 `ko` 韩文特意关闭方向分类器避免 180° 翻转乱码（`overlay.py#L38-L41`），并在 `to_ass()`（`packaging.py#L1618-L1656`）导出带 `\pos` 和缓动标签的 ASS 字幕文件（硬编码回落字体 `Sans`）；`restyle_rendered()`（`#L1659-L1689`）在分类后对代码/录屏镜头用更严格的平坦背景采样重测文字样式。`report.py` 生成 Markdown 与零 JS CSP 报告 `report.html`，且通过 `_AGENTS` 白名单（`#L191,L202-L208`）区分报告由“AI 助手”还是人类名字复核。

6. **数据化能力地图、多策略单元打包、提示词 Rewriter 与 DTW 时间线重装**（`rea_video/capabilities/`, `scripts/validate_capabilities.py#L201-L239`, `rea_video/plan.py`, `production.py`, `generation.py`, `remake.py`, `code_remake.py`, `unit_split.py`, `drive.py`, `integrations/`）：
   - **三层解耦的能力地图与静态校验**：`capabilities/primitives.yaml`（47 个原语 + 16 个验证指标）作为稳定中间层，把 `routing.yaml`（21 条画面规则 R01–R21 + 5 条音频规则 A01–A05 + 2 条后期规则 + S01–S07 分段原则）与 `models/*.yaml`（120 个模型条目，含已关停但刻意保留用于校验回归的 `sora-2`）解耦。`validate_capabilities.py` 强制校验 JSON Schema、原语空缺、路由模型是否真的声明了目标原语、`prompting.yaml` 缺失预警与超过 `STALE_DAYS = 90` 天的条目。
   - **用户本地能力覆盖与生成单元打包机（`plan.py#L353-L388`, `generation.py#L162-L260,L668-L752,L885-L985,L1164-L1280`）**：`Planner` 自动合并 `~/.rea-video/capabilities/models/*.yaml` 覆盖内置版本；`choose_strategy()` + `pack()` 按机型上限在 `edit`（原片改画）→ `remix`（原片/深度/边缘控制视频作参考）→ `keyframes`（多图关键帧，附 `is_discontinuous_montage()` 防止不相干角色散装进无时间戳图池串脸）→ `frames`（逐镜首尾帧，严格遵守 `exclusive_inputs` 且不让重画首帧配对未重画尾帧 `capsule_cinema.py#L417`）→ `text` 降级选择调用策略；`checks()` 与 `lint()` 在花钱前核对 `no_real_faces`（如 Seedance 2.x 禁传真人脸帧）、参考图/时长越界、模型语言要求、禁忌词（如 Seedance 2.5 参考模式下出现“修改/延长”会被网关错判为编辑任务，`prompting.yaml#L72-L73`）和分段镜头编号数量；`rewrite_prompts()` 可调 LLM 自动改写并在不通过 Lint 时回传错误重试 1 轮。
   - **局部零成本重建 + DTW 动作重定时 + 桥接（`remake.py#L29-L205,L306-L465`, `code_remake.py#L43-L157`, `unit_split.py#L48-L183`, `drive.py#L222-L435`, `integrations/`）**：
     - `still_motion`（`render_still_motion()`）直接以测得的仿射缩放/平移参数在本地 `ffmpeg` 重建；`code_remake` + `redraw.py` 对暗底粒子/点云生成带可调 `spec.json` 的初稿并用 5 轮中帧比对自动校准粒子数量与背景辉光；`drive.py` 在开启动作驱动时自动擦除字幕/贴纸并按运动波谷切段、优先通过 PyTorch 或 HuggingFace ONNX 下载 `Depth-Anything-V2-Small`（不可用时退化为双边滤波+Sobel 代理深度）生成灰度深度或平滑双尺度 Canny 边缘控制片。
     - 对生成的 AI 片段，`unit_split.py` 先按实际画面硬切与 DP 结构相似度拆回原计划单镜（裁掉 <0.4s 边缘闪烁），再由 `remake.py#L105-L205` 在 `MAX_SLOWDOWN = 1.25` ~ `MAX_SPEEDUP = 3.0` 范围内对运动曲线做动态时间规整（DTW `warp_map()`）与原始音频混合输出 `remake.mp4` 和 `compare.mp4`。`capsule_cinema.py` 与 `run_remake.py` 通过参数自适应、持久化 `.task.json` 与路径隔离桥接 `capsule-cinema`，并在 `export_capsule_analysis(..., keep_source_text=False)` 默认脱敏商业文案/路径防止配方污染。

7. **多集基准评测、双插件市场分发与安装冲突治理**（`rea_video/evaluate.py#L232-L407`, `eval/RESULTS.md#L1-L187`, `scripts/install_skill.sh#L49-L118`, `skills/rea-video/SKILL.md#L1-L155`）：
   - **诚实分片评测机制**：`evaluate.py` 按时长加权统计准确率，自动输出 `by_resolution` 与 `by_camera` 切片误差表、`cut_f1` 边界和 `packaging_check`（字幕召回/精确率/填充描边与关键词高亮匹配率），并对比“只用工具 / +Gemini VLM / +Agent 看图复核”三档得分；明确将 `eval/holdout*.yaml` 和真实平台样本 `articles/daihuo/koubo/film` 分开归档并在文档如实披露样本污染与独立性局限。
   - **工程化安装脚本与跨 Agent 打包**：提供 `.agents/plugins/marketplace.json`、`.claude-plugin/{marketplace,plugin}.json` 与 `.codex-plugin/plugin.json` 三套分发清单；`scripts/install_skill.sh` 不仅兼容 PEP 668（自动依次回退 `pip -> pipx -> .venv`）、限定 Python 3.10–3.14（因 `onnxruntime` wheel 滞后于 3.15+）和规避插件缓存目录的 `-e` 可编辑安装（`PLUGIN_COPY=1`），还专门用 `dedupe_cv()` 在安装 `rapidocr-onnxruntime`（`<=3.12`）后卸载其挟带的 `opencv-python` 并 `--force-reinstall --no-deps` 重装 `opencv-python-headless` 以防止共用 `cv2/` 目录覆盖损坏。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **严格遵循“测量事实 vs 视觉推断”的双轨分离与反幻觉门控**：`_vlm_gate`、`DOUBT_CAP = 0.7`、`check_explain`、三栏不均摊对比表，以及 `VIDEO.md` 以 `~` 区分观测与推断，有效遏制纯文本或看图模型“一眼自信错判”（如瞎猜 `eval/RESULTS.md#L76-L78` 中 DeepSeek V4.1 Flash 无图盲改 4 次错 2 次后被明确立规禁止）。
  - **针对真实社交转码降级的工程对冲**：识别 `Tencent CAPD MTS`/`Wxmm_`/`vid:v...` 后关闭失真传感器噪声特征与伪插帧判定，借助整片 30fps 无重复帧率 + 低照度暗部颗粒分离把公众号转码样片准确率从 79% 拉升至 92%–97.2%（`eval/RESULTS.md#L56-L74,L155`）。
  - **可校验、带时效与禁忌词 Linter 的数据化模型路由**：用原语接口隔离 120 个快速迭代的视频/图像模型，并把厂商文档坑点直接编码成正则表达式预检规则与互斥输入表。
  - **全链条下载安全基线**：7 个 runtime ONNX / tar 模型包均硬编码固定 Commit/Release URL 与 SHA-256 校验、进程隔离 `.part` 写入，解压 tar 仅抽取白名单文件写固定文件名彻底免疫路径穿越；CLI 拒绝加载当前目录 `.env` 与 `jobs.json` 内不可信根目录。

- **局限、隐含假设与潜在坑点**：
  1. **离线确定性分类在冷启动社交真实视频上急剧跌落**：`eval/RESULTS.md#L97-L163` 如实披露，规则未见过的抖音带货 `daihuo.yaml` 只用工具仅 **46.4%**（从头重解码最新代码为 **63.2%**），影视混剪 `film.yaml` 仅 **15.5%–15.8%**（像素层面与实拍/AI 完全不可分），`particles.yaml` 仅 **66.7%**（暗底大光斑散景漏检），且漏检暗色半透明背景照片、暗色主题网页截图与无明确标签的 2D/定格动画；真正达到 ~97%–99% 高度依赖外接 VLM 或多模态 Agent 看图复核。
  2. **隐性大规模模型拉取与许可证边界混杂**：除 PyPI 依赖外，首次完整运行会在后台向 `~/.cache/rea-video/models` 拉取 **~410+ MB** 模型文件（UVR MDX-Net ~67 MB + BandIt v2 ~149 MB + SenseVoice ~160 MB + pyannote/3D-Speaker ~35 MB，外加按需语种 OCR 8–14 MB、孟加拉语 ASR ~90 MB、YuNet ~230 KB 及可选 HuggingFace Depth-Anything-V2-Small）；更关键的是 `BandIt v2`（`rea_video/effects.py#L6,L20`）不仅二进制托管于第三方非原作仓库 `xuankhanh/MediaDownloader`，其权重更采用强传染性的 **CC BY-SA 4.0** 协议（对比主仓库 Apache-2.0），企业分发/商用集成时必须独立审查或替换音效分离权重。
  3. **默认生成引擎 `minimax-h3`、文档内参不自洽与模型注册表时效风险**：CLI（`cli.py#L976`）、`generation.py#L1164` 与 `SKILL.md#L110` 已将默认引擎切换为 `minimax-h3`，但 `skills/rea-video/references/output-template.md#L7,L46` 仍残留旧文案（要求“先停下问模型”且举例“默认 Seedance 2.0 不支持多镜头”）；能力地图本身亦有 7 个已录入视频模型缺少 `prompting.yaml` 规范（`validate_capabilities.py` 报 WARN），`capabilities/README.md#L20` 写的“43 个原语”亦落后于实际 47 个原语；且大量条目标注 `confidence: low/medium` 或 `third-party`、验证时间集中于 `2026-10-29`–`2026-11-22`，超过 90 天即过期失真，高度依赖人工 + 网页核验持续维护。
  4. **VLM 隐私/成本/传输及赞助商工具安全边界**：
     - 启用 `--vlm` 会把裁剪片段/帧上传至第三方多模态端点（Gemini 默认 `gemini-3.7-flash` 超过 14 MiB 走 Files API，虽有 `finally` 删除但失败时将在 Google 服务器留存至多 48 小时，`gemini.py#L4-L7,L24,L99`）；长视频即使触发 `max_vlm_shots = 60` 限流（`pipeline.py#L39-L62`）仍可产生 ~60 次并发视频/图像 API 消耗；`vlm.py#L179-L180` 发现非本地 `http://` 网关仅打 warning 不中断请求，存在明文泄露 API Key 风险。
     - `skills/rea-video/references/chatcut.md#L24-L25` 引导 Agent 在未预装桌面端时执行远程管道脚本安装赞助商产品 ChatCut（`curl -fsSL ... | sh` 与 `irm ... | iex`），属于高权限远程执行链路，生产环境应由人工审查安装包而非无校验直跑。
  5. **打包与重装工程细节瑕疵**：`packaging.py#L39-L40` 将全片 OCR 上限卡在 `OCR_MAX = 240` 帧（超 8 分钟视频实际抽样率跌破 0.5 fps）；`to_ass()`（`#L1620,L1642`）硬编码 `Sans` 占位字体；`restyle_rendered()`（`#L1673-L1677`）仍使用 `cv2.VideoCapture` 的 `CAP_PROP_POS_MSEC` 随机寻帧而非 `ffmpeg` 精确取帧；`remake.py#L454` 直接在 `ffmpeg` `-filter_complex` 字符串中使用 `drawtext`（依赖 `libfreetype` 构建，虽加了无字降级但多一层外部构建敏感性）。

- **文档与代码中提及的外部 GitHub 代码仓库清点**：
  - **伴生核心仓库（已在知识库归档）**：JuneYaooo/capsule-cinema（生成调度与时间线执行端）、JuneYaooo/rea-toon（多集短剧链）、videomd/videomd（`VIDEO.md` 开放规范与校验库）。
  - **值得特别标记的第三方代码库/竞品参照/非上游权重宿主**：
    1. `https://github.com/xuankhanh/MediaDownloader`（`rea_video/effects.py#L20`）：意外作为 `bandit-v2-multi.onnx` (~149 MB) 二进制 Release 宿主（非原论文作者仓库 `kwatcharasupat/bandit-v2`），虽有 SHA-256 锁定但存在供应链可用性及 CC BY-SA 4.0 许可耦合风险。
    2. `https://github.com/heygen-com/hyperframes`（已在知识库收录为 [heygen-com/hyperframes](./heygen-com__hyperframes.md)；见 `skills/rea-video/references/code-render.md#L9`, `remake-tools.md#L9`, `docs/en/workflow.md#L150`, `rea_video/plan.py#L34`）：项目官方首推的 HTML/CSS 代码渲染视频重建框架之一（与 Remotion 并列）。
    3. `https://github.com/derek-zhuolin/video-replicate-studio`（`rea_video/capabilities/models/{video,character,render-post}.yaml`）：在能力地图多个条目的实测定价/接入证据中被引用的外部视频复刻参考仓。
    4. `https://github.com/hypit-ai/hypit`（`README.md#L223`, `rea_video/capabilities/models/{video,analysis}.yaml`）：同类开源 Agent 视频复刻参照项目（提供 `HypiHub` 实测价格与参考模式案例）；另有创作灵感来源 `morluto/rea`（`README.md#L290`）以及 ONNX/能力地图中直接调用或索引的上游开源工具/模型仓（`TRvlvr/model_repo`、`k2-fsa/sherpa-onnx`、`opencv/opencv_zoo`、`DepthAnything/Video-Depth-Anything`、`IDEA-Research/DWPose`、`Wan-Video/Wan-Animate-2`、`ali-vilab/VACE`、`MeiGen-AI/InfiniteTalk`、`Tencent-Hunyuan/HunyuanVideo-Foley`、`hzwer/ECCV2022-RIFE`、`facebookresearch/{sam2,demucs}`、`PaddlePaddle/PaddleOCR` 等），以及商业赞助商桌面端 **ChatCut**（`chatcut.io`，`skills/rea-video/references/chatcut.md#L3`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **直接复用「数据化能力原语层 + 模型专属 Lint 预检」架构**：在做多模型 AI 媒体编排（视频/图像/TTS）时，将 `schema.json` + `primitives.yaml` + `routing.yaml` + `prompting.yaml` + `validate_capabilities.py` 直接迁作内部模型注册中心，用 `exclusive_inputs` 约束自动选择调用模式、用正/反正则在付费请求前拦截提示词踩坑，并自带 90 天过期门禁。
  2. **迁移「分组贝叶斯融合 + 单读者盲区门控 + `~` 认识论分层输出」**：任何需结合“轻量本地确定性信号（AST/容器/指标）+ 昂贵 VLM/LLM 读者”的诊断流水线，都可以复刻 `pipeline.py` 的 `_vlm_gate`（仅允许视觉读者在像素无法测量的轴线与大类内做决断，保留帧律/元数据一票否决权）和 `videomd.py` 带 token 估算的 L0–L4 Markdown 索引包。
  3. **独立引入音频双模型减法分离与无 librosa DSP 工具箱**：`stems.py` + `effects.py` + `audio.py` + `speakers.py` 这套纯 NumPy + SHA-256 校验 ONNX 运行时可脱离视频部分独立服务播客切分、口播 BGM 去噪或拟音卡点对齐，配合 `remake.py` 的 DTW 运动曲线时间规整（`warp_map()`）即可把定长 AI 片段精准对齐任意原生分镜。
- **关联 Pattern**：[video-reverse-engineering-and-videomd-layered-context](../patterns/video-reverse-engineering-and-videomd-layered-context.md)
