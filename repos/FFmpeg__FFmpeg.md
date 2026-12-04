---
title: "FFmpeg/FFmpeg"
date: 2026-11-27
repo: "FFmpeg/FFmpeg"
commit: "64b26fd"
tags:
  - ffmpeg
  - video-qa
  - ebur128
  - loudnorm
  - mp4-faststart
  - minterpolate
  - xfade-acrossfade
  - atempo-wsola
  - swscale-lanczos
  - nvenc
  - tmix
  - motion-blur
summary: "多媒体编解码与滤镜引擎，在代码渲染与 AI 生成视频流水线中承担静帧卡顿检测（freezedetect）、EBU R128 真峰值（-2 dBTP）审计、两遍线性响度归一化（loudnorm）、MP4 索引前置（+faststart）、光流补帧慢放（minterpolate+atempo）、多段音画交叉转场（xfade+acrossfade）、4K→1080p Lanczos 超采样缩放、Colab L4 硬件管道编码（h264_nvenc），以及基于 tmix + scdet 的 120fps→60fps 180° 快门去鬼影运动模糊降帧。"
domain: "multimodal"
verdict: "音视频管线基石：覆盖响度审计、静帧检测与无鬼影运动模糊"
summary_en: "Core multimedia codec and filter engine powering EBU R128 loudness QA, freeze detection, Lanczos scaling, NVENC encoding, and tmix motion blur."
visibility: "public"
---

# FFmpeg/FFmpeg

> 仓库地址：https://github.com/FFmpeg/FFmpeg · 审计版本：`FFmpeg/FFmpeg@64b26fd`（含前序审计基线 `FFmpeg/FFmpeg@94cafa1`，经复核旧有行号锚点在 `64b26fd` 下 100% 一致） · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：工业级音视频解码、滤波、转码与封装基础设施，是所有 AI/代码驱动视频管线最终质检、混音标准化与平台分发封装的底层核心引擎。
- **相比常规做法解决的关键痛点**：
  1. **自动化捕捉黑屏/冻帧异常**：无需人工肉眼盯帧，通过逐平面归一化 SAD 状态机精确标记连续静止片段的起止时间与持续时长（`libavfilter/vf_freezedetect.c`）。
  2. **消除数模转换与有损压缩削波（Inter-Sample Peaks）**：通过 `192 kHz` 过采样计算真实峰值（dBTP）而非仅看采样点峰值（dBFS），为 AAC/Opus 等分发编码预留安全余量（`libavfilter/f_ebur128.c`）。
  3. **避免动态压限破坏母带动态范围**：两遍 `loudnorm` 在线性条件满足时施加纯恒定增益，否则自动回退至前瞻式真峰值限幅器与动态包络（`libavfilter/af_loudnorm.c`）。
  4. **实现 Web/移动端秒开流式播放**：单遍封装 MP4 默认把 `moov` 写在文件末尾，通过 `+faststart` 二次搬移 `mdat` 并重算 32/64 位块偏移表保证首帧秒开（`libavformat/movenc.c`）。
  5. **AI 视频无锯齿补帧慢放与神经插帧失败兜底**：针对过快的 AI 生成运镜，用 `setpts` 拉伸时间戳并结合 `minterpolate` 块匹配运动补偿生成中割帧，同时以 WSOLA 算法的 `atempo` 变速不变调拉长环境音（`libavfilter/vf_minterpolate.c` + `libavfilter/setpts.c` + `libavfilter/af_atempo.c`）。
  6. **多镜头音画交叉淡入淡出无缝拼接**：通过 `xfade` 显式对齐视频时间轴并通过 `acrossfade` 自动管理音频样本 FIFO 尾部交叠，无需 GUI 剪辑软件即可批量完成多镜转场（`libavfilter/vf_xfade.c` + `libavfilter/af_afade.c`）。
  7. **抗社交平台（X/Twitter）二压的 `4K → 1080p` 超采样缩放**：利用 `libswscale` 3 瓣 Lanczos Sinc 核配合高精度舍入与全色度插值，将 AI 4K 超分母版锐利折叠至 `1080p60` 分发版（`libswscale/utils.c`）。
  8. **云端 GPU（Colab L4）裸流管道硬件编码加速**：通过 `h264_nvenc` 直接承接 Python 超分/插帧子进程输出的原始像素管道并在无 GPU/旧驱动环境自动降级 `libx264`（`libavcodec/nvenc.c`）。
  9. **无引擎开销的 180° 快门自然运动模糊与硬切防鬼影**：以 `120fps` 离线超采样渲染后，用 `tmix=frames=2:weights="1 1"` 模拟 180° 快门时间混叠并配合精确奇偶抽帧降至 `60fps`，同时借助 `scdet` 跨切帧 `mafd` 检测避免跨镜头硬切产生 50/50 半透明鬼影（`libavfilter/vf_mix.c`、`libavfilter/vf_scdet.c`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：C（C11）+ 平台汇编加速（如 `libavfilter/x86/f_ebur128.asm`），真峰值过采样模块条件依赖内部重采样库 `libswresample`（`libavfilter/f_ebur128.c#L41`、`libavfilter/f_ebur128.c#L482-L506`）。
- **关键文件与职责划分**（基于 `FFmpeg/FFmpeg@64b26fd` 精准审计范围，兼容前序 `@94cafa1`）：
  - `fftools/ffmpeg.c`：CLI 转码主入口（`main` → `ffmpeg_parse_options` → `transcode` 调度循环 → `of_write_trailer` → `ffmpeg_cleanup`）。
  - `libavfilter/vf_freezedetect.c`：视频冻帧检测滤镜（`AVFILTER_FLAG_METADATA_ONLY`）。
  - `libavfilter/f_ebur128.c` 与 `libavfilter/ebur128.c`：EBU R128 响度计滤镜（含视频波形渲染与 `lavfi.r128.*` 元数据注入）及被 `loudnorm` 复用的底层 `FFEBUR128State` 库。
  - `libavfilter/af_loudnorm.c`：EBU R128 响度归一化滤镜（线性增益模式 / 动态包络 + 真峰值限幅器双模态）。
  - `libavformat/movenc.c`：MOV/MP4/ISMV 复用器及 `movflags +faststart` 二遍搬移实现。
  - `libavfilter/vf_minterpolate.c` 与 `libavfilter/motion_estimation.c`：块匹配运动估计（`EPZS`/`UMH`/`ESA`）与自适应重叠块运动补偿（`OBMC`/`AOBMC`）插帧滤镜。
  - `libavfilter/vf_xfade.c` 与 `libavfilter/af_afade.c`（含 `ff_af_acrossfade`）：双流视频显式 `offset` 转场滤镜与多流音频样本 FIFO 自动交叠交叉淡化滤镜。
  - `libavfilter/af_atempo.c` 与 `libavfilter/setpts.c`：基于频域互相关 WSOLA 的变速不变调音频滤镜与纯元数据时间戳缩放滤镜。
  - `libswscale/utils.c`、`libswscale/options.c`、`libswscale/format.c`、`libswscale/output.c`、`libswscale/x86/swscale.c`：3 瓣窗口化 Sinc（`SWS_LANCZOS`）核生成、高精度舍入（`SWS_ACCURATE_RND`）与全色度插值（`SWS_FULL_CHR_H_INT` / `SWS_FULL_CHR_H_INP`）。
  - `libavcodec/nvenc.c` 与 `libavcodec/nvenc_h264.c`：NVIDIA NVENC 硬件编码器会话生命周期、VBR/CQ 码率控制与 Host/CUDA 帧队列调度。
  - `libavfilter/vf_mix.c`：多路空间混合（`mix`）与单路时域滑动窗口混合（`tmix`）滤镜实现（含等权重运行和快路径 `FAST_TMIX_SLICE`）。
  - `libavfilter/vf_scdet.c`：场景硬切检测滤镜，复用 `ff_scene_sad_get_fn`（`libavfilter/scene_sad.h`）向帧元数据注入 `lavfi.scd.mafd`/`score`/`time`。
  - `libavfilter/f_select.c` 与 `libavfilter/vf_fps.c`：基于帧序号/表达式选帧（`select`）与基于 PTS 四舍五入恒定帧率重定时抽帧（`fps`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **冻帧检测状态机与归一化 SAD 阈值**（`libavfilter/vf_freezedetect.c#L34-L198`）：
   - 默认参数为 `noise = 0.001`（约 `-60 dB` 均幅差容限）与 `duration = 2000000` 微秒（2 秒）（`libavfilter/vf_freezedetect.c#L54-L60`）。
   - `is_frozen()` 遍历各有效图像平面，调用 `ff_scene_sad_get_fn(bitdepth)` 计算当前帧与 `reference_frame` 的绝对差和（SAD），并按总像素数与 `1ULL << bitdepth` 归一化得到 `mafd <= s->noise`（`libavfilter/vf_freezedetect.c#L119-L136`）。
   - `activate()` 维护 `s->reference_frame`、`s->frozen` 状态标志与 PTS 跨度（PTS 不连续或缺失时回退按帧率 `frame_rate` 推算，见 `libavfilter/vf_freezedetect.c#L163-L169`）：
     - 一旦 `duration >= s->duration` 且 `!s->frozen`，在当前帧元数据注入并打印 `lavfi.freezedetect.freeze_start`（值为 `reference_frame->pts`，即静止起始点而非超过 2s 后的当前点！）（`libavfilter/vf_freezedetect.c#L171-L173`）。
     - 当画面恢复变化（`!frozen`）：若之前已满足时长阈值，则补发 `lavfi.freezedetect.freeze_duration` 与 `lavfi.freezedetect.freeze_end`（`libavfilter/vf_freezedetect.c#L174-L178`），随后释放旧参考帧并克隆当前帧为新的 `reference_frame`（`libavfilter/vf_freezedetect.c#L182-L190`）。**注意**：若视频直至 EOF 仍处于冻结状态，该滤镜不会在 `uninit()` 中补发 `freeze_end`（`libavfilter/vf_freezedetect.c#L113-L117`）。

2. **EBU R128 测量与 `192 kHz` 过采样 `-2 dBTP` 真峰值**（`libavfilter/f_ebur128.c#L385-L833`、`libavfilter/ebur128.c#L106-L712`）：
   - **K 加权（K-weighting）级联双二阶滤波器**：`config_audio_input()` 与 `ebur128_init_filter()` 按当前采样率通过双线性变换将高频搁架预滤波（`f0 ≈ 1682 Hz`, `G ≈ +4.0 dB`）与 RLB 高通滤波（`f0 ≈ 38.14 Hz`）离散化为 IIR biquad 系数（`libavfilter/f_ebur128.c#L390-L418`、`libavfilter/ebur128.c#L106-L154`）。
   - **双窗口积分与双门限**：每 100ms（采样率/10）基于环形缓存更新一次 400ms Momentary（75% 重叠）与 3000ms Short-Term 能量（`libavfilter/f_ebur128.c#L740-L765`、`libavfilter/ebur128.c#L465-L491`）。综合响度 `I` 先用绝对门限 `ABS_THRES = -70 LUFS` 过滤静音块并写入精度 `0.01 LU`（`HIST_GRAIN = 100`）的定长直方图，再对保留块求平均功率减 `10 LU` 得到相对门限，二次累加相对门限以上直方图能量算出 `integrated_loudness`（`libavfilter/f_ebur128.c#L603-L624`、`libavfilter/f_ebur128.c#L769-L789`）；`LRA` 则在 3s 窗口直方图上用 `-20 LU` 相对门限取 10% 与 95% 分位差（`libavfilter/f_ebur128.c#L792-L833`、`libavfilter/ebur128.c#L632-L707`）。
   - **真峰值（True Peak, dBTP）实现机制**：当开启 `peak=true` 时，`config_audio_output()` 强制将输入按 `100ms` 切帧并初始化 `SwrContext` 将音频上采样至 **`192000 Hz`**（48 kHz 下 4 倍过采样）（`libavfilter/f_ebur128.c#L425-L426`、`libavfilter/f_ebur128.c#L483-L505`），在 `filter_frame()` 中用 `swr_convert` 生成过采样序列后调用 `find_peak()` 求最大绝对值并转换为 `20 * log10(peak)`（`libavfilter/f_ebur128.c#L691-L711`）。这能捕获相邻离散采样点之间重构后的波形过冲（inter-sample peaks），解释了为何仅卡 `-2 dBFS` 采样峰值在 AAC/MP3 编码或 DAC 重建时仍会削波失真，而设定 `-2 dBTP` 目标才真正安全。

3. **Two-Pass `loudnorm` 线性与动态模式切换机制**（`libavfilter/af_loudnorm.c#L106-L128`、`libavfilter/af_loudnorm.c#L450-L829`）：
   - 默认目标为 `I=-24.0`、`LRA=7.0`、`TP=-2.0`（`libavfilter/af_loudnorm.c#L106-L112`），`print_format=json` 在 `uninit()` 输出 `input_i`、`input_tp`、`input_lra`、`input_thresh`、`output_*`、`normalization_type` 与 `target_offset`（`libavfilter/af_loudnorm.c#L880-L926`）。
   - **线性模式（`LINEAR_MODE`）触发条件与静默回退**：在 `init()` 中，即便用户设置 `linear=1`，也必须同时满足全部 4 个实测参数非默认值（`measured_tp != 99 && measured_thresh != -70 && measured_lra != 0 && measured_i != 0`）**且**恒定增益偏移 `offset = target_i - measured_i` 满足 **`measured_tp + offset <= target_tp` 且 `measured_lra <= target_lra`** 才会进入 `LINEAR_MODE`（只做纯乘法增益 `dst[c] = src[c] * s->offset`，见 `libavfilter/af_loudnorm.c#L619-L630`、`libavfilter/af_loudnorm.c#L815-L826`）；任意一项不满足，**`loudnorm` 会静默退回 `FIRST_FRAME → INNER_FRAME → FINAL_FRAME` 动态模式**！
   - **动态模式与 192 kHz 采样率陷阱**：`query_formats()` 明确约定只要 `s->frame_type != LINEAR_MODE`，滤镜就会强制把输入/输出采样率同时锁定为 **`192000 Hz`**（`libavfilter/af_loudnorm.c#L739-L754`），以便内置的 210ms 前瞻式四状态真峰值限幅器（`OUT / ATTACK / SUSTAIN / RELEASE`，10ms 触发、100ms 释放）与 3s 高斯平滑动态包络精确抑峰（`libavfilter/af_loudnorm.c#L236-L413`、`libavfilter/af_loudnorm.c#L514-L573`）。此外，若音频总长不足 3000ms（`FIRST_FRAME` 阶段样本数不够 3s），滤镜也会在首帧直接降级为单遍线性增益计算（`libavfilter/af_loudnorm.c#L450-L465`）。因此工业管线在 Pass 2 必须显式指定 `-ar 48000` 防止动态回退后输出 192 kHz 超大音频流。

4. **`-movflags +faststart` 原子搬移与 `stco`/`co64` 位宽溢出重写**（`libavformat/movenc.c#L179-L224`、`libavformat/movenc.c#L8727-L8771`、`libavformat/movenc.c#L9440-L9744`、`fftools/ffmpeg.c#L901-L1072`）：
   - CLI 主循环在 `transcode(sch)` 结束调度器后，统一遍历输出文件调用 `of_write_trailer()`（`fftools/ffmpeg.c#L935-L941`、`fftools/ffmpeg.c#L1045-L1065`）。
   - 在 MP4 封装启动时，若启用 `FF_MOV_FLAG_FASTSTART`，`mov_write_header()` 在 `ftyp` 之后记录 `mov->reserved_header_pos` 并直接先写入 `mdat`（`libavformat/movenc.c#L9402-L9444`），它与 `hybrid_fragmented` 互斥报错（`libavformat/movenc.c#L8727-L8731`）。
   - 在收尾阶段 `mov_write_trailer()` 检查 `FF_MOV_FLAG_FASTSTART`（`libavformat/movenc.c#L9695-L9702`），调用 `shift_data()` → `compute_moov_size()`（`libavformat/movenc.c#L9536-L9589`）：
     1. 先用空缓冲试算当前 `moov` 大小 `moov_size`；
     2. 给每条轨道的 `track->data_offset += moov_size`；
     3. **关键边界保护**：再次调用 `get_moov_size()`，因为加上 `moov_size` 后文件末尾块偏移可能恰好跨越 `UINT32_MAX`（`4 GiB`），导致 `co64_required()` 由 0 变为 1、部分 `stco`（32 位块偏移）自动升级为 `co64`（64 位块偏移）进而使 `moov` 自身变大（`moov_size2 != moov_size`），此时源码再把差值 `moov_size2 - moov_size` 累加进 `data_offset`（`libavformat/movenc.c#L179-L224`、`libavformat/movenc.c#L9548-L9559`）；
     4. 调用 `ff_format_shift_data()` 将整个 `mdat` 整体向后搬移 `moov_size2` 字节，随后将重新计算偏移后的 `moov` 回写到 `reserved_header_pos`。
   - **与 Two-Pass `loudnorm` 的管线耦合**：Pass 1 分析必须输出到 `-f null -`（无容器封装开销），Pass 2 编码 MP4 落盘时启用 `-movflags +faststart`；若输出目标是不可 `seek` 的流式管道（`stdout`），`+faststart` 无法回写 `mdat` 大小与搬移数据，必须改用 `frag_keyframe+empty_moov`（对应 `FF_MOV_FLAG_EMPTY_MOOV`，见 `libavformat/movenc.c#L9492-L9500`）。

5. **`vf_minterpolate` 块匹配运动估计、`AOBMC` 重叠块补偿、`scd=fdiff` 切镜保护与瀑布/水雾撕裂机理**（`libavfilter/vf_minterpolate.c#L33-L1273`、`libavfilter/motion_estimation.c#L79-L434`）：
   - **默认参数与位深限制**：选项表（`libavfilter/vf_minterpolate.c#L204-L234`）默认 `fps=60`、`mi_mode=mci`（`MI_MODE_MCI=2`）、`mc_mode=obmc`（可选 `aobmc=1`）、`me_mode=bilat`（双边对称估计，可选 `bidir=0`）、`me=epzs`、`mb_size=16`（`[4, 16]` 经 `av_ceil_log2_c` 向上取 2 的幂，见 `#L345-L346`）、`search_param=32`、`vsbmc=0`、`scd=fdiff`、`scd_threshold=10.0`；`pix_fmts`（`#L238-L248`）仅支持 8-bit 平面 YUV/YUVA/GRAY 格式。
   - **块匹配运动估计（`EPZS` / `UMH` / `ESA`）与代价函数**（`vf_minterpolate.c#L276-L328`、`#L369-L373`、`#L420-L581`；`motion_estimation.c#L79-L96`、`#L334-L434`）：
     - `ME_MODE_BIDIR` 调用 `get_sad_ob()` 计算参考帧与当前帧在 `2*mb_size × 2*mb_size`（`[-mb_size/2, 3*mb_size/2)`）扩展窗内的单向 SAD（`#L303-L328`）；默认 `ME_MODE_BILAT` 在待插中间帧网格上对称采样前后帧 `(x + mv_x, y + mv_y)` 与 `(x - mv_x, y - mv_y)` 的双边绝对差 `get_sbad_ob()`（`#L276-L301`），两者的最终代价均叠加 `(|mv_x - pred_x| + |mv_y - pred_y|) * COST_PRED_SCALE`（`COST_PRED_SCALE = 64`，`#L49`、`#L300`、`#L327`）以鼓励运动向量空间连续。
     - 搜索算子差异：`ESA`（`motion_estimation.c#L79-L96`）在 `(2*search_param+1)^2` 窗内穷举；`EPZS`（`vf_minterpolate.c#L453-L515`、`motion_estimation.c#L334-L366`）组合两组时空候选预测器（`preds[0]`：`(0,0)`、左/上/右上邻块及中值 `mid_pred`、前帧同位块 MV；`preds[1]`：时间加速度外推 `2*mv_{t-1} - mv_{t-2}` 与前帧四邻域 MV）后接 4 点小菱形 `dia1` 局部收敛；`UMH`（`vf_minterpolate.c#L516-L555`、`motion_estimation.c#L375-L434`）依次执行空域中值预测 → 非对称十字搜索（水平至 `search_param`、垂直至 `search_param/2`）→ `5×5` 满网 → `16` 点 `hex4` 多六边形环（`d=1..search_param/4`）→ `hex2` 六边形 + `dia1` 菱形精搜。
   - **`OBMC` / `AOBMC` 重叠块补偿与 `vsbmc` 可变块切分**（`vf_minterpolate.c#L51-L125`、`#L583-L733`、`#L784-L817`、`#L847-L972`、`#L1013-L1075`）：
     - 滤镜预置 `32×32` 至 `4×4` 双线性升余弦窗 `obmc_linear32/16/8/4`（`#L51-L125`），`ADD_PIXELS` 宏（`#L847-L861`）为每个输出像素收集最多 `NB_PIXEL_MVS = 32` 个重叠块候选 MV 与权重（`#L43`），由 `set_frame_data()` 按时间插值系数 `alpha ∈ [0, ALPHA_MAX]`（`ALPHA_MAX = 1024`，`#L46`、`#L1086-L1095`）加权平均输出像素（`#L913-L972`）。
     - 启用 `mc_mode=aobmc` 时，`inject_frame()` 先计算每块非重叠 `block->sbad`（`#L784-L794`），随后 `bilateral_obmc()` 将当前块 MV 代入 8 邻块位置算出交叉失配代价 `sbads[9]`（`#L1028-L1036`），并以自适应衰减系数 `phi = av_clip(ALPHA_MAX * nb->sbad / sbad, 0, ALPHA_MAX)` 缩放边缘窗权重 `obmc_weight = obmc_weight * phi / ALPHA_MAX`（`#L1065-L1068`），抑制高误差邻块的错误运动向量跨界渗透；`vsbmc=1` 则先做 MV 聚类（`CLUSTER_THRESHOLD = 4`，`#L645-L733`）并在聚类边界递归四叉树切分（`var_size_bme`，子块代价 `< cost_old / 4` 时继续细分，`#L583-L643`）。
   - **切镜检测 `scd=fdiff`**（`vf_minterpolate.c#L823-L845`、`#L1102-L1107`、`#L1192`）：`detect_scene_change()` 对亮度平面计算归一化帧差 `mafd = sad * 100.0 / (h * w) / (1 << bitdepth)` 并取 `ret = av_clipf(FFMIN(mafd, fabs(mafd - prev_mafd)), 0, 100.0)`；当 `ret >= scd_threshold`（默认 `10.0`）时判定切镜，`interpolate()` 直接退回最近邻帧拷贝（`alpha > ALPHA_MAX / 2 ? frames[2] : frames[1]`，`#L1105`），避免硬切镜头出现双重曝光重影。
   - **单线程 CPU 瓶颈与瀑布/水雾块撕裂（Block Tearing）根源**：
     1. **无法多线程扩展**：`ff_vf_minterpolate`（`#L1264-L1273`）未声明 `AVFILTER_FLAG_SLICE_THREADS`（`flags = 0`），因为 `EPZS`/`UMH` 严格依赖左/上/右上宏块栅格顺序（`#L460-L470`、`#L578-L580`）；`config_input()` 为全画幅分配 `pixel_mvs`（128 B/px）+ `pixel_weights`（128 B/px）+ `pixel_refs`（36 B/px）共 **`292 Bytes/pixel`** 内存表（4K 单实例达 **2.42 GB**，`#L374-L376`），并在单核标量 C 循环中逐像素清零累加（`#L917-L971`、`#L1143-L1158`），4K 视频下比 Practical-RIFE 慢 1–2 个数量级，在 4K60 管线中仅适合作为 0.75× 720p 慢动作或 GPU 插帧失效后的保底回退方案。
     2. **瀑布/水雾撕裂四重机理**：① 刚性块平移与亮度恒定假设在飞溅水雾、半透明彩虹与非线性湍流上完全失效；② MV 精度锁定为整像素 `int16_t`（无半/四分之一亚像素插值，色度分量再直接整除 `1 << log2_chroma`，`#L139`、`#L853-L859`、`#L951-L952`）；③ `bilateral_me` 强制假设前后帧位移严格中心对称（`+mv` 与 `-mv`），浪花新生/消散区必产生大残差；④ 湍流区所有邻块自身的 `nb->sbad` 同样畸高，导致 `AOBMC` 的 `nb->sbad / sbad ≈ 1`（`phi → ALPHA_MAX`，`#L1066`）失去掩蔽效力，从而出现明显 `16×16`/`32×32` 网格状撕裂块。

6. **`vf_xfade` 显式 `offset` 时间轴与 `af_acrossfade` 样本 FIFO 自动交叠对比及累积 A/V 脱同步机理**（`libavfilter/vf_xfade.c#L92-L158`、`#L231-L233`、`#L2045-L2369`；`libavfilter/af_afade.c#L62-L164`、`#L285-L290`、`#L453-L825`）：
   - **`vf_xfade` 链路一致性约束与输入 0 锚定状态机**：
     - `config_output()`（`vf_xfade.c#L2045-L2112`）强制校验两路输入的**宽高完全一致**（`#L2056-L2063`）、**`time_base` 分子分母完全一致**（`#L2065-L2073`）、**恒定且完全相同的 `frame_rate`**（`#L2075-L2089`），任一不符直接报错 `AVERROR(EINVAL)`；但注意 `outlink->sample_aspect_ratio = inlink0->sample_aspect_ratio`（`#L2094`）**并未校验 `inlink1` 的 SAR**（若某段编码携带非 `1:1` SAR 且未前置 `setsar=1`，接续画面会被静默压扁/拉宽），且 `pix_fmts`（`#L141-L158`）仅包含非色度子采样格式（输入 `yuv420p` 时 FFmpeg 会隐式插入转换节点）。滤镜本身启用 `AVFILTER_FLAG_SLICE_THREADS`（`#L2226-L2227`、`#L2405`）支持帧内多线程并行。
     - `xfade_activate()`（`#L2272-L2369`）以首流首帧为基准锚定转场起始 PTS：`s->start_pts = s->pts + av_rescale_q(s->offset, AV_TIME_BASE_Q, in_a->time_base)`（`#L2294-L2296`）。转场前直通 `in_a`；进入转场窗口后同步拉取两流，按 `progress = av_clipf(1.f - (float)(s->pts - s->start_pts) / s->duration_pts, 0.f, 1.f)`（`#L2216`，从 `1 → 0` 线性递减配合 `mix(a, b, progress) = a * progress + b * (1 - progress)`，`#L280-L283`、`#L321`）计算过渡帧，并锁存 `inputs_offset_pts = s->pts - s->xf[1]->pts`（`#L2323-L2324`）；转场结束即向 `in_a` 发送 EOF 信号停止拉流，后续由 `forward_frame()` 对 `in_b` 全程加上 `inputs_offset_pts` 输出（`#L2252`、`#L2328-L2332`）。
     - **$N$ 段串联递推公式与越界静默硬切陷阱**：串联 $N$ 段视频（各段有效视频时长 $D_{v,i}$，单次转场时长 $d$）时，第 $k$ 个 `xfade`（$k = 1 \dots N-1$）接到的主输入流已被前 $k-1$ 次交叠缩短 $(k-1)d$，故第 $k$ 次转场偏移必须为：
       $$\text{offset}_k = \sum_{i=0}^{k-1} D_{v,i} - k \cdot d$$
       **源码级静默陷阱**：若 $\text{offset}_k$ 因误用容器总时长或浮点舍入而比 `in_a` 最后一帧 PTS 多出哪怕 1 帧，则 `in_a` 会在到达 `start_pts` 前先报 EOF（`ff_inlink_acknowledge_status(in_a, ...)`，`#L2354-L2360`），下一拍直接切入 `forward_frame(s, in_b, outlink)`（`#L2285-L2286`），**不报任何错误而静默退化为硬切**！
   - **`af_acrossfade` 样本 FIFO 自动交叠与等功率曲线**：
     - 与 `vf_xfade` 的双输入显式 `offset` 不同，`acrossfade`（`libavfilter/af_afade.c#L453-L825`）声明了 `AVFILTER_FLAG_DYNAMIC_INPUTS`（支持 `inputs=N` 多路直连，默认 `2`，`#L456-L457`、`#L761-L780`、`#L817`），完全不暴露 `offset` 参数；`config_output()` 将 `duration` 换算为精确样本数 `s->nb_samples = av_rescale(s->duration, outlink->sample_rate, AV_TIME_BASE)`（`#L285-L286`）。
     - `activate()`（`#L699-L759`）实时吐出 `in0` 超出 `s->nb_samples` 的前置样本（`queued_samples0 > s->nb_samples`，`#L719-L730`），在 `in0` 的链路 FIFO 末尾严格扣留最后 `nb_samples` 个样本**直至 `in0` 真正触发 EOF**（`ff_outlink_get_status(in0)`，`#L727-L737`）；待 `in1` 缓冲到 `needed_samples`（若后面仍有下一输入则预留 `2 * s->nb_samples` 防止下一段被截断，`#L743-L745`），调用 `pass_crossfade()`（`#L573-L637`）混合两段重叠区样本 `d[i] = s0[i] * gain0 + s1[i] * gain1`（`#L505-L515`）。
     - **曲线选择（`fade_gain`，`#L76-L164`）**：默认 `tri` 线性斜坡（`#L464-L491`）在两段互不相关的环境音（溪流/瀑布白噪）中点各乘 `0.5`，总功率叠加为 $0.5^2 + 0.5^2 = 0.5$（**-3 dB 能量塌陷**）；改为等功率四分之一正弦曲线 `c1=qsin:c2=qsin`（$\sin(\frac{\pi}{2}t)$，满足 $\cos^2 + \sin^2 = 1$，`#L84-L86`）或指数正弦 `esin`（`#L91-L92`）可消除转场音量凹陷。
   - **多段拼接累积 A/V 脱同步（Desync）根因**：AI 生成视频（如 Flow/Veo）或 AAC 封包边界（`1024 / 48000 = 21.33 ms` vs `24fps` 单帧 `41.67 ms`）常造成同片段音频流时长 $D_{a,i}$ 与视频流时长 $D_{v,i}$ 存在 `20–80 ms` 残差。`vf_xfade` 在预设的 $\text{offset}_k$（由 $D_{v,i}$ 决定）处切断前段视频，而 `acrossfade` 无视时间戳、死等前段音频物理 EOF（由 $D_{a,i}$ 决定）才切入下一段音频，导致第 $N$ 段末端产生 $\sum_{i=0}^{N-2}(D_{a,i} - D_{v,i})$ 的**累积音画错位**。唯一根治方案是在拼接前按统一时长 $T_i = \min(D_{v,i}, D_{a,i})$（或对齐到整数视频帧边界）对每段前置 `fps=24,trim=0:T_i,setpts=PTS-STARTPTS,setsar=1` 与 `aresample=48000,apad=whole_dur=T_i,atrim=0:T_i,asetpts=PTS-STARTPTS`。

7. **`af_atempo` WSOLA 频域互相关时域伸缩与 `setpts` 慢动作配对机制**（`libavfilter/af_atempo.c#L55-L1099`、`libavfilter/setpts.c#L194-L355`）：
   - **视频时间戳拉伸**：`libavfilter/setpts.c#L337-L354` 将 `setpts` 标记为 `AVFILTER_FLAG_METADATA_ONLY`，`filter_frame()`（`#L194-L235`）仅按表达式 `PTS/0.75`（多段建议 `(PTS-STARTPTS)/0.75`）重算帧 `pts` 而不增删像素帧，紧邻下游的 `minterpolate` 依据拉宽后的 PTS 跨度自动按 `out_pts` 均匀插入中割帧（`vf_minterpolate.c#L1197-L1208`）。
   - **音频 WSOLA 边界与环形缓冲约束**（`libavfilter/af_atempo.c`）：选项 `tempo` 在单个滤镜内限定 `[0.5, 100.0]`（`YAE_ATEMPO_MIN = 0.5`、`YAE_ATEMPO_MAX = 100.0`，`#L157-L169`），因环形缓冲区容量写死为 `ring = window * 3`（`#L312`），`yae_load_data()` 显式断言 `read_size <= atempo->ring || atempo->tempo > 2.0`（`#L445`）；`0.75×` 慢放可单级 `atempo=0.75` 完成，低于 `0.5×` 需级联（如 `atempo=0.5,atempo=0.5`）。受环形缓冲寻址限制，`sample_fmts`（`#L1007-L1014`）仅接受交织（packed）采样格式。
   - **rDFT 互相关波形对齐与 Hann 窗叠加**：`yae_reset()` 选定 2 的幂分片窗 `window = next_pow2(sample_rate / 24)`（`48 kHz` 下为 `2048` 样本 $\approx 42.7\text{ ms}$，`#L268-L278`）及等长 Hann 窗（`#L326-L330`）；输出步长恒定为半窗 `window / 2`（`#L598`），输入步长按 `fragment_step = tempo * (window / 2)` 推进（`0.75×` 时每次仅前移 `768` 样本，`#L588`）。`yae_apply()` 通过四态机（`YAE_LOAD_FRAGMENT → YAE_ADJUST_POSITION → YAE_RELOAD_FRAGMENT → YAE_OUTPUT_OVERLAP_ADD`，`#L77-L82`、`#L830-L888`）：① 以通道峰值绝对值最大准则降混单声道（`yae_downmix`，`#L368-L422`）并经 `av_tx_init(AV_TX_FLOAT_RDFT)` 做 `2*window` 点实数 FFT（`#L296-L304`、`#L841`）；② 在 `yae_xcorr_via_rdft()` 中算频域共轭积并逆变换得到互相关序列（`#L608-L626`）；③ `yae_align()` 在搜索窗 `[i0, i1)` 内结合理想位置累积漂移 `drift` 寻找最佳相位对齐点 `correction`（`#L634-L684`、`#L692-L726`），修正当前分片读取起点 `frag->position[0] -= correction` 并重载后做 Hann 窗重叠相加 `yae_overlap_add()`（`#L769-L816`）；④ `push_samples()` 与 `yae_flush()` 按真实输出样本计数重设 `pts`（`#L898-L985`、`#L1037-L1040`），确保环境水声/风声在 `0.75×` 慢放后音高不变且无缝对齐视频慢放时长。

8. **`libswscale` `SWS_LANCZOS` 3 瓣 Sinc 超采样下采样（`4K → 1080p` X 交付）与 `libavcodec/nvenc.c` Colab L4 管道硬编及回退**（`libswscale/utils.c#L208-L607`、`#L1325-L1455`、`libswscale/options.c#L45-L67`、`libswscale/format.c#L1404-L1418`、`libswscale/x86/swscale.c#L498-L526`；`libavcodec/nvenc.c#L53-L90`、`#L303-L394`、`#L638-L825`、`#L975-L1180`、`#L1854-L2212`、`libavcodec/nvenc_h264.c#L29-L119`）：
   - **`SWS_LANCZOS` 3 瓣核生成与 `4K → 1080p` 抗混叠超采样**：`options.c#L45,66` 与 `utils.c#L296-L297,379` 设定 `SWS_LANCZOS` 默认瓣数 `p = 3.0`（`sizeFactor = 6`），核函数为 $\operatorname{sinc}(\pi x)\operatorname{sinc}(\pi x / 3)$（$|x| \le 3$，`utils.c#L380-L383`）。在 `3840×2160 → 1920×1080`（`xInc > 1 << 16`，2× 缩小）下，支撑窗按缩放比自动展宽为 `filterSize = 1 + (sizeFactor * srcW + dstW - 1) / dstW = 13` 抽头（`#L307-L309`）并对核距离按 `d = d * dstW / srcW` 做低通展平（`#L326-L327`），且在定点系数归一化循环内采用一阶误差扩散（`error = v - intV * sum`，`#L588-L607`）保证每行总增益精确等于 1。相比直接上传 4K 让 X/Twitter 转码器做廉价重压缩，先以 Real-ESRGAN 推理出 4K 再用 Lanczos-3 下采样至 `1080p60`，可在压低码率/文件体积（约 425 MB → 142 MB）的同时保留最锐利的高频抗混叠边缘。
   - **`accurate_rnd` + `full_chroma_int`（及 RGB 管线必加的 `full_chroma_inp`）**：
     - `accurate_rnd`（`SWS_ACCURATE_RND`）：在传统 x86 路径（`libswscale/x86/swscale.c#L498-L526`）中禁用 `c->use_mmx_vfilter = 1` 的 16-bit 截断汇编通道（`yuv2yuvX_sse2/sse3/avx2`），强制走精确四舍五入；在新 `SwsOp` 管线（`libswscale/format.c#L1404-L1415`）无抖动模式下显式注入 `+1/2` 偏置 `AVRational64 {1, 2}`，避免大面积水天渐变出现 `-0.5 LSB` 偏暗与色阶断层。
     - `full_chroma_int`（`SWS_FULL_CHR_H_INT`）：阻止 `utils.c#L1423-L1424` 在目标为 RGB 时将内部水平色度降采样减半（`c->chrDstHSubSample = 1`），启用全水平色度插值（`libswscale/output.c#L3378-L3430`）。**额外发现的源码坑**：当上游输入是 `bgr24`/`rgb24` 并横向缩小至少 2×（如 4K RGB → 1080p YUV）时，若未显式加上 `full_chroma_inp`（`SWS_FULL_CHR_H_INP`），`utils.c#L1433-L1454` 会先丢弃一半输入水平像素（`c->chrSrcHSubSample = 1`）再算色度！因此从 Python `bgr24` 管道缩至 1080p 时应写全 `flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp`。
   - **`h264_nvenc` 在 Colab L4 上的管道硬件编码与回退逻辑**：
     - `ff_nvenc_encode_init()`（`nvenc.c#L2121-L2171`）动态加载 `libcuda.so.1` 与 `libnvidia-encode.so.1` 并校核驱动 API 版本（`#L303-L345`），枚举 `SM >= 3.0` 的 GPU（`NVENC_CAP = 0x30`，`#L49`、`#L638-L711`）并查验各项编码能力（`#L449-L636`）。使用 `-preset p5 -rc vbr -cq 18` 时，`nvenc_setup_rate_control()`（`#L1143-L1155`）将浮点 `cq` 转为 8.8 定点数写入 `targetQuality`/`targetQualityLSB` 并清零 `averageBitRate`（仅尊重 `maxrate`），`nvenc_recalc_surfaces()`（`#L975-L1016`）自动分配 `FFMAX(4, frameIntervalP * 4)`（若开 lookahead 则至少 `rc_lookahead + frameIntervalP + 5`）个输入/码流表面缓冲以充分喂饱 L4 的双路第 8 代 NVENC 流水线。
     - **管道像素格式与 BT.601 偏色陷阱**：`ff_nvenc_pix_fmts`（`nvenc.c#L53-L90`）支持 `yuv420p`、`nv12`、`bgr0`（`BGR32`）与 `cuda`，**不支持 24-bit 紧凑 `bgr24`**。喂入 `bgr24` 管道时 FFmpeg 会自动前置 `swscale` 转 `yuv420p`（`nvenc_copy_frame()` 在 `YUV420P` 下将 U/V 平面互换写入 `NV_ENC_BUFFER_FORMAT_YV12`，`#L1857-L1858`、`#L2204-L2205`）；若图省事改喂 `bgr0` 让 NVENC 硬件转 `yuv420`，`nvenc_setup_h264_config()`（`#L1169-L1173`）会**硬编码注入 `AVCOL_SPC_BT470BG`（BT.601）**，导致 4K 画面偏色！因此务必前置 `-vf "scale=out_color_matrix=bt709,format=yuv420p" -colorspace bt709`。
     - **自动回退判定**：无 GPU 时返回 `AVERROR_EXTERNAL`（`#L801`、`#L817`），宿主机驱动过旧不匹配当前 NVENC SDK 时返回 `AVERROR(ENOSYS)`（`#L333`）；Colab 启动前用 `ffmpeg -f lavfi -i nullsrc=s=256x256:d=0.1 -c:v h264_nvenc -f null -` 探测即可在毫秒级决定使用 `h264_nvenc` 或回退 `libx264`。

9. **时域模糊 `tmix` 滑动窗机制、120→60fps 抽帧配对与 `scdet` 硬切去鬼影（基于 `FFmpeg/FFmpeg@64b26fd`）**（`libavfilter/vf_mix.c#L85-L197,L362-L369,L480-L558`、`libavfilter/vf_scdet.c#L110-L222`、`libavfilter/f_select.c#L341-L470`、`libavfilter/vf_fps.c#L178-L325`）：
   - **`tmix` 环形窗初始化与归一化快路径**（`libavfilter/vf_mix.c#L85-L197,L362-L369,L528-L534`）：
     - `tmix_options` 默认 `frames=3`、`weights="1 1 1"`、`scale=0`、`planes=15`。`init()` 分配长度为 `s->nb_inputs` 的 `s->frames` 与 `s->weights` 数组后调用 `parse_weights()`：若全部权重相等（`s->fast == 1`）且 `scale == 0`，则自动取 `s->wfactor = 1 / weight_sum`，并走整数累加环形减法快路径 `FAST_TMIX_SLICE`（`config_output()` 预先为每平面分配 16/32 位整数运行和缓冲 `s->sum[p]`，且直接跳过 `framesync` 初始化，不改动 `outlink->frame_rate` 与 `outlink->time_base`）。
   - **1-in-1-out 滑动窗输出节拍与首帧克隆规则**（`libavfilter/vf_mix.c#L480-L526`）：
     - `tmix` **不是降帧滤镜**，每输入 1 帧必定立刻输出 1 帧！在 `tmix_filter_frame()` 中，遇到第 0 帧 `F0`（`s->nb_frames == 0`）时将其写入 `s->frames[0]`，并用 `av_frame_clone()` 将 `F0` 填满整个缓冲至 `nb_inputs` 槽位；后续第 `k >= 1` 帧到来时释放最旧帧 `frames[0]`、`memmove` 左移并把新帧写入末槽 `frames[nb_inputs - 1]`，然后直接取**窗口内最新输入帧**的 PTS（`out->pts = s->frames[s->nb_frames - 1]->pts`）完成混合并立即调用 `ff_filter_frame()` 下发。
     - 因此对 `120fps` 源 `F0, F1, F2, F3, F4, ...` 执行 `tmix=frames=2:weights="1 1"`，下游收到的仍然是 `120fps` 帧流：`n=0` 为 `(F0+F0)/2 = F0`（无模糊重复首帧），`n=1` 为 `(F0+F1)/2`，`n=2` 为 `(F1+F2)/2`，`n=3` 为 `(F2+F3)/2`，`n=4` 为 `(F3+F4)/2`。
   - **120→60fps 180° 快门配对抽帧的奇偶陷阱**（`libavfilter/f_select.c#L354,L387-L396,L466-L469`、`libavfilter/vf_fps.c#L109-L114,L200-L253,L301-L324`）：
     - `select` 滤镜中 `n`（`VAR_N = inl->frame_count_out - 1`）从 `0` 开始计入到达 `select` 的每帧（`f_select.c#L354`）：
       - 若错用 `select='not(mod(n\,2))'`（选偶数 `n=0,2,4,...`），则取到的是 `F0`（第 0 帧零模糊）、`(F1+F2)/2`、`(F3+F4)/2`，第 0 帧没有运动模糊且相邻快门窗口错位；且 `select` 不会改写链路帧率元数据（需串联 `setpts=N/(60*TB)` 与输出 `-r 60`）。
       - 若用 **`select='mod(n\,2)',setpts=N/(60*TB)`**（选奇数 `n=1,3,5,...`），才精确对应互不重叠的 2 帧快门配对 `(F0+F1)/2`、`(F2+F3)/2`、`(F4+F5)/2`（首帧起即具备完整的 180° 快门积分模糊；奇数总帧数时丢弃末尾孤立帧）。
     - 若改用 **`fps=60`**：`vf_fps.c` 将 `outlink->time_base` 设为 `1/60`，并在 `read_frame()` 中按 `round=near`（`AV_ROUND_NEAR_INF`，即 `.5` 向远离零方向舍入到下一整数）重缩放 `in_pts`。对于 `120fps` 的 `0, 0.5, 1.0, 1.5, 2.0`（换算为 `1/60 s` 单位），`F1@0.5` 被舍入成 `1` 与 `F2@1.0` 碰撞，触发 `write_frame()` 的 `s->frames[1]->pts <= s->next_pts` 丢弃逻辑从而**丢弃 `F1` 保留 `F2`**——即默认 `fps=60` 等价于 `select='not(mod(n\,2))'`（首帧为纯 `F0`）；唯有显式写 `fps=60:round=down` 才会使 `F1@0.5 -> 0` 压过 `F0@0` 而保留奇数索引帧 `(F0+F1)/2, (F2+F3)/2`。
   - **`scdet` 硬切检测原理与跨切帧 50/50 鬼影消除方案**（`libavfilter/vf_scdet.c#L53-L59,L110-L222`、`libavfilter/scene_sad.h#L29-L53`）：
     - `scdet` 在 `config_input()` 中通过与 `vf_freezedetect.c` 相同的 `ff_scene_sad_get_fn(s->bitdepth)` 获取平台 SIMD SAD 函数（Planar YUV 仅测亮度 Y 平面，`s->nb_planes = 1`）。`get_scene_score()` 计算归一化均幅差 `mafd = (double)sad * 100. / count / (1ULL << s->bitdepth)`（注意量纲为 `[0, 100]` 百分比，不同于 `freezedetect` 的 `[0, 1]` 与 `select` 内部 `scene` 的 8-bit 基准归一化），并取 **`score = av_clipf(FFMIN(mafd, fabs(mafd - s->prev_mafd)), 0, 100.)`**，再用 `diff` 抑制连续高速摇镜误报。`activate()` 每帧注入 `lavfi.scd.mafd` 与 `lavfi.scd.score`，当 `score >= threshold`（默认 `10.0`）时注入 `lavfi.scd.time`（`vf_scdet.c#L196-L207`）。
     - **硬切鬼影成因与生产消除配方**：当分镜 A 在 `120fps` 帧 $F_{2m}$ 结束、分镜 B 从 $F_{2m+1}$ 硬切开始时，`tmix` 在 `n=2m+1` 处算出 $0.5 F_{2m} + 0.5 F_{2m+1}$ 并在经 `select='mod(n\,2)'` 输出的第 $m$ 帧中产生 50/50 双重曝光鬼影。生产管线采用“Pass 1 `scdet` 探切 + Pass 2 双流干净帧替换（严守 `60fps` 音画网格）或按镜头切段重置 `tmix` 缓冲”：
       1. **Pass 1（120fps 切点探针）**：`ffprobe -v error -f lavfi -i "movie=raw_120fps.mp4,scdet=t=10" -show_entries frame=pts_time -show_entries frame_tags=lavfi.scd.score,lavfi.scd.mafd,lavfi.scd.time -of json > cuts.json`，收集全部带 `lavfi.scd.time` 的 120fps 帧号 $c$。
       2. **Pass 2（双流零鬼影替换，保持严格 `1/60s` 音画同步）**：仅当 $c \bmod 2 == 1$ 时（切点落在 `(F_{2m}, F_{2m+1})` 对内部；若 $c$ 为偶数则切点恰好落在 60fps 对边界上天然无鬼影），在 60fps 输出序号 $m = \lfloor c/2 \rfloor$ 处用未混叠的纯净帧流替换 `tmix` 输出：
          ```bash
          ffmpeg -i raw_120fps.mp4 -filter_complex \
            "[0:v]split=2[raw][mixsrc]; \
             [mixsrc]tmix=frames=2:weights='1 1',select='mod(n\,2)',setpts=N/(60*TB)[blur]; \
             [raw]select='mod(n\,2)',setpts=N/(60*TB)[clean]; \
             [blur][clean]overlay=0:0:enable='eq(n\,120)+eq(n\,345)'[v]" \
            -map "[v]" -r 60 -c:v libx264 -pix_fmt yuv420p out_60fps.mp4
          ```
          （若项目允许重新对齐起止点而非严卡原始 120fps 奇偶相位，亦可按每个连续镜头区间 `[s_i, e_i)` 用 `trim=start_frame=...:end_frame=...,setpts=PTS-STARTPTS,tmix=frames=2:weights='1 1',select='mod(n\,2)'` + `concat` 独立处理，从而在物理上彻底重置每个镜头起始处的 `tmix` 环形 `frames` 缓冲。）

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **`compute_moov_size()` 的两轮试算防自指溢出**：移动 `moov` 会改变 `mdat` 偏移，偏移增大又可能把 32 位 `stco` 撑爆升级为 64 位 `co64` 从而再次拉长 `moov`；通过两轮探测并修正 `moov_size2 - moov_size`，完美消除 4GB 临界点偏移错位。
  - **直方图定长离散化**：`f_ebur128.c` 用固定 `8001` 个 `0.01 LU` 桶替代无界浮点能量数组，使超长视频响度/LRA 审计维持 $O(1)$ 空间复杂度。
  - **`af_atempo` 的频域共轭积 WSOLA + `swscale` 误差扩散定点数归一化**：`atempo` 用 `AV_TX_FLOAT_RDFT` 替代时域 $O(W^2)$ 搜索实现实时平滑对齐；`initFilter` 通过 `error = v - intV * sum` 保证 Lanczos 定点核直流增益无漂移。
  - **等权重 `tmix` 的 $O(1)$ 滑动窗口运行和**：`vf_mix.c` 对 `weights` 相等且默认归一化的时域模糊自动启用 `FAST_TMIX_SLICE`，通过逐平面运行和缓存加尾减头免除 $O(\text{frames})$ 重复乘加（`libavfilter/vf_mix.c#L160-L197`）。
- **局限、隐含假设与潜在坑点**：
  - **`loudnorm` 的 192 kHz 隐形升频与静默降级**：Pass 2 若未调大 `LRA`（如默认 `7.0` 而人声/音乐 `measured_lra=9.0`）或目标余量不够（`measured_tp + offset > target_tp`），滤镜静默切回动态模式且把采样率悄悄变成 **192 kHz**，若后级不加 `-ar 48000` 会让 AAC 编码器报错或文件体积暴涨。
  - **`af_loudnorm.c` 与 `f_ebur128.c` 内部实现了两套独立 EBU R128 测量**：`af_loudnorm.c` 使用 `ebur128.c` 并仅启用 `FF_EBUR128_MODE_SAMPLE_PEAK`（由于动态模式在 192 kHz 下运行，4× 过采样后 sample peak 已近似 true peak，见 `libavfilter/af_loudnorm.c#L762-L767`）；**注意**在 Pass 1 若输入为 48 kHz、`loudnorm` 因 `linear=1` 且未填 `measured_*` 参数而运行于动态模式时，它内部已自动把输入重采样到 192 kHz，这正是它无需额外 `SwrContext` 就能测出 `input_tp`（dBTP）的原因——但在 Pass 2 纯 `LINEAR_MODE` 下若音频短于 3s 退回即时估算，测的只是原生采样率 `sample_peak`。
  - **`vf_freezedetect` 结尾冻结丢失结束事件**：视频末尾一直卡死直到 EOF 时只会打 `freeze_start` 而没有 `freeze_end`/`freeze_duration`，自动化 QA 脚本必须用总时长自行闭合最后一个未关闭的冻结区间。
  - **`+faststart` 的双重磁盘 I/O 与不可流式输出限制**：超大视频在收尾阶段重搬运整个 `mdat` 会翻倍写入耗时，且目标文件必须可随机寻址（seekable）。
  - **`vf_minterpolate` 单核 2.42 GB/4K 内存开销与瀑布撕裂**：无切片多线程、固定 `292 B/px` 堆缓存与整像素双边块匹配导致 4K60 CPU 跑不动且对瀑布水雾易出块状伪影，应仅作 720p 慢动作或神经插帧失效回退方案。
  - **`vf_xfade` vs `acrossfade` 的多段累积 A/V 漂移、越界硬切与未检 SAR**：两段未前置统一 `fps`、`setsar=1` 与等长 `trim/apad/atrim` 时，视频微短会致 `xfade` 越界静默硬切，音视频微差会按片段数线性放大脱同步。
  - **`nvenc` `BGR32` 硬编码 BT.601 与 `swscale` RGB 半采样陷阱**：喂入 `bgr0` 给 `h264_nvenc` 会强打 `BT470BG`；RGB 2× 缩小转 YUV 未加 `full_chroma_inp` 会横向丢弃半数色度采样。
  - **`tmix` 1-in-1-out、首帧重复与默认 `fps=60` 奇偶错位坑**：`tmix` 本身不会降低帧率；若下游用默认 `fps=60`（`round=near`）或 `select='not(mod(n\,2))'` 降帧，会恰好保留未被模糊的第 0 帧 `F0` 并丢弃 `(F0, F1)` 对，且无法感知镜头硬切，必在奇数切点产生 50/50 鬼影帧。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **代码渲染视频自动 QA + 两遍稳健混音标准流水线**：
     - 质检：`ffmpeg -i out.mp4 -vf "freezedetect=n=-60dB:d=1.5" -af "ebur128=peak=true:framelog=quiet" -f null -`（抓取 `freeze_start`/`freeze_end` 并确认真峰值 `<= -2.0 dBTP`、同时人工补齐尾部未闭合冻帧区间）。
     - 响度标准化 Pass 1：`ffmpeg -i in.wav -af "loudnorm=I=-16:TP=-2:LRA=11:print_format=json" -f null -`。
     - 响度标准化 Pass 2 + Web 封装：`ffmpeg -i video.mp4 -i in.wav -af "loudnorm=I=-16:TP=-2:LRA=11:measured_I=...:measured_TP=...:measured_LRA=...:measured_thresh=...:offset=...:linear=true" -ar 48000 -c:v copy -c:a aac -movflags +faststart final.mp4`（务必保留 `-ar 48000` 并通过 `normalization_type` 校验是否真的命中 `linear`）。
  2. **大体积原子化重写偏移校准模式**：任何在二进制文件头部追加元数据区并整体后移负载的格式工具，均可复用 `compute_moov_size()` 的两轮收敛重算策略处理指针位宽跨界问题。
  3. **多镜头音画严丝合缝拼接 + 光流慢放标准化图谱**（零 GUI 剪辑替代模板）：
     - 先用 `ffprobe` 取每段真实音/视频时长交集 `T_i = min(D_v, D_a)`（对齐到 `1/24` 秒整数帧并保留 ≥1 帧安全裕量），对需 `0.75×` 慢放的镜头前置视频 `setpts=(PTS-STARTPTS)/0.75,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bilat:me=epzs:scd=fdiff:scd_threshold=10` 与音频 `atempo=0.75`；
     - 所有片段统一施加 `fps=24,scale=1280:720,setsar=1,trim=0:T_i,setpts=PTS-STARTPTS` 与 `aresample=48000,apad=whole_dur=T_i,atrim=0:T_i,asetpts=PTS-STARTPTS` 后，按 `offset_k = sum(T_0..T_{k-1}) - k * 0.70` 串联 `xfade=transition=fade:duration=0.70:offset=...` 与等功率 `acrossfade=d=0.70:c1=qsin:c2=qsin`，首尾再接 `fade`/`afade`（0.6s 淡入 / 1.5s 淡出）。
  4. **Colab L4 管道编码探测 + `4K → 1080p60` X 平台超采样分发**：
     - 探测 `ffmpeg -v error -f lavfi -i nullsrc=s=256x256:d=0.1 -frames:v 1 -c:v h264_nvenc -f null -`：成功则走 `-c:v h264_nvenc -preset p5 -rc vbr -cq 18 -maxrate 60M -bufsize 120M`（前置 `-vf "scale=out_color_matrix=bt709,format=yuv420p" -colorspace bt709`），失败则降级 `-c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p`；
     - 4K 母版导出 X 交付版：`ffmpeg -i master_4k60.mp4 -vf "scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp" -c:v h264_nvenc -preset p5 -rc vbr -cq 18 -c:a aac -b:a 192k -movflags +faststart x_1080p60.mp4`。
  5. **120fps → 60fps 180° 快门去鬼影降帧管线**：先用 `scdet=t=10` 导出 120fps 镜头切点索引，再以 `tmix=frames=2:weights='1 1',select='mod(n\,2)',setpts=N/(60*TB)` 配对采样（或配合 `overlay=enable='...'` 在奇数切点自动切回未混叠的纯净帧），即可零渲染引擎开销获得物理正确的 180° 快门动态模糊且 100% 杜绝转场鬼影。
- **关联 Pattern**：automated-motion-and-loudness-qa · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [low-cost-ai-video-assembly-and-cloud-4k60-mastering](../patterns/low-cost-ai-video-assembly-and-cloud-4k60-mastering.md) · godot-procedural-world-and-gpu-simulation
