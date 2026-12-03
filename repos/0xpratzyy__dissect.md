---
title: "0xpratzyy/dissect"
date: 2026-11-30
repo: "0xpratzyy/dissect"
commit: "66993ef"
tags:
  - video-reverse-engineering
  - frame-accurate-timeline
  - optical-flow
  - faster-whisper
  - rebuild-verification
  - agent-skills
summary: "面向短视频与产品发布片的逐帧逆向拆解与重制评分管线：结合 FFmpeg/OpenCV 双通道镜头与运动测量、Apple Vision/Tesseract 字幕字高识别、Faster-Whisper/Parselmouth/Librosa 声学分析、矛盾自检组装器以及百分制重制验收器"
domain: "multimodal"
verdict: "逐帧视觉声学测量配百分制重制验收，视频逆向闭环扎实"
summary_en: "Video reverse-engineering toolkit with frame-exact CV/audio measurement, contradiction-checked blueprints, and 100-point rebuild scoring."
visibility: "public"
---

# 0xpratzyy/dissect

> 仓库地址：https://github.com/0xpratzyy/dissect · 审计版本：`0xpratzyy/dissect@66993ef` · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：`dissect`（v2.0.2，`timeline v2.1`）是一个将任意在线视频（YouTube、Shorts、TikTok、Instagram Reels、X、Vimeo 等）或本地视频逆向拆解为**逐帧级可复用蓝图（Blueprint Markdown + `timeline.json`）**，并对重建成片进行**百分制量化回测**的本地管线与 Claude Code / Agent Skill（源自作者维护的 3,000+ 产品发布片拆解库 `refs.video`）。
- **相比常规做法解决的关键痛点**：
  1. **告别多模态大模型「看视频瞎猜秒数」**：绝非纯 Prompt 技能——仓库内置约 6,760 行真实可运行的 Python 计算机视觉与音频信号处理代码，先把切点帧号、转场类型与帧长、镜头内部暗切/重构图、相机平摇/推拉/缓动曲线、屏幕字高（Cap Height）、CIELAB 调色板、逐词时间戳、基频语调与节拍点全部测成确定性 JSON 与预排版数据表（`measured.md`），再交由 LLM 只负责「看联系表解释为什么有效 + 写施工说明」。
  2. **阻断 LLM 文案篡改实测数字**：通过 `assemble.py` 将 `{{measured:KEY}}` 占位符原样替换为实测表格，并用正则 + 物理规则反向扫描 LLM 撰写的推断段落，自动揪出「把淡出帧写成静止保持」「编造不存在的硬切」「无稳定脉冲却承诺卡节拍格」等自相矛盾（`CONTRADICTION`）。
  3. **打通逆向后的「重制验收闭环」**：提供 `dissect.py check <render.mp4> --ref <folder>`，按切点、亮度曲线、运动能量、节奏、响度与画幅六维给重制视频打分（满分 100），并直接输出精确到渲染片自身帧号的修改指令（如 `Cut 2 lands 4 f late at f131; move it to f127`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python 3.9+（通过 PEP 723 内联脚本元数据由 `uv run` 自动拉起环境，`plugins/dissect/skills/dissect/scripts/dissect.py#L2-L10`）、FFmpeg / FFprobe、`yt-dlp`（含 `curl-cffi` 浏览器指纹模拟回退）、NumPy、Pillow、OpenCV（`opencv-python-headless`）、`faster-whisper`、`praat-parselmouth`（语音基频追踪）、`librosa` / `scipy` / `soundfile`、macOS 原生 `pyobjc-framework-Vision` / `Quartz`（非 macOS 回退 `tesseract` CLI）。
- **关键目录树与职责划分**（全仓 15 个文件，共 7,744 行）：
  - `plugins/dissect/skills/dissect/scripts/dissect.py`（1,307 行）：CLI 总入口与 v1 粗粒度测量（多级 `yt-dlp` 下载降级、粗切点与帧块变化检测、语音转写、Praat 基频语调、平台互动率与 YouTube 热力峰值提取、联系表渲染及子命令路由）。
  - `plugins/dissect/skills/dissect/scripts/timeline.py`（2,512 行）：v2.1 逐帧精测引擎（Pass A 全帧率灰度光流/锐度/焦点/暗切扫描、Pass B 4fps 色彩/CIELAB/OCR 扫描、6 类转场分类器、相机与局部元素运动分离、抽帧律 `cadence` 检测、Librosa 音乐节拍与音效 Cue 表）。
  - `plugins/dissect/skills/dissect/scripts/plates.py`（1,359 行）：`Film` 数据模型与 `measured.md` 渲染器，将 `timeline.json` 格式化为不可篡改的实测 Markdown 区块。
  - `plugins/dissect/skills/dissect/scripts/assemble.py`（430 行）：蓝图组装器、15s/30s/60s 自适应时长重算表与「散文 vs 实测值」矛盾静态检查器。
  - `plugins/dissect/skills/dissect/scripts/check.py`（1,005 行）：重制渲染片百分制对比评分与帧级修正建议生成器。
  - `plugins/dissect/skills/dissect/scripts/doctor.py`（149 行）：纯标准库跨平台依赖探针与 `--warmup` 预安装器。
  - `plugins/dissect/skills/dissect/SKILL.md`、`assets/blueprint-template.md`、`references/` 与 `evals/evals.json`：7 步 Agent 执行规程、15 板块（Plates）蓝图模板、视听术语基准表及 4 组端到端评测断言集。

## 核心实现源码级剖析（附文件路径与行号）

1. **多级渐进式下载降级与防越权 Cookie 边界（`plugins/dissect/skills/dissect/scripts/dissect.py#L141-L213`）**：
   - `ytdlp_runners()`（`dissect.py#L141-L161`）按 `$DISSECT_YTDLP` → 系统 `PATH` 中的 `yt-dlp` → 当前 Python `yt_dlp` 模块 → `uvx --from "yt-dlp[default,curl-cffi]@latest" yt-dlp` 四级顺序构造候选执行器，自动绕开本地旧版 `yt-dlp` 失效问题。
   - `download()`（`dissect.py#L184-L212`）固定请求短边 ≤720p 的 MP4（`-S res:720,ext:mp4:m4a`）以兼顾画质分析与拉流速度；当遭遇 `403|impersonat|cloudflare|blocked` 时自动追加 `--impersonate chrome` 重试（`#L196,#L209-L210`）。
   - 若命中 `LOGIN` 正则（登录墙/限流/年龄限制，`#L76-L77,#L212`），脚本绝不私自读取浏览器凭据，而是以退出码 `3` 返回 JSON 修复提示（`#L1115-L1122`），配合 `SKILL.md#L43` 强制 Agent 先征得用户明确授权才传 `--cookies-from-browser`；同时 `fix_counts()`（`#L801-L807`）专门修复了 TikTok 播放量超 21.4 亿时 32 位有符号整数溢出为负数的平台 Bug。

2. **双阶段切点探测 + 双遍流式逐帧测量管线（`dissect.py#L279-L374`、`timeline.py#L277-L560`、`#L2204-L2512`）**：
   - **v1 初筛（FFmpeg `scene` + 10fps 位移对齐互补）**：先由 `scene_pass()`（`dissect.py#L279-L296`）在 192px 缩略流上跑 `lavfi.scene_score`；再由 `change_pass()` + `picture_changes()`（`#L320-L373`）在 96×96 灰度流上计算 0.1s（`near`）与 0.5s（`far`）块变化率，并对全画幅突变点做 `aligned_similarity()`（±8px 网格平移归一化互相关 NCC，`#L312-L317`）——平移后高相关的归为摇镜/抖动（`unsure`），平移仍不相关的补录为漏检硬切（如瞬间放大 punch-in），前后静止而 0.5s 跨度跳变的归为镜头内图文弹出（`steps`）。
   - **v2.1 Pass A 全帧率几何与暗切扫描（`timeline.py#L277-L402`）**：通过 `subprocess.Popen` 流式读取长边 480px（`AN_LONG = 480`）的原生帧率灰度帧，配合定长环形队列（`ringw`/`ringb`，延迟 `DLY = 10` 帧回看前后 `WC` 帧邻域，`#L292-L361`）在常驻内存极低的前提下同步完成：① 镜头边界峰值对齐与转场窗口缓存；② 亮度/对比度归一化后的镜头内隐藏变化（`classify_change()`：`dip_to_dark`、`flash`、SIFT/仿射跳变 `reframe`、暗场硬切 `cut`，`#L743-L840`）；③ 7×12 网格 Sobel/Laplacian 焦点热图与 `focus_pulls()` 跟焦检测（`#L243-L274,#L891-L971`）；④ 动画抽帧律 `cadence_of()`（同时统计全局均值差与 98 分位局部差中的静止帧占比 `hold_share`，区分一拍一 `ones`、一拍二 `twos` 与一拍三 `threes`，`#L1379-L1420`）。
   - **v2.1 Pass B 4fps 原生色彩与增量去重 OCR（`timeline.py#L407-L559`）**：每 `B_STEP = 0.25s` 抽一帧 RGB，计算 Rec.709 均值/95 分位亮度曲线、CIELAB `k=5` 聚类主色板与高饱和度强调色（`chroma >= 25`）；macOS 下通过 PyObjC 直接调用 `VNRecognizeTextRequest`（`VNRequestTextRecognitionLevelAccurate`）获取倾斜文本框四点坐标 `quad` 并按实测拟合公式换算 1080p 大写字高 `cap_h_px_1080`（`#L43-L45,#L469-L495`）；且在送入 OCR 前先对比 128×72 分块灰度差（`< 0.012` 直接复用上一次识别结果，`#L546-L552`），显著削减静态字幕段的 OCR 耗时。

3. **相机全局运动 vs 画面局部元素运动的雙层 RANSAC 解耦（`timeline.py#L125-L180`、`#L591-L740`、`#L1199-L1376`）**：
   - `similarity_step()`（`timeline.py#L125-L180`）提取 Shi-Tomasi 角点后执行正反向金字塔 Lucas-Kanade 光流校验（前向-反向误差 `fb < 1.0` px，`#L132-L138`），先用 `cv2.estimateAffinePartial2D(..., cv2.RANSAC)` 拟合主运动层（平移百分比 `dx/dy`、对数缩放 `ls`、旋转角 `rot`），随后对至少占 10% 且不少于 8 个点的**外点（outliers）二次运行 RANSAC** 提取第二运动层 `layer2`（`#L166-L176`）。
   - `motion_for()`（`timeline.py#L1199-L1324`）据此判断：若中位静止点占比 `med_still >= 0.3` 或运动包围盒覆盖率 `med_cover < 0.2`（`#L1260-L1262`），自动将该镜头判定为**固定机位下的局部元素运动（`element_motion`）**而非相机推拉，每 0.5s 输出元素包围盒轨迹 `element_track()` 并做分段位移求和/缩放连乘自校验（`#L1316-L1321`），再由 `ease_of()`（`#L1348-L1376`）将归一化速度包络归类为 `linear`、`ease_in`、`ease_out`、`ease_in_out` 或 `irregular`。
   - 镜头边界处由 `analyse_boundary()`（`timeline.py#L591-L740`）按严格优先级判别 `fade_from_black`（亮度谷值宽度）、`whip`（单侧或双侧各向异性模糊 + 相位相关快速平移 `phase_shift`）、`flash`/`fade_from_white`、`dissolve`（线性混合因子 `alpha` 单调且残差 `< 0.45`）、`wipe`（行列二值归属阶跃度 `> 0.8`）与 `zoom`（连续同号对数缩放流），并把前后共 14 帧绘成带高亮框的 `transitions-*.jpg` 供视觉复核（`#L2113-L2197`）。

4. **声学特征解耦 + 蓝图防幻觉组装器 + 重制百分制回测器（`dissect.py#L545-L786`、`assemble.py#L130-L420`、`check.py#L530-L960`）**：
   - **人声与配乐分离度测量**：FFmpeg 解码 16kHz 单声道波形后，`faster-whisper` 提取词级时间戳并过滤 `no_speech_prob > 0.6` 且 `avg_logprob < -1.0` 的音乐幻觉段（`dissect.py#L560-L569`）；`pitch_stats()` 用四分位距 `IQR / 1.349` 免疫八度跳变计算基频表现力与句尾升降调（`#L629-L653`）；`emphasis_words()` 结合局部邻域响度 Z-score 与音高 Z-score 定位重音词（`#L656-L687`）；`sound_bed()` 测量停顿间隙底噪与谱平坦度（区分乐音铺底 vs 环境底噪，`#L690-L730`）；`timeline.py` 的 `analyse_audio()`（`#L1706-L2064`）进一步做 HPSS 谐波/打击乐分离、自相关节拍置信度评估、Krumhansl-Kessler 调性匹配及切点音效冲击（Whoosh/Hit/Riser）打标。
   - **防幻觉组装与跨时长重排（`assemble.py`）**：`assemble()`（`#L319-L420`）强制校验 1–15 号板块完整性与品牌槽位（禁止硬编码原片 `#HEX` 色值，强制使用 `{{PRODUCT}}`/`{{BRAND_BG}}` 等槽位，`check_recipe()` `#L130-L158`）；`contradictions()`（`#L203-L266`）正则抓取草稿中的帧号与秒数断言（忽略含 `not/never/avoid` 的否定句），拦截「在实测淡出帧之后仍声称画面保持」「虚构淡出时间」「虚构切点或把多切点片称为一镜到底」三类高频幻觉；`length_table()`（`#L58-L127`）依据 `plan.json` 中每个镜头的 `fixed | scales | optional` 标记，自动计算 15s / 30s / 60s 改编版的逐镜帧数（拉伸上限 `MAXK = 1.6`，超出部分提示新增叙事节拍而非硬拖定格）。
   - **百分制重制验收（`check.py`）**：`check_render()`（`#L905-L959`）支持等长直比与跨时长按比例缩放双模式，按权重计算总分：**切点匹配 35 分**（`match_cuts` + `cuts_check` `#L606-L691`，硬切精确匹配给全分，未检出硬切但存在局部亮度/运动跳变的模糊转场给部分分 `SEEN_CREDIT`，字幕跳变触发的伪切点自动归入 `absorbed` 免罚分）、**亮度曲线 20 分**（Pearson 波形相关度 + 对数均值比，`#L710-L763`）、**运动起伏 15 分**（Spearman 秩相关 + 过静/过乱镜头标记，`#L766-L817`）、**剪辑节奏 10 分**（镜头数与中位镜长比，`#L694-L707`）、**平台响度 10 分**（针对 YouTube/X/TikTok/Web 目标 LUFS 与 `−1 dBTP` 真峰值生成现成 `ffmpeg loudnorm` 修复命令，`#L820-L857`）与 **交付规格 10 分**（画幅比、短边 ≥1080p、帧率及 `ones/twos` 抽帧律匹配提示，`#L860-L897`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **「机器测准数字，模型只做归因与施工方案」的职责切分**：用 `{{measured:KEY}}` 占位回填 + `contradictions()` 反向静态审计，彻底消除了多模态 Agent 复述时间戳时的抄写漂移与数字幻觉。
  - **四类分层视觉联系表（Hook / Shots / Transitions / Timeline）**：特别是围绕每个切点截取连续 14 帧并描边标记切点帧的 `transitions-*.jpg`，让不支持原生高帧率视频输入的视觉模型也能看清甩镜模糊、遮罩擦除与叠化细节。
  - **面向创作者版权与隐私的克制护栏**：原视频分析完默认删除（仅保留数 MB 联系表与 JSON）、评论抓取主动剥离用户名与 Handle（`dissect.py#L227-L229`）、Cookie 必须二次询问授权、蓝图严格限制原台词引用长度并强制剥离原片配色/字体/音乐（只学「光影对比与叙事骨架」，不抄品牌皮肤）。
- **局限、隐含假设与潜在坑点**：
  - **单次运行重度依赖 CPU/模型体积**：首次运行需由 `uv` 拉取约 600MB 科学计算依赖并下载 140MB–1.5GB Whisper 模型；40 秒短片在笔记本 CPU 上测量约需 3 分钟，且 `SKILL.md#L136` 明确要求多视频必须串行执行以免爆核。
  - **启发式视觉分类存在物理歧义**：正如 `references/field-guide.md#L122-L124` 所坦承，3D 物体迎面扑向静止相机会在二维光流中呈现与相机推镜（`zoom`）同构的发散场；甩镜（`whip`）与快速缩放转场的自动区分准确率约 80%，低置信度边界仍依赖 Agent 阅读 14 帧转场条人工裁决。
  - **跨平台 OCR 精度落差**：macOS 下借力系统级 `Vision` 框架可拿倾斜四边形与较准字高（中位误差约 8%–11%，`timeline.py#L2479-L2480`），而 Linux/Windows 回退 `tesseract --psm 11` 仅支持正立矩形框且易漏检艺术花字。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **自动化视频成片质检（如 Remotion / HyperFrames / 代码渲染视频管线）**：`check.py` 仅依赖 `numpy` 与 `ffmpeg/ffprobe`（`check.py#L8`），可直接抽离为通用「参考样片 vs 代码渲染成片」回归评分器，把主观审片转化为帧级切点偏差、亮度相关度、运动秩相关与 LUFS 真峰值门禁。
  2. **双层 RANSAC 相机/前景运动解耦器**：`timeline.py#L125-L180` 的 `similarity_step` 仅约 55 行 OpenCV 代码即可在无深度模型的情况下稳健分离「全画幅运镜」与「静止背景上的 UI/人物局部动画」，非常适合短视频分镜自动标注。
  3. **实测锁死 + 矛盾扫描的混合文档编译器**：`assemble.py` 的「确定性脚本产出实测块 → 模板单次占位注入 → 正则核查自然语言段落中的数值矛盾」模式，可直接迁移到财报分析、性能压测报告与逆向工程归档管线。
