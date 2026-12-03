---
title: "browser-use/video-use"
date: 2026-11-26
repo: "browser-use/video-use"
commit: "43cfc56"
tags:
  - video-editing
  - agent-skill
  - ffmpeg
  - speech-to-text
  - edl
summary: "面向编码 Agent 的对话式视频剪辑 Skill 与 Python/FFmpeg 工具集，采用音频优先词级索引、按需抽帧核验与分段提取无损拼接管线。"
domain: "multimodal"
verdict: "语音词级索引先定位再抽帧，FFmpeg 分段无损拼接剪辑"
summary_en: "Conversational video-editing agent skill using audio-first word indexing, on-demand frame verification, and lossless FFmpeg segment assembly."
visibility: "public"
---

# browser-use/video-use

> 仓库地址：https://github.com/browser-use/video-use · 审计版本：`browser-use/video-use@43cfc56` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Claude Code / Codex 等编码 Agent 的「对话式智能视频剪辑 Skill + 轻量化 Python 辅助工具包」（`pyproject.toml#L2-L5`, `SKILL.md#L1-L16`），支持口播、教程、混剪、访谈等无预设剪辑。注意：该仓库**并非自带独立 LLM Agent SDK 循环的 Python 框架**，而是通过 `SKILL.md` 编排宿主编码 Agent 及其子 Agent 来驱动底层 Python CLI 与 FFmpeg。
- **相比常规做法解决的关键痛点**：
  1. **长视频多模态 Token 爆炸**：拒绝传统按固定帧率全片喂视觉模型或预建繁重镜头/情绪索引树的做法，改为先做词级语音转录再压缩为短语级 Markdown 视图，视觉仅在决策争议点按需下钻。
  2. **AI 自动粗剪的静默故障（Silent Failures）**：用 12 条强约束 `Hard Rules`（`SKILL.md#L18-L35`）与确定性脚本彻底规避字幕被 Overlay 遮挡、分段拼接音画爆音/错位、HDR 视频过曝、多次重编码画质劣化及多源帧率混剪失败等常见坑。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：
  - Python `>=3.10`，极简依赖 `requests`、`librosa`、`matplotlib`、`pillow`、`numpy`（`pyproject.toml#L6-L13`），可选 `manim`（`pyproject.toml#L16`）；外部强依赖 `ffmpeg` / `ffprobe` 与 ElevenLabs Scribe API（`ELEVENLABS_API_KEY`），动效按需调用 HyperFrames / Remotion / Manim / PIL（`SKILL.md#L58-L70`, `#L205-L218`）。
- **关键目录树与职责划分**：
  - `SKILL.md`：宿主 Agent 的核心工作流编排规范、12 条生产级硬性约束、Sub-agent Prompt 模板、EDL JSON 契约与反模式清单。
  - `helpers/transcribe.py` & `helpers/transcribe_batch.py`：音频提取、静音预检与 ElevenLabs Scribe 并行词级转录缓存。
  - `helpers/pack_transcripts.py`：将海量原始 Scribe JSON 压缩为短语级 `takes_packed.md`。
  - `helpers/timeline_view.py`：按需局部视觉下钻工具（拼接电影胶片条 + RMS 音频包络波形 + 词级刻度与静音阴影）。
  - `helpers/grade.py`：基于 `signalstats` 的有界自动调色分析器与 FFmpeg 滤镜预设。
  - `helpers/render.py`：EDL 驱动的 5 阶段确定性 FFmpeg 渲染器（分段提取、无损拼接、字幕生成、PTS 对齐叠层、两遍响度归一化）。
  - `skills/manim-video/`：内嵌的 Manim 科普动画子 Skill 与参考手册。
  - `tests/test_render_*.py`：覆盖字幕切块/时间轴偏移、分数帧率规范化及旋转矩阵竖屏检测的单元测试。

## 核心实现源码级剖析（附文件路径与行号）

1. **宿主 Agent 驱动的剪辑闭环与子 Agent 分工**（`SKILL.md#L83-L105`, `#L127-L164`, `#L257-L270`）：
   - 主循环由宿主 Agent 严格按 `Inventory → Pre-scan → Converse → Propose strategy (等待用户确认) → Execute → Preview → Self-eval (最多 3 轮) → Iterate + persist (写入 <videos_dir>/edit/project.md)` 执行。
   - **多角色子 Agent 并行**：使用宿主 `Agent` 工具派发：① 独立 `editor sub-agent` 消费 `takes_packed.md` 输出结构化 EDL JSON（`SKILL.md#L131-L164`）；② 多个完全并行且只写各自 `animations/slot_<id>/render.mp4` 的动效子 Agent（`SKILL.md#L257-L270`）；③ 发布前派发一名 `critic sub-agent` 对成片和 `ebur128` 响度指标挑刺（`SKILL.md#L99-L103`）。

2. **音频优先的多模态摄取与词级索引管线**：
   - **静音防呆与多音轨转录**（`helpers/transcribe.py#L52-L189`, `helpers/transcribe_batch.py#L74-L122`）：用 `ffmpeg -map 0:a:{audio_track} -vn -ac 1 -ar 16000 -c:a pcm_s16le` 提取单声道 WAV，分块计算 `peak_dbfs`（`transcribe.py#L62-L72`），若低于 `-60.0 dBFS` 直接阻断上传并提示切换 `--audio-track`（防 OBS 游戏/麦音轨选错白花 API 费用，`transcribe.py#L163-L173`）。调用 ElevenLabs `scribe_v1` 开启 `diarize=true`、`tag_audio_events=true` 与 `timestamps_granularity=word`（`transcribe.py#L90-L99`），结果按 `<video_stem>.json`（或 `.trackN.json`）不可变缓存，`transcribe_batch.py` 默认用 4 线程 `ThreadPoolExecutor` 并发。
   - **Token 十倍压缩**：`pack_transcripts.py`（`helpers/pack_transcripts.py#L38-L162`）遍历 `words` 流中的 `word`、`spacing` 和 `audio_event`，仅在静音间隙 `>= 0.5s` 或说话人切换时断句，输出 `[002.52-005.36] S0 ...` 格式的 `takes_packed.md`，以约 1/10 的 Token 保留精确词边界（`SKILL.md#L118-L125`）。
   - **按需局部视觉下钻**（`helpers/timeline_view.py#L37-L330`）：禁止全片扫描，仅在重拍歧义或边界核验时对 `[start, end]` 提取 `N` 张 320px 缩略图，与 16kHz PCM 窗口 RMS 波形、词中心刻度线及 `>= 400ms` 蓝色静音阴影区合成为一张诊断 PNG。

3. **EDL 结构与 5 阶段确定性 FFmpeg 渲染管线**（`SKILL.md#L288-L305`, `helpers/render.py`, `helpers/grade.py`）：
   - **EDL 契约**：JSON 结构包含 `sources`（片段映射）、`ranges`（`{source, start, end, beat, quote, reason}`）、`grade`（`"auto"` / 预设名 / 原始滤镜字符串）、`overlays`（`{file, start_in_output, duration}`）与 `subtitles`。
   - **阶段 1 — 分段提取、HDR 映射、统一帧率与有界调色**（`helpers/render.py#L123-L379`, `helpers/grade.py#L78-L272`）：
     - `is_portrait_source`（`render.py#L149-L186`）读取 `stream_side_data=rotation` 判断四分之一圈旋转后的实际显示宽高比（刻意忽略不保证触发 FFmpeg 自动旋转的普通 `stream_tags=rotate`），决定缩放目标 `scale=-2:1920` 或 `1920:-2`。
     - `is_hdr_source`（`render.py#L123-L146`）检测 `smpte2084` (PQ) 与 `arib-std-b67` (HLG)，自动前置 `zscale+tonemap=hable` 链路将 HDR 转为 Rec.709 SDR，防止 8-bit 输出在社交媒体转码后过曝。
     - `probe_source_fps` + `parse_fps`（`render.py#L189-L242`）优先取 `avg_frame_rate` 兜底 `r_frame_rate`，用 `Fraction` 规范为合法 `AVRational`（限制分子分母 `<= 2^31-1`），并由 `extract_all_segments` 为整条 EDL 锁定单一输出帧率与 `48000Hz` AAC，满足后续无损拼接前提。
     - `auto_grade_for_clip`（`grade.py#L178-L272`）通过 `signalstats` 采样 10 帧并按 `YBITDEPTH` 归一化到 `0..1`，仅在曝光不足/画面发灰轴向上生成上下限锁死在 `±8%` 内的 `eq` 微调链，零色相偏移。
     - 每段强制注入前后 30ms 音频淡入淡出 `afade=t=in:st=0:d=0.03,afade=t=out:st={dur-0.03}:d=0.03`（`render.py#L284-L286`）消除切点爆音。
   - **阶段 2 — 无损拼接**（`concat_segments`, `render.py#L385-L401`）：写 `_concat.txt` 调用 `ffmpeg -f concat -safe 0 -c copy` 生成 `base.mp4`。
   - **阶段 3 — 输出时间轴 SRT 切块**（`build_master_srt` + `chunk_words`, `render.py#L433-L521`）：按 `output_time = word.start - segment_start + segment_offset` 重映射，结合停顿（`>=0.3s`）、标点与最小停留时间（`0.35s`）动态聚拢为 2–3 词大写块。
   - **阶段 4 — 叠层与字幕后置合成**（`build_final_composite`, `render.py#L633-L706`）：若无叠层与字幕则直接 `-c copy`；否则在一个 `filter_complex` 中对每个 Overlay 施加 `[idx:v]setpts=PTS-STARTPTS+{t}/TB` 对齐其第 0 帧与 `overlay=enable='between(t,start,end)'`，**最后一步**才挂载 `subtitles=...:force_style=...`（默认 `MarginV=90` 避开短视频底部 30% UI 遮挡区）。
   - **阶段 5 — 两遍响度归一化**（`apply_loudnorm_two_pass`, `render.py#L534-L628`）：`measure_loudness` 解析首遍 `loudnorm` JSON 输出后以 `-c:v copy` 执行线性二遍归一化至 `-14 LUFS / -1 dBTP / LRA 11`。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **用工程契约替代不可靠的启发式打分**：明确废弃“镜头重要度打分函数”和“多层元数据树”（`SKILL.md#L328-L329`），用 1/10 Token 的短语转录直接让 LLM 做语义决策，再以音频能量与帧条按需复核。
  - **把所有剪辑隐形踩坑固化进 Render 脚本**：如 `-60 dBFS` 静音拒传、`avg_frame_rate` 分数有界规范化、Display-Matrix 旋转判断、HDR `hable` 色调映射、30ms `afade`、Overlay `PTS-STARTPTS` 移位及字幕最终叠放。
- **局限、隐含假设与潜在坑点**：
  - **强绑定 ElevenLabs Scribe 云端 API**：`transcribe.py#L33` 硬编码调用 Scribe 并明确反对本地 CPU Whisper（`SKILL.md#L331`），离线或纯本地部署需自行替换 ASR 后端并保持 `words` JSON 契约。
  - **非零号音轨与自动生成字幕的路径错配缺陷**：`transcribe.py#L124-L125` 为 `--audio-track > 0` 生成 `<stem>.trackN.json`，但 `render.py#L487` 的 `build_master_srt` 仅硬编码查找 `transcripts_dir / f"{src_name}.json"`，多轨录屏未显式映射时会在成片阶段静默跳过字幕。
  - **硬规则与多遍编码的轻微折中**：存在 Overlay 或字幕时，`render.py` 会在 `extract_segment`（重编码统一帧率/分辨率/调色）与 `build_final_composite` 共计进行两次 `libx264` 编码（无叠层/字幕时仅一次），仅在拼接步实现了无损 `-c copy`。此外 `concat_segments` 写入单引号包裹的绝对路径（`render.py#L389`），若路径含单引号将触发 concat demuxer 解析错误。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. `helpers/pack_transcripts.py` + `helpers/timeline_view.py` 可直接作为任何多模态视频 Agent 的「低 Token 粗索引 + 按需高保真视觉钻取」标准前端摄取模组。
  2. `helpers/render.py` 中的 `is_portrait_source`、`TONEMAP_CHAIN`、`parse_fps`、`chunk_words` 与两遍 `loudnorm` 解析可直接拆出为独立视频后处理库。
  3. `SKILL.md` 的「Hard Rules + 反模式 + Self-Eval Critic Loop（限 3 轮）」写法是编写媒体制作类 Agent Skill 的高信噪比范本。
- **关联 Pattern**：[agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md) · automated-motion-and-loudness-qa
