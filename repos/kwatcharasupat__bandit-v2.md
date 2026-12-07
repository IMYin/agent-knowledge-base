---
title: "kwatcharasupat/bandit-v2"
date: 2026-11-30
repo: "kwatcharasupat/bandit-v2"
commit: "d5563d9"
tags:
  - audio-source-separation
  - cinematic-audio
  - band-split-rnn
  - pytorch
  - onnx
  - licensing
summary: "多语种电影级三轨音频分离模型 BandIt v2（arXiv:2407.07275）官方 PyTorch/Lightning 实现，采用 64 频段对数音阶（Musical）重叠频带切分 + 交错时频 BiGRU/BiLSTM（SeqBand）+ 复数软掩码实现 speech/music/sfx 三轨分离；代码 Apache-2.0 而 Zenodo 权重为 CC BY-SA 4.0（ShareAlike），下游 rea-video 通过社区导出约 149 MB ONNX 在 CPU 无 PyTorch 运行。"
domain: "multimodal"
verdict: "64频段拆三轨音频，留心权重CC BY-SA传染"
summary_en: "BandIt v2 3-stem (speech/music/sfx) audio separator using 64-band musical split and SeqBand RNNs; Apache-2.0 code but CC BY-SA 4.0 weights."
visibility: "public"
---

# kwatcharasupat/bandit-v2

> 仓库地址：https://github.com/kwatcharasupat/bandit-v2 · 审计版本：`kwatcharasupat/bandit-v2@d5563d9` · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：论文 *"Remastering Divide and Remaster: A Cinematic Audio Source Separation Dataset with Multilingual Support"*（Watcharasupat, Wu & Orife, arXiv:2407.07275，`README.md#L13`）的官方重实现仓库，面向电影/视频混音的 **48 kHz 三轨源分离（`speech` 对话 / `music` 配乐 / `sfx` 音效）** 研究与下游多媒体分析。
- **相比常规做法解决的关键痛点**：
  1. **传统二分离（人声 vs 伴奏）导致音效污染**：如 UVR MDX-Net 等音乐二分离模型会把拟音与过渡音效（whoosh/impact/click）混入人声或配乐轨中；BandIt v2 在 Divide and Remaster（DnR v2/v3 多语种数据集）上直接联合分离 **speech / music / sfx** 三轨，使上游可独立提取 `effects.wav` 做瞬态检测（`JuneYaooo/rea-video` 实测混音仅检出 1/12 音效，剥离至 BandIt v2 音效轨后检出率提升至 8/12，`rea_video/effects.py#L4-L5`）。
  2. **高采样率全频带计算开销**：48 kHz 音频有 1,025 个 STFT 频点，直接对全频谱做序列建模代价高；采用 **64 个对数音阶频带（Musical Bandsplit）** 压缩频域维度至 64 组固定嵌入后，再用轻量双向 RNN 交替扫频与扫时。

## 代码 vs 模型权重的双许可证边界（必读合规点）

> `JuneYaooo/rea-video`（`README.md#L292`、`rea_video/effects.py#L6`）明确标注了权重采用 **CC BY-SA 4.0**。经逐文件核验本仓库与 Zenodo 官方发布页（`https://zenodo.org/records/12701995`），其**代码与权重采用严格分离的许可证**：

| 资产 | 来源位置 | 许可证 | 关键约束与工程影响 |
|---|---|---|---|
| **训练/推理代码** | 本仓库 `LICENSE`（`LICENSE#L1-L201`） | **Apache License 2.0** | 商业友好，可自由修改与集成；`README.md#L1-L7` 另附**非强制性**倡议，呼吁商业受益方自愿向音乐非营利组织捐款。 |
| **预训练模型权重**（7 个多语/单语 `.ckpt`） | Zenodo `records/12701995`（`README.md#L15`，API 实测 `license.id == "cc-by-sa-4.0"`） | **CC BY-SA 4.0**（署名-相同方式共享） | **具有 ShareAlike 传染性**：Zenodo 上 7 个文件（`checkpoint-{fra,fao,eng,cmn,deu,spa,multi}.ckpt`，单个 `446,680,129` 字节 / ~426 MB）以及基于它们转换/微调的衍生模型（如 `rea-video` 使用的 `bandit-v2-multi.onnx`），分发或衍生模型发布时必须保留署名并继续以相同 CC BY-SA 4.0 协议共享权重。 |

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python + PyTorch `2.0.0+cu118`、`torchaudio==2.0.1`、`pytorch_lightning>=2.3.0`、`torchmetrics`、`hydra-core`、`ray[default,data,train]==2.11.0`、`librosa`、`asteroid`、`pedalboard`、`ffmpeg-python`（`requirements.in#L1-L32`）。
- **关键目录树与职责划分**：
  - `src/models/bandit/`：`bandit.py`（主模型 `BaseBandit` / `Bandit`）、`bandsplit.py`（`NormFC` 与 `BandSplitModule`）、`tfmodel.py`（`SeqBandModellingModule` 与 `ResidualRNN`）、`maskestim.py`（`OverlappingMaskEstimationModule` 与 `NormMLP`）、`utils.py`（多种频带切分器，含 `musical_filterbank`）。
  - `src/losses/l1snr.py`：`L1SNR` 时域+复数谱联合信噪比损失函数。
  - `src/system/`：`system.py`（Lightning 训练/评估闭环）、`inference_handler.py`（632 行分块与实验性流式重叠相加推理引擎）。
  - `src/data/datasets/dnr/`：`dataset.py`（Divide and Remaster v2/v3 60s 音轨随机/定长分块读取，支持 `npy_memmap`）。
  - `configs/` & `expt/`：Hydra 试验与模型配置，核心多语种推理配置见 `configs/models/bandit-mus64.yaml`、`expt/v3-48k-smad-multi-v2b-w.yaml`、`configs/inference/chunked-tensor.yaml`。

## 核心实现源码级剖析（附文件路径与行号）

1. **STFT 前端与 64 频段 Musical Bandsplit**（`src/models/bandit/bandit.py#L79-L150`、`src/models/bandit/bandsplit.py#L15-L116`、`src/models/bandit/utils.py#L325-L370`、`configs/models/bandit-mus64.yaml#L1-L27`）：
   - `bandit-mus64.yaml` 锁定生产模型超参：`in_channels: 1`（单声道）、`fs: 48000`（`expt/v3-48k-smad-multi-v2b-w.yaml#L13`）、`n_fft: 2048`、`win_length: 2048`、`hop_length: 512`、`hann_window`、`center: true`、`pad_mode: "reflect"`、`normalized: true`、`power: null`（返回 1,025 频点复数谱）。
   - `musical_filterbank`（`utils.py#L325-L356`）将 `[f_min, f_max]` 按 **MIDI 音高刻度等距划分 `n_bands=64` 个半倍频程重叠带**（每带上下界 `hz_pts / 2^(n_octaves/64)` 到 `hz_pts * 2^(n_octaves/64)`），并在 `PerceptualBandsplitSpecification`（`#L254-L274`）预先归一化跨频带重叠权重 `freq_weights`。
   - `BandSplitModule`（`bandsplit.py#L54-L116`）切出每个子带复数张量 `[fstart, fend)`，经 `torch.view_as_real` 展平后送入各自独立的 `NormFC`（`LayerNorm -> Linear(bw*2, emb_dim=128)`，内部用 `checkpoint_sequential` 省显存），将 `(batch, 1, 1025, T)` 统一编码为 `(batch, 64, T, 128)`。

2. **交错时频序列建模 `SeqBandModellingModule`**（`src/models/bandit/tfmodel.py#L15-L145`、`configs/models/bandit-mus64.yaml#L8-L12`）：
   - 注意类默认值是 `n_sqm_modules=12, rnn_type="LSTM"`（`bandit.py#L215-L219`），而实际多语种模型 **`bandit-mus64.yaml#L8-L12` 配置为 `n_sqm_modules=8` 与 `rnn_type="GRU"`**（`emb_dim=128`, `rnn_dim=256`, `bidirectional=True`）。
   - 核心由 `2 * 8 = 16` 个 `ResidualRNN`（`LayerNorm -> BiGRU(128->256*2) -> Linear(512->128) + residual`）与 `Transpose(1, 2)` 交替串联（支持 `parallel_mode`），用 `batch * n_uncrossed` batch trick 交替沿时间轴 `n_time` 与频带轴 `n_bands` 做双向全局建模，并通过 `checkpoint_sequential` 分段重计算梯度。

3. **多轨重叠复数掩码估计与 L1SNR 联合损失**（`src/models/bandit/maskestim.py#L45-L238`、`src/models/bandit/bandit.py#L281-L331`、`src/losses/l1snr.py#L52-L113`）：
   - `Bandit.instantiate_mask_estim` 为每个 stem（`speech`, `music`, `sfx`）创建独立的 `OverlappingMaskEstimationModule`；内部每个频带由 `NormMLP`（`LayerNorm -> Linear(128, 512) -> Tanh -> Linear(512, bw*4) -> GLU`）输出复数掩码，乘以预存重叠权重 `freq_weights/{i}` 后累加重建完整 `(batch, 1, 1025, T)` 复数掩码（`maskestim.py#L228-L238`），最后直接与原混合谱复数相乘（`x * m`）并用 `InverseSpectrogram` 还原波形。
   - 训练采用 `L1SNR`（`configs/losses/l1snr.yaml#L1-L84`），对 3 个 stem 分别同时计算**时域波形**与**复数谱（实部+虚部）**的 L1-SNR，且专门针对训练切片中全 NaN/静音 stem 做了 `~nan_filter` 掩蔽防护（`l1snr.py#L83-L90`）。

4. **PyTorch 分块重叠相加推理 vs 下游 ONNX CPU 运行时生态**（`src/system/inference_handler.py#L130-L273`、`inference.py#L18-L65`、`JuneYaooo/rea-video/rea_video/effects.py#L19-L108`）：
   - 原仓 `StandardTensorChunkedInferenceHandler` 按 `chunk_size_seconds=8.0`、`hop_size_seconds=1.0`、`inference_batch_size=10`（`configs/inference/chunked-tensor.yaml`）反射填充 `2 * overlap_samples` 后用 `F.unfold` 切片、批量前向、再乘 Hann 窗经 `F.fold` 重叠相加（另有未接主入口的流式环形缓存雏形 `BaseStreamingChunkedInferenceHandler`，`#L308-L400`）。
   - **ONNX 导出缺口与实际占用**：本仓库**没有内置任何 ONNX 导出脚本**，且 `inference.py#L39,44` 硬编码 `.to("cuda")`，原版 `.ckpt` 体积高达 ~426 MB 且强绑定旧版 CUDA/PyTorch/Ray 栈。因此 `JuneYaooo/rea-video` 实际在 `rea_video/effects.py` 中直接拉取第三方社区基于相同权重转换的 **`bandit-v2-multi.onnx`**（`~149 MB`，SHA-256 校验，来自 `xuankhanh/MediaDownloader` release），并用 **30 行纯 NumPy 实现等价的 `48 kHz / N_FFT=2048 / HOP=512 / reflect / normalized` STFT/iSTFT 与 8s 块/4s 步长 Hann 交叉淡入淡出**（`effects.py#L48-L84`），从而彻底剥离 PyTorch 依赖，在 `onnxruntime` CPU 上以约 `1.5×` 音频实时时长完成三轨推理。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **64-band Musical Bandsplit + 权重融合掩码**：按乐理半音阶非均匀切分频谱并允许频带边界重叠融合，大幅减轻频带接缝伪影，同时保持低维度（64 带）供双向 RNN 高效序列建模。
  - **纯推理核心可干净剥离 STFT/iSTFT 走 ONNX CPU**：由于网络核心仅吃 `(1, F, T, 2)` 复数频谱并输出 `(1, 3, F, T, 2)` 复数掩码，上游用 NumPy 重写前后端即可把 426 MB CUDA 研究仓库压缩成 149 MB 跨平台 CPU 推理组件。
  - **L1SNR 静音防呆**：`l1snr.py#L83-L90` 对空轨自动屏蔽梯度，适配多轨影视素材里常见“某一段无对话或无音效”的稀疏场景。
- **局限、隐含假设与潜在坑点**：
  - **原生推理代码耦合 CUDA 且缺 ONNX 导出器**：直接跑 `inference.py` 会因硬编码 `.to("cuda")` 在 Mac/纯 CPU 环境报错；`torch.compile(..., disable=True)` 与硬编码数据路径 `/fsx_vfx/...` 明显带有原研究集群痕迹。
  - **仅支持单声道 48 kHz（`in_channels: 1`）**：`bandit-mus64.yaml` 模型输入为单声道，无法保留立体声声像空间信息（因此 `rea-video` 仍需用立体声 `UVR MDX-Net` 先拆人声/配乐，只用 BandIt v2 抽取 `effects.wav` 再做局部能量门控相减，`stems.py#L159-L197`）。
  - **瞬态泄露与 CC BY-SA 4.0 传染风险**：实测短促敲击/键盘声仍可能漏进 `vocals` 轨，且权重为 CC BY-SA 4.0 协议，闭源商业分发或再训练衍生权重时需审慎合规。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - **参考视频音效/BGM 解耦诊断**：在我们的 HTML-to-Video 渲染管线、`ganzhi-video-script-writing` 与参考片拆解中，可直接复用 `rea-video` 对 BandIt v2 的 **“NumPy STFT + ~149 MB ONNX CPU + 8s/4s 窗重叠”** 轻量包装模式，把参考片里的拟音/冲击声从人声与配乐中剥出，定位准确的 `cues.json` 拟音卡点并做后检（注意核查 CC BY-SA 4.0 仅用于内部分析工具不打包商用分发）。
  - **模型架构迁移**：`MusicalBandsplitSpecification` + `OverlappingMaskEstimationModule` 是音频频域压缩建模的通用积木，可复用至语音降噪或特定乐器抽取任务。
- **关联 Pattern**：[video-reverse-engineering-and-videomd-layered-context](../patterns/video-reverse-engineering-and-videomd-layered-context.md)
