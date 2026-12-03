---
title: "xinntao/Real-ESRGAN"
date: 2026-11-27
repo: "xinntao/Real-ESRGAN"
commit: "a4abfb2"
tags:
  - super-resolution
  - video-restoration
  - pytorch
  - ffmpeg
  - degradation-modeling
  - dni-interpolation
  - colab-l4
  - 4k-upscaling
summary: "基于纯合成二阶退化管线的图像与视频盲超分仓库，提供重型 RRDBNet 与面向视频的轻量 SRVGGNetCompact（realesr-animevideov3 / realesr-general-x4v3），支持 DNI 连续去噪强度权重插值、720p→4K（outscale=3）GPU 前置下采样优化、现代 PyTorch 2.x/torchvision 零 Fork 兼容垫片与 FFmpeg h264_nvenc 管道多卡分片推理。"
domain: "multimodal"
verdict: "二阶退化盲超分模型，支持DNI去噪插值与显卡分片"
summary_en: "Blind image/video super-resolution using 2nd-order synthetic degradation, DNI weight interpolation, GPU pre-downscale, and h264_nvenc sharding."
visibility: "public"
---

# xinntao/Real-ESRGAN

> 仓库地址：https://github.com/xinntao/Real-ESRGAN · 审计版本：`xinntao/Real-ESRGAN@a4abfb2` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向真实世界低画质图像与动漫/实拍视频的盲超分辨率（Blind Super-Resolution）训练与推理框架，兼顾高精度静态图修复与高吞吐逐帧视频放大。
- **相比常规做法解决的关键痛点**：
  1. **真实场景退化失配**：传统单次双三次下采样（Bicubic）训练出的超分模型无法处理真实网络视频中混合的多次缩放、各向异性模糊、相机噪声、振铃（Ringing/Overshoot）与多轮 JPEG 压缩伪影；Real-ESRGAN 以纯合成「二阶退化管线」+「2D Sinc 滤波器」逼近复杂真实退化。
  2. **重型残差网络无法实时跑视频**：将 23 层残差密集块 `RRDBNet` 精简为无高分辨率卷积的紧凑 VGG 风格网络 `SRVGGNetCompact`（`realesr-animevideov3`），并支持多 GPU 切分与 FFmpeg 裸流管道直写。
  3. **实拍自然风光（岩壁/瀑布/水雾）去噪与细节保留的连续折中及任意倍率（`720p → 4K` `3×`）超分**：通过双权重 `realesr-general-x4v3` + `realesr-general-wdn-x4v3` 的深度网络插值 `dni()` 在参数空间零额外推理开销调节去噪强度，并支持非 4× 目标尺寸缩放。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python + PyTorch + BasicSR（提供 `RRDBNet`、`filter2D`、`DiffJPEG`、`USMSharp`、`SRGANModel` 基类）+ OpenCV + `ffmpeg-python` + 可选 `gfpgan`（人脸增强）。
- **关键目录树与职责划分**：
  - `realesrgan/archs/srvgg_arch.py` & `discriminator_arch.py`：轻量生成器 `SRVGGNetCompact` 与带谱归一化（Spectral Norm）的 U-Net 判别器 `UNetDiscriminatorSN`。
  - `realesrgan/data/realesrgan_dataset.py`：CPU 端 GT 裁剪增强与两阶段随机混合模糊核 / 2D Sinc 核生成。
  - `realesrgan/models/realesrgan_model.py` & `realesrnet_model.py`：GPU 端实时二阶退化合成、USM 锐化真值及跨批次样本池训练逻辑。
  - `realesrgan/utils.py`：通用推理封装 `RealESRGANer`（模型加载、DNI 插值、Reflect/Mod Padding、分块平铺 `tile_process`、Alpha 通道与 16-bit 图像支持）。
  - `inference_realesrgan.py` & `inference_realesrgan_video.py`：图像与视频推理 CLI（含 FFmpeg 裸流 `Reader`/`Writer`、多进程分片与视频合成）。
  - `options/train_realesrgan_x4plus.yml`：二阶退化超参、USM 开关与损失权重配置示例。

## 核心实现源码级剖析（附文件路径与行号）

1. **`RRDBNet` vs `SRVGGNetCompact` 架构对比**（`realesrgan/archs/srvgg_arch.py#L7-L69`, `inference_realesrgan_video.py#L176-L202`, `options/train_realesrgan_x4plus.yml#L85-L91`）：
   - **`RRDBNet`（来自 `basicsr.archs.rrdbnet_arch`）**：`RealESRGAN_x4plus` / `RealESRGAN_x2plus` 采用 23 个残差密集块（`num_block=23, num_feat=64, num_grow_ch=32`），`RealESRGAN_x4plus_anime_6B` 缩减为 6 个块，密集跳跃连接特征复用强但激活内存与计算延迟极高，用于静态图或极致画质档。
   - **`SRVGGNetCompact`（`realesrgan/archs/srvgg_arch.py#L22-L69`）**：采用纯直筒 `nn.ModuleList` 结构：`3x3 Conv(3→num_feat)` + `num_conv` 个 `3x3 Conv(num_feat→num_feat) + 激活` + `3x3 Conv(num_feat→3*upscale^2)`，**所有特征提取均在低分辨率空间完成，直到末尾才用 `nn.PixelShuffle(upscale)` 升维**，最后直接叠加 `F.interpolate(x, scale_factor=self.upscale, mode='nearest')` 构成全局残差连接（`srvgg_arch.py#L65-L68`）。`realesr-animevideov3` 仅配 `num_feat=64, num_conv=16, act_type='prelu'`（XS 规格），`realesr-general-x4v3` 配 `num_conv=32` 并可与去噪版权重 `realesr-general-wdn-x4v3` 按 `denoise_strength` 做深度网络插值 `dni()` 线性混合权重（`realesrgan/utils.py#L54-L86`, `inference_realesrgan_video.py#L213-L219`）。

2. **纯合成二阶退化（High-Order Degradation）训练管线**：
   - **核采样（CPU Dataset）**：`RealESRGANDataset.__getitem__`（`realesrgan/data/realesrgan_dataset.py#L83-L190`）将 GT 反射填充/随机裁剪至 `400×400`，按 `kernel_range=[7..21]` 分别为一阶、二阶过程生成模糊核 `kernel1`/`kernel2`（以 `sinc_prob` 概率采样模拟振铃的 `circular_lowpass_kernel`，否则调用 `random_mixed_kernels` 从各向同性/异性高斯、广义高斯与平顶核按概率加权采样并零填充到 `21×21`），另以 `final_sinc_prob`（配置为 `0.8`）生成最终 `sinc_kernel`。
   - **GPU 端二阶退化与样本池**（`realesrgan/models/realesrgan_model.py#L29-L178`, `options/train_realesrgan_x4plus.yml#L10-L35`）：
     1. **USM 真值锐化**：使用 `USMSharp` 生成锐化真值 `self.gt_usm`，训练时可按损失独立配置是否以锐化图作监督（`train_realesrgan_x4plus.yml#L10-L12` 中 `l1_gt_usm` 与 `percep_gt_usm` 为 `True`，`gan_gt_usm` 为 `False`，搭配 `UNetDiscriminatorSN` `realesrgan/archs/discriminator_arch.py#L8-L67` 兼顾边缘锐度与避免 GAN 过锐伪影）。
     2. **一阶退化**：`filter2D(gt_usm, kernel1)` → 随机放大/缩小/保持 `F.interpolate`（随机选 `area`/`bilinear`/`bicubic`）→ 高斯或泊松噪声（含灰度噪声概率）→ `clamp(0,1)` + 不可微 `DiffJPEG`（`realesrgan_model.py#L83-L109`）。
     3. **二阶退化与防扭曲排列**：以 `second_blur_prob` 再经 `kernel2` 模糊 → 相对目标低清尺寸再缩放 → 再次加噪 → 以 `50%` 概率随机对调 `[回缩至 1/scale + final sinc_kernel]` 与 `DiffJPEG` 顺序（代码注释指出其他组合如 `sinc + JPEG + Resize` 会引入异常扭曲线条伪影，`realesrgan_model.py#L140-L164`）。
     4. **退化多样性池 `_dequeue_and_enqueue`**：由于同一 batch 内 `F.interpolate` 缩放比例必须相同，维护一个容量 `queue_size=180` 的 GPU 队列每次随机洗牌出队与入队（`realesrgan_model.py#L29-L64`），让单步梯度包含不同退化比例组合。

3. **视频管道流式推理与多 GPU 分片机制**（`realesrgan/utils.py`, `inference_realesrgan_video.py`）：
   - **`RealESRGANer` 推理封装**（`realesrgan/utils.py#L88-L264`）：默认启用 FP16（`half=not args.fp32`），`pre_process` 执行 `pre_pad` 反射填充与可整除 `mod_pad`（`scale=2` 对齐到 2，`scale=1` 对齐到 4）；当 `tile_size > 0` 时，`tile_process`（`utils.py#L117-L181`）按网格切块并在四周额外扩展 `tile_pad` 上下文窗口送入模型，贴回目标画布时裁去 padding 消除接缝；RGBA 图像分离 Alpha 通道独立走网络或双线性放大。
   - **FFmpeg 裸流双向管道**（`inference_realesrgan_video.py#L57-L171`, `#L249-L276`）：`Reader` 调用 `ffprobe` 获取分辨率、精确平均帧率 `avg_frame_rate`、帧数与音轨句柄，随后以 `ffmpeg -f rawvideo -pix_fmt bgr24 pipe:` 异步拉流逐帧 `stdout.read(W*H*3)` 解码为 `uint8` NumPy 数组；`Writer` 反方向把放大后的裸帧 `tobytes()` 写入 `ffmpeg` 子进程 `stdin`，直接用 `libx264`（`yuv420p`）编码并与原音轨 `acodec='copy'` 封装输出。
   - **多进程 / 多卡并发**（`inference_realesrgan_video.py#L39-L54`, `#L283-L324`）：`num_gpus * num_process_per_gpu > 1` 时采用 `torch.multiprocessing.get_context('spawn')` 进程池，通过 `get_sub_video` 切分源视频（图片目录则均分文件列表），全部完成后写 `vidlist.txt` 走 `ffmpeg -f concat -safe 0 -c copy` 合并并清理临时文件夹。

4. **`realesr-general-x4v3`（`SRVGGNetCompact`, `num_conv=32`）与 `realesr-general-wdn-x4v3` 的 `dni()` 线性权重插值机理及纹理权衡**（`realesrgan/archs/srvgg_arch.py#L22-L69`, `inference_realesrgan_video.py#L196-L231`, `#L343-L348`, `inference_realesrgan.py#L79-L105`, `realesrgan/utils.py#L54-L86`）：
   - **S 档通用主干与双权重自动拉取**：不同于面向动漫的 XS 版 `realesr-animevideov3`（`num_conv=16`），实拍通用模型 `realesr-general-x4v3` 将低分辨率空间卷积主干翻倍至 `num_conv=32`（`num_feat=64, upscale=4, act_type='prelu'`，`inference_realesrgan_video.py#L197`）；当本地缺少权重时，按 `[realesr-general-wdn-x4v3.pth, realesr-general-x4v3.pth]` 顺序下载，利用循环末次赋值令 `model_path` 指向 `realesr-general-x4v3.pth`（`#L199-L212`）。
   - **深度网络插值 `dni()`（参数空间零推理开销混合）**：`realesr-general-x4v3.pth` 对应强去噪基准（`denoise_strength = 1.0`），同构训练的 `realesr-general-wdn-x4v3.pth`（*without denoise*）保留高频噪声与精细微纹理（`denoise_strength = 0.0`）。当 `-dn / --denoise_strength` 取值 $d \ne 1$（默认 `0.5`，`#L215`, `#L346`）时，CLI 自动拼接 `model_path = [x4v3_path, wdn_path]` 与 `dni_weight = [d, 1 - d]`（`#L216-L218`），`RealESRGANer.__init__` 调用 `self.dni()`（`realesrgan/utils.py#L54-L57`, `#L77-L86`）在加载阶段直接对 `state_dict['params']` 的每一层权重张量做逐元素线性组合：
     $$\theta_{\text{DNI}}(d) = d \cdot \theta_{\text{x4v3}} + (1 - d) \cdot \theta_{\text{wdn}}, \quad d \in [0, 1]$$
     因两套网络拓扑完全一致，初始化完成后仅保留一套融合权重在显存中前向，**不引入任何额外算力或显存开销**。
   - **实拍风景（岩壁/瀑布/水雾）`denoise_strength` 权衡与自定义路径坑点**：`d → 1.0` 虽能强力抹除 Flow/Veo 720p 视频的压缩块效应，但易将玄武岩颗粒与瀑布飞沫磨平为“塑料蜡像感”；`d ∈ [0.2, 0.4]` 赋予 `wdn` 权重 `60%–80%` 占比可在压制编码噪点的同时守住自然纹理锐度。**注意**：在 `inference_realesrgan.py#L88-L104` 中若指定 `--model_path` 且路径字符串不含 `'realesr-general-x4v3'`，`replace()` 会原样返回同一路径，导致模型与自身插值使 `-dn` 静默失效。

5. **非 4× 倍率 `outscale=3`（`720p → 4K`）的 `5K` 绕行链路与 GPU 前置下采样 `43.75%` 带宽优化**（`realesrgan/utils.py#L88-L116`, `#L182-L263`, `inference_realesrgan_video.py#L140-L166`, `#L265`, `#L349`）：
   - **原生 `RealESRGANer.enhance(img, outscale=3)` 逐行数据流追踪**：
     1. 读入 `1280×720×3` `uint8` BGR 帧（`2.76 MB`），`enhance()`（`utils.py#L197-L219`）转 `float32 / 255.0`、BGR→RGB，经 `pre_process()`（`#L88-L112`）上传 GPU 并转为 `fp16`（`1×3×720×1280`，`5.53 MB`；`inference_realesrgan_video.py#L353` 默认 `pre_pad=0`，而 `RealESRGANer.__init__` 默认 `pre_pad=10`，`utils.py#L36`）。
     2. 由于 `realesr-general-x4v3` 尾部固化 `nn.PixelShuffle(4)`（`netscale = self.scale = 4`），`self.process()`（`#L113-L115`）**必然先输出 `5120×2880`（5K，`14,745,600` 像素 = `14.75 MP`）的 4× 张量**（`fp16` 占 `88.47 MB`）。
     3. **PCIe D2H 与 CPU 重采样风暴（`utils.py#L225-L262`）**：
        - `#L225`：`output_img = output_img.data.squeeze().float().cpu().clamp_(0, 1).numpy()` —— **先在 GPU 上把 14.75 MP 张量 `.float()` 膨胀至 FP32（`176.95 MB`），再整块经 PCIe D2H 拷回主机内存**；
        - `#L226` & `#L254`：在 CPU 上做 `14.75 MP` RGB→BGR 切片、CHW→HWC 转置及 `uint8` 量化，产出 `5120×2880×3` `uint8` 数组（**`44,236,800` 字节 = `44.24 MB`/帧**）；
        - `#L256-L261`：直到函数末尾检测到 `outscale != float(self.scale)`（`3 != 4.0`），才在 CPU 单核上调用 `cv2.resize(output, (3840, 2160), interpolation=cv2.INTER_LANCZOS4)` 降采样到 4K（`8,294,400` 像素 = `8.29 MP`，**`24,883,200` 字节 = `24.88 MB`/帧**）。
   - **GPU 端 `F.interpolate(..., size=(2160, 3840), mode='bicubic', antialias=True)` 优化量化收益**：
     - 空间面积比与同精度字节比严格为：
       $$\frac{3840 \times 2160}{5120 \times 2880} = \left(\frac{3}{4}\right)^2 = \frac{9}{16} = 56.25\% \implies \text{缩减率 } 1 - \frac{9}{16} = \frac{7}{16} = \mathbf{43.75\%}$$
     - 在 `post_process()` 后紧接 GPU 内执行 `F.interpolate(self.output.float(), size=(2160, 3840), mode='bicubic', antialias=True)`：同精度下的 D2H/管道像素流量立即降低 **`43.75%`**（`fp32` `176.95 MB → 99.53 MB`、`uint8` `44.24 MB → 24.88 MB`）且彻底消除 CPU 端 `14.75 MP` `INTER_LANCZOS4` 计算瓶颈；若进一步在 GPU 内完成通道翻转与 `uint8` 转换 `out[0, [2, 1, 0]].permute(1, 2, 0).clamp_(0, 1).mul_(255.0).round_().to(torch.uint8).cpu().numpy()`，单帧 PCIe D2H 拷贝量从原生 `176.95 MB` 直降至 `24.88 MB`（降幅 **`85.94%`**，30 秒 24fps 720 帧累计省下 **109.5 GB** PCIe 传输）。

6. **现代 Colab PyTorch 2.x / `torchvision >= 0.18` 兼容崩溃陷阱与零 Fork 修复 + `h264_nvenc` 管道集成**（`realesrgan/__init__.py#L1-L6`, `realesrgan/data/realesrgan_dataset.py#L9`, `realesrgan/models/realesrgan_model.py#L4`, `requirements.txt#L1-L8`, `inference_realesrgan_video.py#L145-L167`, `#L272`）：
   - **崩溃链路源码根因**：包入口 `realesrgan/__init__.py#L3-L4` 无条件执行 `from .data import *` 与 `from .models import *`，导致仅做推理的脚本（`inference_realesrgan_video.py#L15`）也会被动加载训练模块 `realesrgan_dataset.py#L9` 与 `realesrgan_model.py#L4`，进而从 `basicsr>=1.4.2`（`requirements.txt#L1`）导入 `basicsr/data/degradations.py`。该文件顶层引用了已于 `torchvision 0.18`（PyTorch 2.3+）彻底删除的私有模块 `torchvision.transforms.functional_tensor.rgb_to_grayscale`，导致在当前 Colab GPU 运行时中直接抛出 `ModuleNotFoundError` 中断。
   - **零 Fork 兼容修复与 `h264_nvenc` 管道直连**：
     1. **进程内 `sys.modules` 垫片**（不修改外部库或仓库源码）：在 `import realesrgan` 前注册虚拟模块 `types.ModuleType('torchvision.transforms.functional_tensor')` 并绑定 `rgb_to_grayscale = torchvision.transforms.functional.rgb_to_grayscale`（若以独立 CLI 子进程调用 `inference_realesrgan_video.py`，则通过 `PYTHONPATH` 注入 `sitecustomize.py` 执行相同垫片）。
     2. **绕开 `Writer` 硬编码 `libx264` 接入 L4 `h264_nvenc`**：原生 `Writer.__init__`（`inference_realesrgan_video.py#L152`, `#L160`）把编码器写死为 CPU `vcodec='libx264'`，在 Colab 双核 vCPU 上严重拖慢 4K 编码；自建渲染循环可绕开 `Writer` 与 `enhance()` 内的 CPU resize，在 GPU 内完成 `F.interpolate(..., antialias=True)` 缩放与 `bgr24` `uint8` 转换后，直接 `stdin.write` 给 `ffmpeg -f rawvideo -pix_fmt bgr24 -s 3840x2160 ... -vf "scale=out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -c:v h264_nvenc -preset p5 -rc vbr -cq 18`（加 `nullsrc` 探针，不支持 NVENC 时平滑降级 `libx264`），同时避免原脚本 `#L272` 无条件调用 `torch.cuda.synchronize(device)` 在 CPU 回退时的崩溃。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **用 `SRVGGNetCompact` 把全部非线性和通道变换压在 LR 空间**：相比全卷积后采样或逐层升维设计，配合 `PixelShuffle` 与最近邻残差，显著压低了 4K 视频推理延迟与显存峰值。
  - **GPU 在线合成退化 + 跨批队列 `_dequeue_and_enqueue`**：避免了提前离线落盘巨量 LQ-GT 数据集，同时用仅 30 行队列代码打破了 batch 内采样尺度单一的限制。
  - **参数空间 `dni()` 凸组合插值**：以零额外推理耗时把离散的“强去噪 / 保细节”模型变成连续滑块，适配不同噪点与纹理密度素材。
- **局限、隐含假设与潜在坑点（源码实测陷阱）**：
  1. **默认 `tile=0` 极易 OOM，且 Tile 异常兜底存在 Bug**：`inference_realesrgan_video.py#L351` 默认不切块，直接把整张 1080p 帧送入 4× 网络；而 `utils.py#L158-L180` 的 `tile_process` 仅 `print` 捕获了 `RuntimeError` 后未中止循环，下一行读取未赋值的 `output_tile` 会直接触发 `UnboundLocalError`。同时切块是串行逐块前向，没有做 mini-batch 并发。
  2. **无压缩 `bgr24` 管道带宽瓶颈与 `outscale != scale` 的 `5K` 绕路**：`Reader`/`Writer` 全程走原始 RGB24 字节流序列化（4K 帧单帧 ~24.9 MB，8K ~99.5 MB），对于轻量 `realesr-animevideov3`，CPU 拷贝与 Python `pipe.write` 极易反超 GPU 推理耗时成为瓶颈（`Writer.__init__` 也在 `out_height > 2160` 时给出警告，`inference_realesrgan_video.py#L141-L143`）。更隐蔽的是，当 `720p → 4K`（`outscale=3`）时，`RealESRGANer.enhance()` 会先把 `5K`（`5120×2880`）的 **FP32 张量（`176.95 MB`/帧）**拷回 CPU 再跑单核 `cv2.resize(..., INTER_LANCZOS4)`，未在 GPU 内先缩至 4K 并量化 `uint8`。
  3. **现代 PyTorch 2.x / `torchvision >= 0.18` 必崩依赖断层 & `Writer` 硬编码 `libx264`**：`realesrgan/__init__.py` 强制全量导入 `data`/`models` 触发 `basicsr` 失效的 `functional_tensor` 导入；`Writer` 写死 `libx264`，无法开箱即用 Colab L4 `h264_nvenc`。
  4. **严格逐帧 2D 独立超分，无时序一致性建模**：`SRVGGNetCompact` 不含光流对齐、多帧滑窗或隐状态传递，对实拍胶片颗粒或高频复杂纹理易出现帧间闪烁（Flicker）。
  5. **视频分片与命令行安全漏洞**：`get_sub_video`（`#L43-L53`）用 `int(nb_frames / fps)` 整除分片并使用非关键帧精准的 `-ss/-to -async 1`，多进程拼接边界可能丢帧/音画微移；多处使用 `eval(avg_frame_rate)`（`#L33`）与 `shell=True` / `os.system` 拼接未加引号的路径（`#L53`, `#L286`, `#L384`），遇空格/特殊字符路径即崩；`inference_video` 无条件调用 `torch.cuda.synchronize(device)`（`#L272`），在纯 CPU 或 Apple Silicon MPS 下会直接报错；开启 `--face_enhance` 叠加 GFPGAN 会逐帧检测对齐人脸，使耗时放大数倍且对动漫模型自动禁用（`#L233-L245`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. 在自有视频增强或重度渲染管线中，若需保留高帧率吞吐，应优先参考 `realesrgan_model.py` 的 **二阶退化 + USM 分离监督** 思路微调专用轻量 `SRVGGNetCompact`，并在推理端用硬件编解码 / PyNvVideoCodec 或共享内存取代 Python 裸 `bgr24` stdin/stdout 管道。
  2. 多 GPU 切分推理时应改用基于精确帧号/关键帧 GOP 的分片与显式参数数组 `subprocess.run`，并修复 `tile_process` 异常传播与 `device.type == 'cuda'` 保护后再做生产集成。
  3. **Colab L4 零 Fork `720p → 4K`（`outscale=3`）高吞吐推理最小模板**：
     - 导入 `realesrgan` 前先注入 `sys.modules['torchvision.transforms.functional_tensor']` 垫片指向 `torchvision.transforms.functional`；
     - 用 `realesr-general-x4v3` + `realesr-general-wdn-x4v3` 按 `denoise_strength ∈ [0.25, 0.4]` 做 DNI 初始化（注意仅对非 `1.0` 开启双权重融合）；
     - 绕开 `enhance()` 的 CPU 5K 缩放路径：调用 `upsampler.pre_process()` → `process()/tile_process()` → `post_process()` 后，在 GPU 内执行 `F.interpolate(out.float(), size=(2160, 3840), mode='bicubic', antialias=True)` + BGR 重排 + `uint8` 量化再 `.cpu().numpy()`（D2H 流量降 `85.94%`，仅空间缩减项即降 `43.75%`），经异步 `ffmpeg` 子进程喂给 `-vf "scale=out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -c:v h264_nvenc`（探针失败退回 `libx264`）。
- **关联 Pattern**：[agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md) · [low-cost-ai-video-assembly-and-cloud-4k60-mastering](../patterns/low-cost-ai-video-assembly-and-cloud-4k60-mastering.md)
