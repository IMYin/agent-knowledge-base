---
title: "Tencent-Hunyuan/Hunyuan3D-2"
date: 2026-11-27
repo: "Tencent-Hunyuan/Hunyuan3D-2"
commit: "f8db630"
tags:
  - image-to-3d
  - flow-matching
  - sdf-vae
  - multiview-texture
  - uv-baking
  - low-vram
summary: "腾讯混元两阶段 3D 资产生成系统：几何阶段以锐边增强 ShapeVAE 与 Flow-Matching DiT 配合 FlashVDM 稀疏八叉树解码出壳（最低 6GB VRAM / 5 步 Turbo），纹理阶段通过去高光、法线/位置双控 2.5D 多视角扩散与自研 CUDA 光栅反投影 + C++ 3D 顶点跨 UV 缝扩散烘焙 PBR 可用贴图（含 EU/UK/KR 地域禁令与 1M MAU 商业红线）。"
domain: "multimodal"
verdict: "低显存两阶段生成3D与PBR贴图，需注意地域禁令与商用红线"
summary_en: "Two-stage 3D asset generator pairing FlashVDM geometry and CUDA-baked PBR textures (6GB VRAM), gated by EU/UK/KR bans and a 1M MAU license cap."
visibility: "public"
---

# Tencent-Hunyuan/Hunyuan3D-2

> 仓库地址：https://github.com/Tencent-Hunyuan/Hunyuan3D-2 · 审计版本：`Tencent-Hunyuan/Hunyuan3D-2@f8db630`（`hy3dgen==2.0.2`） · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向游戏美术原型、3D 资产批量生产与 AIGC 研究者的工业级开源图生/多视图生高精度带贴图 3D 网格系统（`README.md#L70-L99`、`setup.py#L17-L23`）。
- **相比常规做法解决的关键痛点**：
  1. **显式解耦几何生成与纹理合成**：摒弃单阶段前馈隐式场兼顾颜色与几何导致双双模糊的路线，拆分为**阶段一 `hy3dgen/shapegen`（裸模生成）**与**阶段二 `hy3dgen/texgen`（白模上色烘焙）**；既可串联出完整资产，也能单独把外部手雕白模（或 VAST-AI-Research/TripoSG 生成的无贴图白模）送入 `Hunyuan3DPaintPipeline` 自动展 UV 上贴图（`README.md#L96-L99`、`examples/fast_texture_gen_multiview.py#L24-L32`）。
  2. **硬表面锐边还原与百万网格推理提速**：在 `ShapeVAE` 编码期显式混入锐边采样点，推理端结合引导蒸馏（`-Fast`）、一致性步数蒸馏（`-Turbo`）与 `FlashVDM` 自适应 KV 稀疏解码，把数分钟级的网格采样压缩进数秒级且最低 `6GB VRAM` 可跑几何生成（`README.md#L126-L161`、`hy3dgen/shapegen/models/autoencoders/volume_decoders.py#L280-L435`）。
  3. **多视角贴图烘焙死角与 UV 接缝断层**：引入 `Delight` 去高光阴影预处理、基于 64 位原子操作 CUDA 光栅器的遮挡边缘腐蚀反投影、以及 C++ 3D 顶点邻接图跨 UV 接缝颜色扩散修补（`hy3dgen/texgen/differentiable_renderer/mesh_render.py#L653-L823`、`hy3dgen/texgen/differentiable_renderer/mesh_processor.cpp#L12-L141`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python + PyTorch + `diffusers` + `transformers>=4.48.0` + `einops` + `trimesh` + `pymeshlab` + `xatlas` + `rembg`/`onnxruntime` + `accelerate` + `fastapi`/`gradio`（`setup.py#L24-L45`、`requirements.txt#L1-L39`）；渲染侧需本地编译两套 PyBind11 扩展：`custom_rasterizer`（CUDA GPU 光栅化）与 `differentiable_renderer`（`mesh_processor.cpp`）（`README.md#L180-L186`）。
- **关键目录树与职责划分**（`Tencent-Hunyuan/Hunyuan3D-2@f8db630`）：
  - `hy3dgen/shapegen/`：阶段一几何管线，含 `pipelines.py`、`preprocessors.py`（居中裁边）、`schedulers.py`（Flow Matching / Consistency 调度器）、`postprocessors.py`（去孤岛/去退化面/QEM 减面）与 `models/`（`ShapeVAE`、`Hunyuan3DDiT`、`HunYuanDiTPlain` + `MoEBlock`、`conditioner`）。
  - `hy3dgen/texgen/`：阶段二纹理管线，含 `pipelines.py`（`Hunyuan3DPaintPipeline`）、`hunyuanpaint/`（双流 `UNet2p5DConditionModel` 与定制扩散管线）、`utils/`（去高光阴影、UV 展开、多视图调度）与 `custom_rasterizer` / `differentiable_renderer`。
  - `gradio_app.py`、`api_server.py`、`blender_addon.py`、`examples/`：交互式界面、HTTP 模型服务与 Blender 侧边栏直连插件，覆盖 `Hunyuan3D-2`（1.1B）、`2mv`（多视角 1.1B）、`2mini`（0.6B）及 `2.1`（3.0B DiT + 1.3B PBR Paint）权重族谱（`README.md#L124-L162`）。

## 核心实现源码级剖析（附文件路径与行号）

### 1. 阶段一 `hy3dgen/shapegen`：锐边 ShapeVAE + Flow-Matching DiT + FlashVDM 等值面提取

1. **前景居中归一化与条件编码**（`hy3dgen/rembg.py#L19-L25`、`hy3dgen/shapegen/preprocessors.py#L30-L160`、`hy3dgen/shapegen/models/conditioner.py#L120-L257`）：
   - 先由 `BackgroundRemover`（基于 `rembg` 抠出白底透明图），随后 `ImageProcessorV2.recenter` 根据 Alpha 通道裁取前景包围盒并按默认 `border_ratio=0.15` 居中填充进正方形纯白画布，统一缩放到 `512×512` 并映射至 `[-1, 1]`（避免边缘裁断造成闭合失效）。
   - 多视图分支 `MVImageProcessorV2` 固定映射 `front:0, left:1, back:2, right:3`，在 `DinoImageEncoderMV` 中为每个视角叠加一维正余弦 `view_embed` 后拼接为多视角序列输入条件交叉注意力（`conditioner.py#L134-L188`）。
2. **锐边增强 `ShapeVAE`（`VectsetVAE`）**（`hy3dgen/shapegen/models/autoencoders/model.py#L78-L298`、`attention_blocks.py#L436-L699`）：
   - `PointCrossAttentionEncoder.sample_points_and_latents` 将输入表面点云按 `pc_size=5120`（均匀表面）与 `pc_sharpedge_size=5120`（锐边采样）双路拆分，各自按 `downsample_ratio=20` 独立调用 `torch_cluster.fps`（最远点采样）选出锚点并拼接，防止均匀采样抹平硬表面折角（`attention_blocks.py#L575-L624`）。
   - 坐标经 `num_freqs=8` 含 $\pi$ 对数 `FourierEmbedder` 编码并拼接点法线特征后，经 1 层 `ResidualCrossAttentionBlock` 与 `num_encoder_layers=8` 层 `Transformer` 压缩为对称高斯潜向量 `z`（标准版 `3072×64`，`2mini` 压缩至 `512×64`，见 `attention_processors.py#L40-L45`）；解码器通过 `post_kl -> Transformer -> CrossAttentionDecoder` 查询任意三维空间点的隐式占用场/SDF logits。
3. **两代 DiT 去噪骨干与“反直觉”Flow Matching 调度**（`hunyuan3ddit.py#L155-L410`、`hunyuandit.py#L291-L585`、`moe_layers.py#L30-L151`、`schedulers.py#L56-L480`、`pipelines.py#L680-L770`）：
   - **主干 `Hunyuan3DDiT`**（`hunyuan3ddit.py#L284-L410`）：借鉴 Flux 的混合流结构，先过 `depth=16` 层 `DoubleStreamBlock`（潜向量与图像条件各有独立 AdaLN `Modulation` 与 RMS `QKNorm`，拼接 Q/K/V 做联合自注意力），再合并序列过 `depth_single_blocks=32` 层并行线性层 `SingleStreamBlock`；支持通过环境变量 `USE_SAGEATTN=1` 替换底层 SDPA（`hunyuan3ddit.py#L25-L30`）。
   - **MoE 长跳跃变体 `HunYuanDiTPlain`**（`hunyuandit.py#L455-L585`、`moe_layers.py#L93-L151`）：在末尾 `num_moe_layers=6` 层启用 `MoEBlock`（`num_experts=8, moe_top_k=2` 路由专家 + `shared_experts` 共享专家），推理态通过 `moe_infer` 按路由索引排序批处理并 `scatter_reduce_` 累加。
   - **反向时间表调度器**：`FlowMatchEulerDiscreteScheduler` 源码注记 *“与标准 Diffusers 相反”*——`Hunyuan3DDiTFlowMatchingPipeline` 中 `sigmas = np.linspace(0, 1, num_inference_steps)` 从 `0`（纯噪）走向 `1`（干净潜态），并在 FP32 下执行欧拉步 `prev_sample = sample + (sigma_next - sigma) * model_output`（`pipelines.py#L724-L759`、`schedulers.py#L302-L310`）。
4. **三档体素解码器、MC/DMC 提取与面向纹理的网格后处理**（`volume_decoders.py#L29-L435`、`surface_extractors.py#L67-L100`、`attention_processors.py#L35-L96`、`postprocessors.py#L37-L141`）：
   - `VanillaVolumeDecoder` 全稠密切片解码；`HierarchicalVolumeDecoding` 从 `min_resolution=63` 起步，经 `extract_near_surface_volume_fn`（6 邻域变号检验 + `|val|<0.95` 窄带）与 `3×3×3` `Conv3d` 膨胀逐级倍增，未查询体素以 `-10000.` 填充并在返回前转为 `NaN`；
   - **`FlashVDMVolumeDecoding`**（`volume_decoders.py#L280-L435`）：粗网阶段按 `mini_grid_num=4` 切块，细化阶段按 `6×6×6` 空间分桶排序批查，并绑定稀疏交叉注意力处理器——`topk_mode='mean'`（按步长抽查查询算子点积均值，仅取 Top-`1024/256` KV 参与 SDPA）或 `topk_mode='merge'`（取 Softmax 权重 `> 1e-6` 的激活 token 并集），大幅削减百万体素查询的显存与计算量（`attention_processors.py#L35-L96`）。
   - 等值面支持 `MCSurfaceExtractor`（CPU `skimage.measure.marching_cubes(..., method="lewiner")`）与 `DMCSurfaceExtractor`（GPU `diso.DiffDMC`），随后由 `export_to_trimesh` 翻转面片顶点序 `mesh_f[:, ::-1]`（`surface_extractors.py#L67-L95`、`pipelines.py#L95-L109`）。进入纹理前提供 PyMeshLab 清理套件：`FloaterRemover`（删除占总面数 `<0.005` 的悬浮碎块）、`DegenerateFaceRemover` 以及默认上限 `40000` 面的 `FaceReducer`（显式传 `preserveboundary=True, preservenormal=True, preservetopology=True, qualitythr=1.0`，比 VAST-AI-Research/TripoSG 的裸减面更能保住边缘法线，`postprocessors.py#L37-L59`）。

### 2. 阶段二 `hy3dgen/texgen`：去光照 → CUDA 渲染条件 → 2.5D 多视角扩散 → 反投影与跨缝补洞

1. **单图去高光阴影（`Light_Shadow_Remover`）**（`hy3dgen/texgen/utils/dehighlight_utils.py#L22-L110`）：
   - 使用基于 `StableDiffusionInstructPix2PixPipeline` 微调的 `hunyuan3d-delight-v2-0`（50 步推理，`cfg_image=1.5, cfg_text=1.0`）剥离原图中可能被误烘焙为贴图的强高光与投射阴影。
   - 预处理对 Alpha 掩码做 `3×3` 腐蚀去除抠图白边；后处理通过 `recorrect_rgb` 用原图前景像素的通道均值与标准差拉齐去光照图色调（若校正反而拉大 MSE 则回退原图，`dehighlight_utils.py#L38-L109`）。
2. **自动展 UV 与 64 位原子 CUDA 光栅器几何缓冲**（`uv_warp_utils.py#L19-L32`、`rasterizer_gpu.cu#L3-L127`、`mesh_render.py#L120-L262`, `#L424-L599`、`texgen/pipelines.py#L40-L48`, `#L207-L222`）：
   - `mesh_uv_wrap` 调 `xatlas.parametrize` 自动拆解无重叠 UV 岛（限制 `<= 500M` 面）；`MeshRender` 将网格归一化到 `scale_factor=1.15` 并采用正交相机（`ortho_scale=1.2, camera_distance=1.45`）。
   - 自研 `custom_rasterizer` 在 `rasterizer_gpu.cu#L30-L81` 中将量化深度与三角面索引编码为单个 64 位整数 `(depth * (2<<17)) * MAXINT + (face_idx + 1)`，借助 `atomicMin(&zbuffer[pixel], token)` 单 Pass 完成遮挡消隐并在像素中心做透视校正重心坐标插值。
   - 沿 6 个正交候选视角（方位 `[0, 90, 180, 270, 0, 180]`、仰角 `[0, 0, 0, 0, 90, -90]`）渲染 `2048×2048` 绝对世界空间法线图与归一化三维坐标位置图，作为强几何先验输入扩散网络。
3. **`UNet2p5DConditionModel` 双流参考与体素稀疏多视角注意力**（`hunyuanpaint/unet/modules.py#L46-L599`、`hunyuanpaint/pipeline.py#L193-L389`、`multiview_utils.py#L25-L87`）：
   - 将基础 SD UNet 首层卷积扩为 `12` 通道（拼接 `4ch` 噪声潜图 + `4ch` 法线潜图 + `4ch` 位置潜图），并利用 `class_embedding` 区分最多 `5` 个参考视角与 `44` 个生成相机视角（`modules.py#L436-L457`）。
   - **双流记忆与三重注意力**：先用深拷贝分支 `unet_dual` 在 `timestep=0, mode='w'` 下无噪声编码参考图并缓存各层特征至 `condition_embed_dict`；主生成流在 `mode='r'` 下每个 `Basic2p5DTransformerBlock` 依次执行 **Self-Attention → Reference Attention（`attn_refview` 注入参考纹理细节）→ Multiview Attention（`attn_multiview` 同步 6 视角语义色彩）→ Cross-Attention**（`modules.py#L160-L269`, `#L525-L599`）。
   - **Turbo 体素稀疏多视角掩码**：开启 `is_turbo` 后，`compute_multi_resolution_mask` 对下采样后不同视角的 3D 位置图计算块中心欧氏距离，仅允许空间距离 `< 1.73 / grid_resolution` 的跨视角 Token 互相注意（大幅降低跨视角冗余计算与串色），并切换 `LCMScheduler` 跳过 CFG 翻倍批处理、在 10 个跳步点完成去噪（`modules.py#L302-L357`、`hunyuanpaint/pipeline.py#L329-L360`, `#L595-L601`）。
4. **余弦四次方加权反投影与 3D 顶点跨缝修补**（`mesh_render.py#L653-L823`、`mesh_processor.cpp#L12-L161`、`texgen/pipelines.py#L42-L47`, `#L128-L153`）：
   - 6 张 `512×512` 视图缩放至 `2048×2048` 后送入 `back_project`：剔除面法线与视线夹角 `> 75°` 的掠射区（`bake_angle_thres = 75`），同步对轮廓掩码和归一化深度 Canny 边缘（`30/80`）做卷积腐蚀防背景渗色与遮挡边缘重影，再以双线性散射 `linear_grid_put_2d` 写回 UV 纹理与置信图。
   - `fast_bake_texture` 按视角置信优先级 `[1, 0.1, 0.5, 0.1, 0.05, 0.05]` 乘以法线余弦四次方 `weight * (cos_map ** 4)`（`bake_exp=4`）融合像素（若某辅助视角 `>99%` 区域已被高优视角覆盖则整张跳过，`mesh_render.py#L783-L798`）。
   - **双级修补 UV 盲区**：先调 C++ 扩展 `meshVerticeInpaint_smooth` 在**三维网格拓扑邻接图 `G`** 上按三维欧氏距离平方倒数 `1 / max(dist, 1e-4)^2` 迭代传播顶点颜色至未着色遮挡区（天然跨越 2D UV 展开图上的断裂接缝），最后调用 `cv2.inpaint(..., 3, cv2.INPAINT_NS)` 填平内部残余像素点（`mesh_processor.cpp#L40-L136`、`mesh_render.py#L800-L823`）。

### 3. 低显存（Low-VRAM / `mini`）与极速（`Fast` / `Turbo` + `FlashVDM`）调度机制

- **显存预算阶梯**（`README.md#L126-L162`、`gradio_app.py#L660`, `#L698-L700`, `#L751-L752`、`texgen/pipelines.py#L106-L109`）：
  - 全精度/半精度仅几何阶段需 **`6GB VRAM`**，串联 `Shape + Paint` 全套流程需 **`16GB VRAM`**。
  - `Hunyuan3D-2mini` 将 DiT 参数从 `1.1B` 裁至 `0.6B`、ShapeVAE Token 从 `3072` 降至 `512`，配合 `--low_vram_mode` 对 `Hunyuan3DPaintPipeline` 的两套 SD 模型（`delight_model` 与 `multiview_model`）挂载 `accelerate` 顺序模块卸载并在每次导出后 `torch.cuda.empty_cache()`。
- **推理加速三级杠杆**（`examples/faster_shape_gen_with_flashvdm_mini_turbo.py#L14-L38`、`shapegen/pipelines.py#L258-L299`, `#L601-L606`, `#L708-L738`）：
  1. **`-Fast`（引导蒸馏）**：`guidance_embed=True` / `guidance_cond_proj_dim` 把 CFG 尺度嵌入调制网络，单步只需前向 1 批而非正负条件 2 批（算力减半）；
  2. **`-Turbo`（步数蒸馏）**：换用 `ConsistencyFlowMatchEulerDiscreteScheduler` 将 DiT 采样步数压至 **`5` 步**；
  3. **`enable_flashvdm(topk_mode='merge')`**：热切换 `hunyuan3d-vae-v2-0-turbo` / `hunyuan3d-vae-v2-mini-turbo` 权重 + 稀疏 KV 解码 + GPU `DiffDMC`，端到端单模生成进入秒级。

### 4. 许可证与商业合规红线（`LICENSE` & `NOTICE` 源码逐条核验）

| 约束条款 | 精确条文出处 | 核心限制内容与业务影响 |
| :--- | :--- | :--- |
| **地域排他禁令（含生成物 Output）** | `LICENSE#L3`, `#L18`, `#L39`（Section 1.l & 5.c）, `#L63` | 授权 `Territory` **明确排除欧盟（European Union）、英国（United Kingdom）与韩国（South Korea）**；且 Section 5.c 禁止在授权地域之外使用、复制、修改、分发或**展示**模型及模型生成的 **`Output`（三维网格与贴图）** |
| **100 万 MAU 商业门禁** | `LICENSE#L31-L35`（Section 4） | 被许可方旗下全部产品/服务在发布日前一自然月合计月活 **`> 1,000,000 MAU`** 时授权自动失效，必须发邮件至 `hunyuan3d@tencent.com` 申请单独书面商业许可（注：比 `NOTICE#L161` 旧版 HunyuanDiT 的 1 亿 MAU 严格百倍） |
| **禁止跨模型训练/蒸馏** | `LICENSE#L12`, `#L38`（Section 5.b） | 严禁使用本模型及其 `Output` 合成数据去训练或改进非 Hunyuan3D-2 衍生的其他 AI 模型 |
| **服务披露与 AUP 标识** | `LICENSE#L24-L30`, `#L74`（Section 3 & Exhibit A §12） | 对外提供托管服务须显式标注服务提供方全称并声明与腾讯无关；公开场景分发生成内容须明确标注为机器生成；修改代码须附带修改声明与 `NOTICE` |
| **文件头注释滞后冲突** | 多数 `.py#L1, #L13` & `setup.py#L1, #L13` vs `LICENSE#L1-L4`、`NOTICE#L7-L10` | Python 文件第 1 行残留旧版 `NON-COMMERCIAL LICENSE` 注释，但第 13 行、根目录 `LICENSE` 与 `NOTICE` 均写明受 **`TENCENT HUNYUAN 3D 2.0 COMMUNITY LICENSE AGREEMENT`**（以及 SD 的 CreativeML Open RAIL++-M）管辖 |

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **锐边点云双路采样 + FlashVDM 自适应 KV**：专门在 VAE 编码端保留 50% 锐边高曲率锚点，再在解码端以空间分桶 + Top-M 并集裁剪交叉注意力，是当前开源界硬表面与有机体兼顾效果最扎实的方案之一。
  - **跨 UV 接缝的 3D 拓扑扩散补洞**：`meshVerticeInpaint_smooth` 在三维邻接边上扩散颜色后再做 2D Navier-Stokes 补洞，彻底消除纯 2D 图像修复跨越 UV 缝产生色彩断层的通病。
- **局限、隐含假设与潜在坑点（源码实测陷阱）**：
  1. **EU/UK/KR 合规硬阻塞**：不同于只限制模型本体的常规开源协议，`LICENSE#L39` 把地域禁止范围延伸至生成的 **`Output` 展示**；面向全球或欧美韩市场发行的商业游戏/SaaS 必须评估合规替代方案。
  2. **`texgen` 强绑 NVIDIA CUDA 且多处源码写死 `'cuda'`**：`texgen/pipelines.py#L36`、`hunyuanpaint/pipeline.py#L222, #L291, #L598-L600` 硬编码 `.to("cuda")` 且依赖本地编译 CUDA `custom_rasterizer`；macOS MPS / CPU 只能运行关闭纹理的 `shapegen`（`mc_algo='mc'`）。
  3. **`Hunyuan3DDiTPipeline.enable_model_cpu_offload` 存在未定义属性 Bug**：`shapegen/pipelines.py#L319, #L379` 访问 `self.components`（该类未继承 `diffusers.DiffusionPipeline`），若直接对几何管线调 `enable_model_cpu_offload()` 会报 `AttributeError`（`gradio_app.py#L698-L735` 也因此只对 `texgen_worker` 启用了卸载）。
  4. **`api_server.py` 与 `blender_addon.py` 多处集成缺陷**：`blender_addon.py#L43` 默认地址端口 `8080` 指向 Gradio 而非 `api_server.py#L303` 的 `8081`，且后台线程直接调用 `self.report` 与修改 `context` 属性（`#L174, #L254-L295`）；`api_server.py#L166-L169, #L194` 注释掉了 `pipeline_t2i` 导致纯文本请求必抛 `AttributeError`，且全局 `model_semaphore` 初始化后从未 `async with` 限流（`#L312`）。
  5. **`texgen` 多处遗留笔误**：`texgen/pipelines.py#L128-L145` 默认参数 `method='graphcut'` 未实现且错误分支写为 `raise f'no method {method}'`（Python 将抛 `TypeError`）；`mesh_render.py#L311` 拼错为 `torch.tesnor`，且 `render()` 调用 `self._render(r_mvp, ...)` 时比 `_render(self, glctx, mvp, ...)` 少传了 `glctx`（`mesh_render.py#L339, #L406`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **性价比最高的游戏白模 + 贴图两阶段组合**：先用 `Hunyuan3D-2mini-Turbo + FlashVDM(topk_mode='merge')`（5 步出模），经 `FloaterRemover -> DegenerateFaceRemover -> FaceReducer(max_facenum=5k~40k)` 严格减面拓扑清洗后，送入 `Hunyuan3D-Paint-v2-0-Turbo` 烘焙 2K UV 贴图；批量任务按项目全局规则卸载到 **Colab L4（24GB VRAM）** 单卡即可同时常驻 Shape + Paint 流水线（避免在本地受限显存/macOS CUDA 缺失环境中反复折腾）。
  2. **跨 UV 缝 3D 顶点色彩传播算法**：`mesh_processor.cpp` 的图邻接逆距离平方扩散 + `cv2.INPAINT_NS` 两步法不依赖深度学习权重，可直接抽离集成到任何多视图拍照建模或 Blender 纹理烘焙插件中。
  3. **跨平台全球化合规替代路由**：涉及欧美韩上线分发的游戏项目，可保留纯 PyMeshLab + `xatlas` + `custom_rasterizer` 工程思路，将基础模型权重替换回商业友好的开源权重或通过托管合规 API 路由隔离。
- **关联 Pattern**：[游戏可用 3D 角色与道具工程化全链路管线（Game-Ready 3D Character & Prop Pipeline）](../patterns/game-ready-3d-character-and-prop-pipeline.md)
