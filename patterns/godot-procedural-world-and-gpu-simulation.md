---
title: "Godot 4.7+ 零资产程序化世界、GPU 零回读浅水模拟与切镜安全 2× 运动模糊导出（Godot Procedural World & GPU Simulation）"
date: 2026-11-27
tags:
  - pattern
  - godot-4-7
  - forward-plus
  - procedural-generation
  - rendering-device
  - compute-shader
  - shallow-water
  - area-light-ltc
  - multimesh
  - movie-writer
  - ffmpeg-tmix
sources:
  - "../repos/godotengine__godot.md"
  - "../repos/kanaworksai-hue__beach-sandbox.md"
  - "../repos/kanaworksai-hue__tobidasu.md"
  - "../repos/FFmpeg__FFmpeg.md"
summary: "面向 Godot 4.7+ Forward+ 的零外部 3D 模型程序化场景与成片工程蓝图：涵盖闭式几何/弹簧规格与双态 ArrayMesh 折立编码、主 RenderingDevice 计算着色器直通 Texture2DRD 零回读浅水/侵蚀闭环、AreaLight3D LTC/SDFGI/AgX/CompositorEffect 与 global uniform vec4 同屏三线擦除，以及 MovieWriter 120fps 锁步录制接 FFmpeg tmix 奇偶对齐（mod(n,2)）与 scdet 硬切去鬼影管线。"
domain: "frontend"
verdict: "Godot 零回读浅水计算与切镜安全双帧运动模糊导出"
summary_en: "Zero-asset Godot 4.7+ Forward+ blueprint: zero-readback compute shaders via Texture2DRD, SDFGI/AgX wipes, and scdet-safe 120fps tmix blur."
visibility: "public"
---

# Godot 4.7+ 零资产程序化世界、GPU 零回读浅水模拟与切镜安全 2× 运动模糊导出（Godot Procedural World & GPU Simulation）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要驱动 Coding Agent 以零外部 `.glb`/`.fbx`/纹理资产纯代码构建含实时 GPU 偏微分方程模拟（浅水波、水力侵蚀、焦散粒子）、动态全局光照（4 级联 `SDFGI` + 矩形面光源 `AreaLight3D`）与多模态拆解视效（同屏线框/掩码/成片斜向擦除）的高画质交互式 3D 场景或 60fps 视频短片。
  - 需要将现有 2D 像素 `TileMapLayer` 在不引入第二套 3D 美术资产的前提下平滑折立为可交互 3D 微缩景观（Diorama），且必须兼容桌面 Forward+ 与 Web/Compatibility 双后端。
- **什么时候不该用（过度设计信号）**：
  - 强依赖**浏览器点开 URL 免安装直跑**且重度使用 GPU 计算与多反弹动态 GI（Godot `Compatibility`/WebGL2 后端不支持 `RenderingDevice` 计算着色器、`SDFGI`、`CompositorEffect` 及 `AreaLight3D` 阴影/贴图）——纯视觉层叠可采用 34 层单 HTML 切片方案，真 3D 漫游/成片应切换 [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md) + [`heygen-com/hyperframes@7c217d9`](../repos/heygen-com__hyperframes.md) + [零资产程序化建筑重建管线](zero-asset-procedural-architecture-and-plan-walkthrough.md)（如 [`drashyakuruwa/Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md) 演进谱系）；仅需 2D 像素折立则采用兼容 WebGL2 的双态 `ArrayMesh` 子模式（[`kanaworksai-hue/tobidasu@b3edd8f`](../repos/kanaworksai-hue__tobidasu.md)）。
  - 主角为复杂自由曲面有机生物或蒙皮角色（应走 [游戏可用 3D 角色与道具管线](game-ready-3d-character-and-prop-pipeline.md)）。

## 问题本质

- 本模式聚焦消除程序化 3D 世界构建、GPU 常驻物理耦合与离线运动模糊成片中的四类工程失控：
  1. **审美形容词提示词导致的模型漂移与动力学失真**：用模糊词汇要求模型生成场景必然退化为硬直多边形拼接与帧率相关的欧拉积分（参见 [反 AI Slop 与物理数值提示词](anti-ai-slop-design-and-numeric-prompts.md)）；必须替换为闭式几何/阈值/弹簧常数规格，或将 2D/3D 双态压进同一网格避免切换跳变。
  2. **GPU 仿真每帧回读停顿、半精度量化吞没与 RID 泄漏**：误用 `create_local_rendering_device()` 无法桥接 `Texture2DRD`；多子步守恒流体/地形侵蚀混用 `rgba16f` 会吞没毫米级水膜；在 `Texture2DRD` 解绑前释放底层 RID 会引发显存泄漏或引擎访问野指针；Godot SPIR-V 路径还会拒绝 `OpVectorExtractDynamic` 动态向量下标。
  3. **动态几何 GI 缺失、面光源尺寸过曝与多遍拆解 RT 开销**：脚本即时生成地形无法离线烘焙 Lightmap；矩形面光源放大尺寸会令场景过曝；为线框/掩码/成品三态擦除多开全屏 `RenderTarget` 会成倍增加显存与几何 Pass 开销。
  4. **后处理运动模糊伪影与 `tmix` 奇偶错位/硬切鬼影**：传统速度缓冲（Velocity Buffer）在 20 层 Alpha-Clip 壳层与屏幕空间反射上极易炸裂边缘；而离线 `2×` 导出转 `FFmpeg tmix` 若错配 `not(mod(n,2))` 或默认 `fps=60`（`round=near`），会令首帧零模糊且所有快门窗口错位半帧，并在跨镜头硬切边界制造 50/50 半透明双重曝光鬼影。

## 标准解法与最小实现骨架

### 1. 可执行数值场景规格与双态 `ArrayMesh` 编码（Executable Numeric Scene Specs & Dual-State Mesh Encoding）

1. **闭式几何语义分流与参数化五件套**（KanaWorks 京都苔庭规格）：
   - **等弧长重采样与河流 SDF 阈值**：对单笔输入 `Catmull-Rom` 样条通过弧长 LUT 按 **`0.24 m`** 等距重采样点列 $\{p_i\}$，查询河道 `SDF(p_i)` 并以 **`SDF <= 0.48`** 判定水上/湿岸带。
   - **拓扑相变生成石拱桥 vs 三段乱石护岸**：连续满足 `SDF <= 0.48` 且跨度 **`>= 1.2 m`**（$\ge 5$ 个步距）即判定为跨河桥段，自动向前后岸各延拓 **`±0.55 m`** 桥台锚点（总跨度 $L_{\text{bridge}} \ge 2.30\text{ m}$），沿归一化跨度 $u \in [-1, 1]$ 生成二次抛物线拱 $h(u) = H_{\text{arch}}(1 - u^2)$、切线角 $\theta(u) = \arctan(-2H_{\text{arch}} u)$，用 `ArrayMesh`/`SurfaceTool` 生成日本石桥五件套（迫石 / 要石 / 敷石 / 高欄 / 擬宝珠）并将桥脚注册进流场障碍掩码以激发下游 V 形尾迹；未达跨水阈值的陆上段则生成**三段乱石砌筑石垣**。第二笔飞石样条末端接近石灯笼作用半径时自动触发暖光点亮。
2. **二阶欠阻尼弹簧（`22.4%` 过冲）、等体积形变与 `80 B` 20 层 `MultiMesh` 苔藓**（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）：
   - **解析阻尼动力学**：每块落石由二阶系统 $\ddot{x} + 2\zeta\omega\dot{x} + \omega^2(x - x_{\text{eq}}) = 0$ 驱动，锁定 **$\zeta = 0.43$、$\omega = 23.5\text{ rad/s}$**：可得有阻尼角频率 $\omega_d = \omega\sqrt{1-\zeta^2} \approx 21.22\text{ rad/s}$、峰值时间 $t_p = \pi/\omega_d \approx 0.148\text{ s}$、最大过冲 $\text{MP} = \exp(-\pi\zeta/\sqrt{1-\zeta^2}) \approx 22.40\%$（严格兑现“约 22% 过冲”）、2% 收敛时间 $t_s \approx 4/(\zeta\omega) \approx 0.396\text{ s}$。对主轴缩放因子 $s(t)$ 构造对角矩阵 $\mathbf{S}(t) = \operatorname{diag}(1/\sqrt{s},\, s,\, 1/\sqrt{s})$，严格保证 **$\det(\mathbf{S}) = 1$** 等体积挤压拉伸；跨越水面瞬间向浅水网格注入高度/速度冲量。
   - **因果错峰壳层苔藓与 `MultiMesh` GPU 打包**：石块停稳后等待 **`0.3 s`**，再用 **`1.45 s`** 从石缝自下而上铺展 **20 层**法向挤出壳层。在 Godot `MeshStorage::_multimesh_allocate_data()` 中，开启 3D 变换、`use_colors` 与 `use_custom_data` 后每实例紧凑占用 **`80 B`（`20 floats` = `12` 个 `Transform3D` 行主序分片 + `4` 个 `COLOR` + `4` 个 `INSTANCE_CUSTOM`）**，按 `MULTIMESH_DIRTY_REGION_SIZE = 512` 分片标脏（启用 TAA/FSR2 运动矢量时 SSBO 容量自动翻倍 `buffer_size * 2` 存前后帧变换，`servers/rendering/renderer_rd/storage_rd/mesh_storage.cpp#L1609-L1682,L1743-L1884`；顶点着色器解包见 `servers/rendering/renderer_rd/shaders/forward_clustered/scene_forward_clustered.glsl#L215-L220,L312-L345`）。片元将归一化层高 $h = k/19 \in [0, 1]$ 存入 `INSTANCE_CUSTOM.x`，对多频噪声做 `if (noise < h) discard;` 锥化毛尖，根部叠暗腐殖色、顶壳受 `BACKLIGHT` 透射黄绿光。
3. **双态 `ArrayMesh` 折立编码与防溢色稳定像素滤镜**（[`kanaworksai-hue/tobidasu@b3edd8f`](../repos/kanaworksai-hue__tobidasu.md)）：
   - **单网格 2D ⇄ 3D 同构布局**：当需要将 2D `TileMapLayer` 无缝弹起为 3D 微缩场景（且兼容 WebGL2）时，在同一个 `ArrayMesh` 顶点中同时编码 2D 静态平面坐标 `VERTEX`（各层以 `FLAT_EPS * layer` 防重叠闪烁）、3D 目标坐标 **`CUSTOM0.xyz`** + 椭圆径向延迟 **`CUSTOM0.w`**（`delay_at(x, z)`）、3D 法线 **`CUSTOM1.xyz`** + 侧墙深度/屋盖墙高 **`CUSTOM1.w`**、`COLOR`（门洞/内向/几何 `kind/8`/墙行 `rw/8`）及 `CUSTOM2`（风摆枢轴/井桶动画参数）（`addons/tobidasu/tobidasu_builder.gd#L6-L18,L667-L702`、`addons/tobidasu/tobidasu_pop.gdshader#L119-L148,L275-L276`）。建筑采用铰链立墙 `pop_hinge` + 随动屋盖 `pop_lid`（`addons/tobidasu/tobidasu_builder.gd#L1028-L1163`、`addons/tobidasu/tobidasu_pop.gdshaderinc#L23-L36`），2D 精灵立牌按相机仰角限位 `min_facing = 0.6` 防俯视变细线（`addons/tobidasu/tobidasu_billboard.gdshader#L33-L42`）。
   - **三重图集防溢色与抗闪烁**：几何端将 Quad 四角 UV 向面心回缩 **`UV_INSET = 0.02` px** 并以 `SEAM_OVERLAP = 0.0015` 贪心合面掩盖 T 型接缝针孔（`tobidasu_builder.gd#L679-L687,L721-L789`）；顶点端传出所属图块起点 `v_tile`（`flat vec2`），片元端硬钳位 **`clamp(UV * ts_f, v_tile + 0.5, v_tile + tile_px - 0.5)`** 杜绝 MSAA 边界外插采到邻格透明像素误亮夜景窗口（`tobidasu_pop.gdshader#L81-L85,L146-L148,L174-L178`）；采样采用 **`texel_stable_rect()`** 结合 `dFdx/dFdy` 近景硬边抗锯齿与 `_mipmapped()` 预生成分块盒滤波 mipmap（`tobidasu_pop.gdshaderinc#L45-L64`、`tobidasu_3d.gd#L479-L492`）。

| 选型维度 | 单 HTML 34 层切片（KanaWorks `2124117901766787244`） | WebGL2 真 3D（`Three.js` + `HyperFrames` / `Google-I-O-2026`） | Godot 双态折立插件（`kanaworksai-hue/tobidasu@b3edd8f`） | Godot 4.7+ Forward+ 计算管线（苔庭 / `beach-sandbox`） |
|---|---|---|---|---|
| **运行平台** | 单 `.html` 浏览器直接打开 | 浏览器实时 + CDP/Puppeteer 抓帧 | Godot 4.7+（兼容 Forward+ 与 WebGL2） | **仅限桌面 Forward+（Vulkan/Metal/D3D12）** |
| **三维几何构建** | 34 层 2D 切片视差叠加，无网格 | TS/JS 程序化网格 + 模数轴网 | 单 `ArrayMesh` 编码 `VERTEX` (2D) ⇄ `CUSTOM0` (3D) | `SurfaceTool`/`ArrayMesh` + `MultiMesh`（`80 B/inst`） |
| **物理与光照** | 2D 解析变换，无 GI / GPU PDE | `EffectComposer` + `OutputPass`，CPU 派生 PBR | CPU 积分图 `R8` AO（无计算着色器依赖） | `RenderingDevice` GPU PDE + `AreaLight3D` + 4 级联 `SDFGI` + `AgX` |
| **适用交付场景** | 零安装轻量叙事短片/互动贺卡 | URL 直开建筑漫游、可嵌入网页视频 | 像素 `TileMapLayer` 2D/3D 无缝切换微缩景 | 高精度实时水沙/苔庭物理与 120fps→60fps 影视短片 |

```gdscript
# 骨架 1：闭式二阶弹簧 + 等体积形变 + 因果延迟壳层苔藓（GDScript）+ 双态 Mesh 顶点片段（Shader）
static func spring_step_closed_form(t: float, zeta: float = 0.43, omega: float = 23.5) -> float:
	var wd := omega * sqrt(maxf(1.0 - zeta * zeta, 1e-6))
	var decay := exp(-zeta * omega * t)
	return 1.0 - decay * (cos(wd * t) + (zeta / sqrt(1.0 - zeta * zeta)) * sin(wd * t))

static func volume_preserving_scale(s: float) -> Vector3:
	var inv_sqrt := 1.0 / sqrt(maxf(s, 0.05))
	return Vector3(inv_sqrt, s, inv_sqrt) # det(S) == 1.0

# 20 层 MultiMesh 苔藓：use_transform_3d + use_colors + use_custom_data => 80 B/instance
func setup_shell_moss(mm: MultiMesh, base_mesh: Mesh, layers: int = 20) -> void:
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = base_mesh
	mm.instance_count = layers
	for k in layers:
		mm.set_instance_transform(k, Transform3D.IDENTITY)
		mm.set_instance_custom_data(k, Color(float(k) / float(layers - 1), 0.3, 1.45, 0.0))
```

```glsl
// 双态 ArrayMesh 折立 + 跨格 UV 硬钳位片段（提炼自 kanaworksai-hue/tobidasu）
// 顶点阶段：VERTEX = 2D rest, CUSTOM0.xyz = 3D target, CUSTOM0.w = radial delay
vec3 pos = mix(VERTEX, CUSTOM0.xyz, ease_out_back(clamp((u_pop - CUSTOM0.w) / 0.35, 0.0, 1.0)));
// 片元阶段：配合几何端 UV_INSET = 0.02 px，在当前 tile 半像素内硬钳位杜绝 MSAA 串色
vec2 px_uv = clamp(UV * vec2(textureSize(u_atlas, 0)), v_tile + 0.5, v_tile + u_tile_px - 0.5);
```

---

### 2. 零 CPU 回读 `RenderingDevice` Compute → `Texture2DRD` 物理模拟闭环（Zero-CPU-Readback `RenderingDevice` Compute → `Texture2DRD` Simulation Loop）

1. **主 `RenderingDevice` 硬契约与双 Usage 位掩码**（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）：
   - **唯一合法设备**：必须调用 `RenderingServer.get_rendering_device()` 获取全局主 RD，并在渲染线程（`RenderingServer.call_on_render_thread()`）录制与提交算子。**严禁使用 `RenderingServer.create_local_rendering_device()`**（`servers/rendering/rendering_server.cpp#L1886-L1897`）——其独立设备生成的 RID 传入 `Texture2DRD.texture_rd_rid` 会在 `Texture2DRD::_set_texture_rd_rid()` 的 `RD::get_singleton()->texture_is_valid()` 校验中直接报错失败（`scene/resources/texture_rd.cpp#L79-L116`）。
   - **双位掩码与无所有权共享视图**：仿真纹理的 `RDTextureFormat.usage_bits` 必须同时包含 **`TEXTURE_USAGE_STORAGE_BIT | TEXTURE_USAGE_SAMPLING_BIT`**。前者由 `RenderingDevice::uniform_set_create()` 校验存储图像绑定（`servers/rendering/rendering_device.cpp#L4680-L4682`），后者由 `TextureStorage::texture_rd_initialize()` 校验并调用 `RD::texture_create_shared()` 生成零拷贝线性/sRGB 视图供材质直接采样，彻底消除 `texture_get_data()` CPU 回读停顿（`servers/rendering/renderer_rd/storage_rd/texture_storage.cpp#L2255-L2336`）。
2. **`rgba16f` vs `rgba32f` 数值精度分工**（对比苔庭规格与 [`kanaworksai-hue/beach-sandbox@c2c4607`](../repos/kanaworksai-hue__beach-sandbox.md)）：
   - **轻量视觉水波 / 焦散场（`rgba16f` / `r16f`）**：若模拟仅驱动装饰性水面涟漪（如苔庭 `256×256`、`120 Hz` 9 点各向同性拉普拉斯波方程、`~0.02 ms/step`）或纯视觉焦散贴图（`beach-sandbox` `_caus_grad`/`_caus_map` `512²`），使用 **`DATA_FORMAT_R16G16B16A16_SFLOAT`（`rgba16f`）** 即可将带宽减半；泡沫粒子溅射图（`_foam_dots` `2048²`）可用 `R16_SFLOAT`（`r16f`）。
   - **多子步守恒流体 / 侵蚀高度场（`rgba32f`）**：当采用 Kurganov–Petrova 2007（KP07）保正有限体积浅水方程（`_water[0..1]` `512²`）耦合可侵蚀湿度/强度沙床（`_sand[0..1]` `1024²`）并执行每帧 ~12 次固定子步与跨分辨率守恒传质（沙→水 `2×2`/`4×4` 均值、水→沙 `[1,3,3,1]/4` 与 `[9,3,3,1]/16`、`shaders/compute/beach.compute#L148-L302,L446-L464,L611-L647`）时，**必须分配 `DATA_FORMAT_R32G32B32A32_SFLOAT`（`rgba32f`）**，防止薄水膜（`H_DRY = 1e-5`）与毫米级侵蚀量在多次累加下被 FP16 量化抹平（`scripts/sim/beach_sim.gd#L147-L180`、`shaders/compute/beach.compute#L41-L59`）。
3. **偶数子步乒乓 `UniformSet`、`RenderingDeviceGraph` 屏障与 SPIR-V 避坑**：
   - **单 `.compute` 多 `#define` 编译**：效仿 `beach-sandbox` 将耦合算子聚合在单一 `.compute` 文件中（故意不用 `.glsl` 后缀以避开自动导入为 `RDShaderFile`），在加载时注入 `#define KERNEL_<NAME>` 分核编译，共享全部 UBO 与常参布局消除偏移漂移（`scripts/sim/beach_sim.gd#L12-L14,L214-L230`、`shaders/compute/beach.compute#L1-L3`）。
   - **预建奇偶 `UniformSet` + 偶数子步对齐**：为每组乒乓核预先构建 `_sets[0][k]`（`src=tex[0], dst=tex[1]`）与 `_sets[1][k]`（`src=tex[1], dst=tex[0]`），并在计算水体子步数 `n` 后强制执行 **`n -= n % 2`**（`scripts/sim/beach_sim.gd#L228-L245,L344-L345`），保证循环结束时最新计算态必定写回 `Texture2DRD` 持续绑定的 `tex[0]`（单遍奇次多阶段如 `EROSION` + `BED` 则用 `rd.texture_copy()` 或末尾补一次归位）。
   - **现代 RD 屏障与 SPIR-V `pick()`**：在同一 `compute_list` 相邻分派间调用 `rd.compute_list_add_barrier(cl)`（`scripts/sim/beach_sim.gd#L467-L468`、`servers/rendering/rendering_device.cpp#L7209-L7229`）；跨阶段（Compute 写 → Forward+ 片段采样）无需手动插入全局 `RD::barrier()`（已废弃），由 `RenderingDeviceGraph` 追踪 `ResourceTracker` 自动生成图像布局转换与管线屏障（`servers/rendering/rendering_device.cpp#L4696-L4704,L7189,L7231-L7239`、`servers/rendering/rendering_device_graph.cpp#L2158-L2168`）。此外，因 Godot SPIR-V 编译路径拒绝 `OpVectorExtractDynamic`，GLSL 计算核内严禁用变量下标 `v[i]` 读取 `vec4`，必须改用显式分支辅助函数 **`pick(vec4 v, int i)`**（`shaders/compute/beach.compute#L523-L608`）。
4. **渲染线程逆序释放与物理水面光学着色**：
   - **显存生命周期安全**：`~Texture2DRD()` 与 `set_texture_rd_rid(RID())` 只会销毁包装层的共享视图，`TextureStorage::texture_free()` **不会释放用户原始计算纹理**（`scene/resources/texture_rd.cpp#L84-L91,L126-L132`、`servers/rendering/renderer_rd/storage_rd/texture_storage.cpp#L64-L70,L963-L989`）。退出或重载场景时，必须经 `RenderingServer.call_on_render_thread()` **先置空 `tex_rd.texture_rd_rid = RID()`，再按 `UniformSet -> Pipeline -> Shader -> Texture/Buffer` 逆序执行 `rd.free_rid()`**（`scripts/sim/beach_sim.gd#L503-L520`、`scripts/main.gd#L1036-L1056`）。
   - **水面光学着色**：基于高度场有限差分即时派生波面法线，按水体折射率 **`IOR = 1.333`** 计算 Schlick Fresnel（**`F0 = 0.02`**）与 **Beer–Lambert** 指数吸收 $\mathbf{T}(d) = \exp(-\boldsymbol{\sigma}_a d)$；反射与透射可按场景需要选用 **12 步屏幕空间反射（SSR）**（苔庭方案）或**带线性深度防前景穿帮检验的屏幕折射**（`if (refr_ld < frag_ld) ruv = SCREEN_UV;` 且强制 `SPECULAR = 0.0` 防过曝，`shaders/render/water.gdshader#L57-L157`），地面小道具可在顶点与阴影 Pass 直接采样高度图并用 Rodrigues 公式旋转贴合地形法线（`shaders/render/prop.gdshader#L39-L66`）。

```gdscript
# 骨架 2：主 RenderingDevice + Texture2DRD 零回读偶数乒乓生命周期（GDScript + GLSL 450）
var rd: RenderingDevice
var tex_pair: Array[RID] = [] # [0] 与 [1] 乒乓，仅 [0] 绑定到外部 Texture2DRD
var sets_even_odd: Array = [] # [0]: 0->1, [1]: 1->0
var sim_tex_rd := Texture2DRD.new()

func setup_rd() -> void:
	rd = RenderingServer.get_rendering_device() # 严禁 create_local_rendering_device()
	var fmt := RDTextureFormat.new()
	fmt.width = 256; fmt.height = 256
	fmt.format = RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT # 守恒多子步场景改 R32G32B32A32_SFLOAT
	fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT
	tex_pair = [rd.texture_create(fmt, RDTextureView.new()), rd.texture_create(fmt, RDTextureView.new())]
	sim_tex_rd.texture_rd_rid = tex_pair[0] # 绑定给 Water ShaderMaterial 的 sampler2D uniform

func step_rt(substeps: int) -> void:
	var n := substeps - (substeps % 2) # 强制偶数子步：结束时最新态必回落到 tex_pair[0]
	var cl := rd.compute_list_begin()
	for i in n:
		var parity := i & 1
		rd.compute_list_bind_compute_pipeline(cl, pipeline)
		rd.compute_list_bind_uniform_set(cl, sets_even_odd[parity], 0)
		rd.compute_list_dispatch(cl, 256 / 8, 256 / 8, 1)
		rd.compute_list_add_barrier(cl) # 同 compute_list 内相邻读写必插屏障
	rd.compute_list_end() # RenderingDeviceGraph 自动处理 Compute -> Fragment 屏障

func free_rt() -> void:
	sim_tex_rd.texture_rd_rid = RID() # 必须先置空 Texture2DRD，再 free 底层 RD 资源
	for s in sets_even_odd: if s.is_valid(): rd.free_rid(s)
	if pipeline.is_valid(): rd.free_rid(pipeline)
	if shader.is_valid(): rd.free_rid(shader)
	for t in tex_pair: if t.is_valid(): rd.free_rid(t)
```

```glsl
// 9 点各向同性拉普拉斯算子 + SPIR-V 安全的显式分支 pick()（替代 v[idx]）
float pick(vec4 v, int idx) {
    if (idx == 0) return v.x;
    if (idx == 1) return v.y;
    if (idx == 2) return v.z;
    return v.w;
}
float laplacian9(sampler2D u_tex, ivec2 p, ivec2 sz) {
    float c  = texelFetch(u_tex, p, 0).r;
    float o  = texelFetch(u_tex, clamp(p + ivec2( 1, 0), ivec2(0), sz - 1), 0).r
             + texelFetch(u_tex, clamp(p + ivec2(-1, 0), ivec2(0), sz - 1), 0).r
             + texelFetch(u_tex, clamp(p + ivec2( 0, 1), ivec2(0), sz - 1), 0).r
             + texelFetch(u_tex, clamp(p + ivec2( 0,-1), ivec2(0), sz - 1), 0).r;
    float d  = texelFetch(u_tex, clamp(p + ivec2( 1, 1), ivec2(0), sz - 1), 0).r
             + texelFetch(u_tex, clamp(p + ivec2(-1, 1), ivec2(0), sz - 1), 0).r
             + texelFetch(u_tex, clamp(p + ivec2( 1,-1), ivec2(0), sz - 1), 0).r
             + texelFetch(u_tex, clamp(p + ivec2(-1,-1), ivec2(0), sz - 1), 0).r;
    return (4.0 * o + d - 20.0 * c) / 6.0;
}
```

---

### 3. Godot 4.7+ Forward+ 影视级光影与单 `global uniform` 三线拆解擦除（Godot 4.7+ Forward+ Cinematics & Global Uniform Breakdown Wipes）

1. **`AreaLight3D` LTC 能量归一化与跨后端能力断崖**（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）：
   - **面光源能量守恒机制**：Godot 4.7+ `AreaLight3D` 默认开启 `area_normalize_energy = true`（`scene/3d/light_3d.cpp#L764-L772`）。在渲染数据打包阶段，物理单位模式先对 `LIGHT_AREA` 乘 `1.0 / (2π)`（区别于点光源 `1/(4π)` 与聚光灯 `1/π`），随后 CPU 端直接执行 **`light_data.color[0..2] /= (area_size.x * area_size.y)`**（`servers/rendering/renderer_rd/storage_rd/light_storage.cpp#L1049-L1070,L1100-L1119`）。因为片元阶段通过两张 `64×64` `RGBAF` LTC 查找表（`ltc_lut1`/`ltc_lut2`）与 Hill & Heitz 半球裁剪多边形积分求值（`servers/rendering/renderer_rd/shaders/area_lights_inc.glsl#L25-L341`），缩放门窗尺寸时总辐射通量维持恒定不至于过曝。**注意**：CPU 端未对面积做除零钳位（依赖片元开头 `EPSILON` 退出，`scene_forward_lights_inc.glsl#L981-L983`），业务层须保证 `area_size` 两轴严格为正。
   - **`area_texture` 禁区与三后端差异**：`AreaLight3D.set_area_texture()` 与 `ADD_PROPERTY` **显式拒绝 `Texture2DRD`**（及 `AnimatedTexture`/`AtlasTexture`/`ViewportTexture` 等，`scene/3d/light_3d.cpp#L723-L734,L789`），因为面光源投影纹理必须经 `TextureStorage::update_area_light_atlas()` 离线重打包进带 Mipmap 边界的 `area_light_atlas`（`texture_storage.cpp#L3491-L3751`）。三后端能力差距显著：**Forward+（Clustered）** 经 Subgroup 簇掩码支持任意数量聚簇面光源（`scene_forward_clustered.glsl#L2931-L2970`）；**Forward Mobile** 受 `InstanceData::area_lights[2]` 约束每实例**最多 8 盏**且关闭透射分支（`render_forward_mobile.cpp#L122-L135`、`scene_forward_mobile.glsl#L2302-L2320`）；**Compatibility（GLES3）** 强制关闭阴影且 `light_area_set_texture()` 为空实现（`drivers/gles3/storage/light_storage.cpp#L180-L187,L366-L368`）。
2. **`CompositorEffect` 体积光束与 MSAA 隐藏深度开关陷阱**：
   - 将体积光/木漏日计算挂在 **`EFFECT_CALLBACK_TYPE_POST_TRANSPARENT`**（`scene/resources/compositor.h#L43-L55`），在 Forward+ 中恰好位于透明物体与 MSAA 颜色解析之后、TAA/FSR2 与 Tonemap 之前（`render_forward_clustered.cpp#L2503-L2566`），可直接通过 `RenderSceneBuffersRD.get_color_texture(false)` 与 `get_depth_texture(false)` 读写线性 HDR 色彩和深度。
   - **关键隐性开关**：`CompositorEffect::_validate_property()` 在 `POST_TRANSPARENT` 模式下会在 Inspector 中**隐藏 `access_resolved_depth`**（`scene/resources/compositor.cpp#L78-L86`），但开启 MSAA 且关闭 TAA/DOF/FSR2 时，`RenderForwardClustered` 仅当 `compositor_needs_resolved_depth` 为真才调用 `resolve_effects->resolve_depth()`（`render_forward_clustered.cpp#L2527-L2541`）——因此脚本 `_init()` 内**必须强制写死 `access_resolved_depth = true`**。
3. **4 级联 `SDFGI`、`AgX` 色调映射与单 `global uniform vec4` 三线擦除**：
   - **动态全局光照与高光保色**：程序化即时生成的场景无法烘焙 Lightmap，开启默认 **4 级联 `SDFGI`**（`cascade0 = min_cell_size * 64.0`，总跨度 `min_cell_size * 64.0 * 2^4`，配 `y_scale` 垂向压缩与有符号整型球谐历史缓冲稳态防闪烁，`scene/resources/environment.cpp#L483-L535`、`servers/rendering/renderer_rd/environment/gi.cpp#L414-L555`），并在 `Environment` 启用 **`AgX`**（默认 `tonemap_agx_white = 16.29`、`tonemap_agx_contrast = 1.25`，10-bit `A2B10G10R10` 表面自动限白点为 `2.0`；GPU 端经 Rec.2020 色度内缩矩 + `allenwp_curve()` 消除逆光苔藓/灯笼高光色偏，`scene/resources/environment.h#L119-L120`、`renderer_scene_render_rd.cpp#L731`、`environment_storage.cpp#L245-L247,L313-L341`、`tonemap.glsl#L155-L228`）。
   - **零额外 FBO 的单 Uniform 三线斜向拆解**：Godot `GlobalShaderUniforms` 在 RD 后端以 **`1 MiB` SSBO**（`65536` 个 `16 B` `vec4` 槽、`16 KiB` 脏页提交；注意 `Color` 类型占 **2 个连续槽**分别存 sRGB 与 Linear，`rendering_server.cpp#L3811`、`material_storage.cpp#L1535-L1543,L1741-L1756,L1812-L1851`）向全场材质 O(1) 广播。全场景仅注册一个 **`global uniform vec4 breakdown_wipe`**（`(w1, w2, w3, angle)`），各材质在单次前向 Pass 末端按屏幕斜向投影 $s = u\cos\theta + v\sin\theta$ 即刻切换线框 / SDF 掩码 / 最终成品。相比 WebGL2 `ClayWipeShader` 额外渲染一张白模离屏 RT 再后期混合的方案（[zero-asset-procedural-architecture-and-plan-walkthrough](zero-asset-procedural-architecture-and-plan-walkthrough.md)），几乎零显存增量与零额外几何 Pass。

```gdscript
# 骨架 3：CompositorEffect MSAA 深度强制解析 + global uniform vec4 同步广播
@tool
extends CompositorEffect

func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	access_resolved_color = true
	access_resolved_depth = true # Inspector 在 POST_TRANSPARENT 下隐藏此属性，但 MSAA+无TAA 时必开！

func update_breakdown_wipe(w1: float, w2: float, w3: float, angle_rad: float) -> void:
	RenderingServer.global_shader_parameter_set("breakdown_wipe", Vector4(w1, w2, w3, angle_rad))
```

```glsl
// 共享 .gdshaderinc：单遍前向 Pass 内三线斜向拆解（线框 / 程序掩码 / 成片）
global uniform vec4 breakdown_wipe; // (w1, w2, w3, angle)
vec3 apply_breakdown_wipe(vec2 screen_uv, vec3 final_col, vec3 mask_col, vec3 wire_col) {
    float s = screen_uv.x * cos(breakdown_wipe.w) + screen_uv.y * sin(breakdown_wipe.w);
    if (s < breakdown_wipe.x) return wire_col;
    if (s < breakdown_wipe.y) return mask_col;
    return final_col;
}
```

---

### 4. 确定性 `MovieWriter` `2×` 超采样录制 + 奇偶对齐 `tmix` 与切镜去鬼影管线（Deterministic `MovieWriter` `2×` Capture + Parity-Aligned `tmix` & Cut-Safe Ghost Replacement）

1. **`MovieWriter --fixed-fps 120` 确定性锁步与音频整除契约**（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）：
   - 启动参数传 `--write-movie <out.avi|png> --fixed-fps 120` 后，引擎置位 `OS::_writing_movie = true` 并强切单线程 `AudioDriverDummy`（`main/main.cpp#L1928-L1944,L2846-L2850`）。在每帧 `Main::iteration()` 中，`MainTimerSync::advance_checked()` 强制执行 **`p_process_step = 1.0 / 120.0`**（彻底覆写墙钟耗时），跳过物理步截断与 `OS::add_frame_delay()` 限速休眠（`main/main.cpp#L4975-L5005,L5220-L5229`、`main/main_timer_sync.cpp#L432-L435,L539-L543`），同步在 `RendererCompositorRD::begin_frame()` 中锁定材质 `TIME += frame_step`（`renderer_compositor_rd.cpp#L124-L134`）。
   - **采样率整除与时钟纯净规则**：`MovieWriter::begin()` 校验 `mix_rate % fps == 0`（`48000 Hz / 120 FPS = 400` 样本精准对齐无漂移，`servers/movie_writer/movie_writer.cpp#L128-L134,L200-L252`）；逻辑脚本与 Compute Uniform **严禁调用 `Time.get_ticks_usec()`** 等真实墙钟，统一累加 `_process(delta)` 步长（参考 `beach-sandbox` `anim_time` `scripts/main.gd#L630-L631`，与浏览器端 [`heygen-com/hyperframes@7c217d9`](../repos/heygen-com__hyperframes.md) `VIRTUAL_TIME_SHIM` `fileServer.ts#L228-L437` 及 [确定性代码成片帧契约](deterministic-code-film-contract.md) 同理）。
2. **`tmix` 首帧克隆、1-in-1-out 滑动窗与 `select='mod(n\,2)'` 奇偶对齐铁律**（[`FFmpeg/FFmpeg@64b26fd`](../repos/FFmpeg__FFmpeg.md)）：
   - 经 `libavfilter/vf_mix.c#L85-L197,L480-L534` 源码实证：**`tmix=frames=2:weights="1 1"` 不是降帧滤镜**（走等权重环形和快路径 `FAST_TMIX_SLICE`，每输入 1 帧必立刻输出 1 帧），且在 `n=0` 接收第 0 帧 `F0` 时调用 `av_frame_clone(F0)` 填满缓冲！因此对 `120fps` 序列 `F0, F1, F2, F3, F4, ...` 运行 `tmix` 后的实得流为：
     - `n = 0`: `(F0 + F0) / 2 = F0`（**无模糊克隆首帧**）
     - `n = 1`: `(F0 + F1) / 2`
     - `n = 2`: `(F1 + F2) / 2`
     - `n = 3`: `(F2 + F3) / 2`
   - **选帧奇偶性硬约束**（`libavfilter/f_select.c#L354,L387-L396,L466-L469`、`libavfilter/vf_fps.c#L109-L114,L200-L253,L301-L324`）：
     - **错误做法**：① `select='not(mod(n\,2))'`（选 `n=0,2,4,...`）会选出 `F0, (F1+F2)/2, (F3+F4)/2`；② 直接串联默认 `fps=60`（默认 `round=near` 即 `AV_ROUND_NEAR_INF`）会把 `120fps` 的 `F1@0.5` 舍入成 `1` 与 `F2@1.0` 冲突丢弃 `F1`，结果**等价于 `not(mod(n,2))`**！二者都会使首帧零运动模糊且所有快门窗口错位半帧。
     - **正确做法**：必须使用 **`select='mod(n\,2)',setpts=N/(60*TB)`**（或显式指定 **`fps=60:round=down`**），精确取出 `n=1,3,5,...`，对应互不重叠的 **180° 快门配对 `(F0+F1)/2, (F2+F3)/2, (F4+F5)/2`**。
3. **`vf_scdet.c` Pass-1 切镜检测 + Pass-2 奇数切点纯净帧 `overlay` 自愈**：
   - `libavfilter/vf_scdet.c#L53-L59,L110-L222` 复用 `ff_scene_sad_get_fn`（`scene_sad.h#L29-L53`）计算 `[0, 100]` 归一化 `mafd` 并取 `score = clip(min(mafd, |mafd - prev_mafd|), 0, 100)` 过滤连续高速摇镜，当 `score >= 10.0` 时打标 `lavfi.scd.time`。
   - **奇偶切点数学规律**：若新镜头首帧落在 `120fps` **偶数索引 $c = 2m$**，切点恰好位于 `(F_{2m-2}, F_{2m-1})` 与 `(F_{2m}, F_{2m+1})` 之间，无任何跨镜混合；唯有新镜头首帧落在**奇数索引 $c = 2m + 1$** 时，`tmix` 才会在 `n = 2m + 1` 把旧镜尾帧 $F_{2m}$ 与新镜首帧 $F_{2m+1}$ 混成 50/50 鬼影并输出至 `60fps` 第 **$m = \lfloor c/2 \rfloor$** 帧。
   - **两遍自动化自愈流水线**：Pass 1 用 `ffprobe` + `scdet=t=10` 收集全部奇数切点 $c$ 换算为 `60fps` 帧号 $m = \lfloor c/2 \rfloor$；Pass 2 在单个 `filter_complex` 内分流出带模糊的 `[blur]` 与未混合的纯净帧流 `[clean]`（同走 `select='mod(n\,2)',setpts=N/(60*TB)`，因此第 $m$ 帧正是干净的新镜首帧 $F_{2m+1}$），用 `overlay=0:0:enable='eq(n\,m1)+...'` 精准替换奇数切点帧并严守 `1/60s` 音画网格（若项目允许重排镜头起止相位，亦可按镜用 `trim` 切片各自 `tmix` 后 `concat` 物理重置环形窗）。成片封装遵守 `-movflags +faststart` 与 `-ar 48000`（见 自动化视频画面与响度质检门禁）。

```bash
# 骨架 4：Godot 120fps 锁步录制 -> scdet Pass-1 奇帧探针 -> tmix 奇偶对齐 + overlay 去鬼影封装
godot --path . --write-movie raw_120fps.avi --fixed-fps 120

# Pass 1: 提取 120fps 硬切帧序号 c（仅筛选 c % 2 == 1，映射为 60fps 输出帧 m = int(c // 2)）
ffprobe -v error -f lavfi \
  -i "movie=raw_120fps.avi,scdet=t=10" \
  -show_entries frame=pts_time -show_entries frame_tags=lavfi.scd.score,lavfi.scd.time \
  -of json > cuts_120.json

# Pass 2: 假设奇数切点换算得 m ∈ {120, 345}，用未混合纯净新镜首帧替换 50/50 鬼影帧
ffmpeg -y -i raw_120fps.avi -filter_complex \
  "[0:v]split=2[raw][mixsrc]; \
   [mixsrc]tmix=frames=2:weights='1 1',select='mod(n\,2)',setpts=N/(60*TB)[blur]; \
   [raw]select='mod(n\,2)',setpts=N/(60*TB)[clean]; \
   [blur][clean]overlay=0:0:enable='eq(n\,120)+eq(n\,345)'[v]" \
  -map "[v]" -map 0:a? -r 60 -ar 48000 -c:v libx264 -pix_fmt yuv420p -movflags +faststart out_60fps.mp4
```

## 反模式与常见踩坑

- **使用 `create_local_rendering_device()` 桥接 `Texture2DRD`（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）**：`create_local_rendering_device()` 分配的 RID 不属于全局 `RD::get_singleton()`（`servers/rendering/rendering_server.cpp#L1886-L1897`），传入 `Texture2DRD` 必在 `scene/resources/texture_rd.cpp#L96` 校验失败；零回读必须走 `RenderingServer.get_rendering_device()` 并以 `call_on_render_thread()` 调度。
- **退出不先置空 `Texture2DRD` 或遗漏 `rd.free_rid()`（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md) · [`kanaworksai-hue/beach-sandbox@c2c4607`](../repos/kanaworksai-hue__beach-sandbox.md)）**：`~Texture2DRD()` 仅清理包装层共享视图，不释放用户 RD 纹理（`texture_rd.cpp#L84-L91,L126-L132`）；重载或退出前必须先置 `tex_rd.texture_rd_rid = RID()` 再逆序释放 RD 管线与纹理（`scripts/sim/beach_sim.gd#L503-L520`）。
- **向 `AreaLight3D.area_texture` 传 `Texture2DRD`、置零 `area_size` 或误判跨后端能力（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）**：`area_texture` 显式拦截 `Texture2DRD`（`light_3d.cpp#L723-L734`）；`area_normalize_energy` 在 CPU 直接除以 `area_size.x * area_size.y` 无除零保护（`light_storage.cpp#L1115-L1118`）；Mobile 每实例限 8 盏且禁透射，GLES3 无阴影无纹理。
- **开启 MSAA（无 TAA/DOF/FSR2）在 `POST_TRANSPARENT` 漏设 `access_resolved_depth`（[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md)）**：虽然 Inspector 隐藏了该属性（`compositor.cpp#L78-L86`），但 Forward+ 仍依赖它决定是否调用 `resolve_depth()`（`render_forward_clustered.cpp#L2527-L2541`），未在脚本写死 `access_resolved_depth = true` 将导致体积光深度重建失效。
- **多子步守恒流体用 `rgba16f`、违背 CFL 条件或用动态下标索引 `vec4`（[`kanaworksai-hue/beach-sandbox@c2c4607`](../repos/kanaworksai-hue__beach-sandbox.md)）**：多子步浅水/侵蚀场必须用 `rgba32f` 防精度抹平；网格加密不增子步必致显式格式 `NaN` 爆闪；GLSL 计算着色器中不可用变量索引 `v[i]`（触发 Godot SPIR-V `OpVectorExtractDynamic` 拒绝），必须改用 `pick(vec4, int)`（`beach.compute#L523-L608`）。
- **`tmix` 串联 `not(mod(n,2))` / 默认 `fps=60` 或裸跑多镜头硬切（[`FFmpeg/FFmpeg@64b26fd`](../repos/FFmpeg__FFmpeg.md)）**：`tmix` 在 `n=0` 克隆首帧且不降帧率（`vf_mix.c#L480-L526`），配 `not(mod(n,2))` 或默认 `fps=60`（`round=near`）必保留零模糊 `F0` 并使全部窗口错位半帧；未接 `scdet` 在奇数切点做纯净帧 `overlay` 替换或分段 `trim` 会残留刺眼的 50/50 双重曝光鬼影。

## 源码锚点与参考

- 源码实例：[`godotengine/godot@7c97c29`](../repos/godotengine__godot.md) · [`kanaworksai-hue/beach-sandbox@c2c4607`](../repos/kanaworksai-hue__beach-sandbox.md) · [`kanaworksai-hue/tobidasu@b3edd8f`](../repos/kanaworksai-hue__tobidasu.md) · [`FFmpeg/FFmpeg@64b26fd`](../repos/FFmpeg__FFmpeg.md) · [`heygen-com/hyperframes@7c217d9`](../repos/heygen-com__hyperframes.md) · [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md) · [`drashyakuruwa/Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md)
- 相关模式：[deterministic-code-film-contract](deterministic-code-film-contract.md) · automated-motion-and-loudness-qa · [anti-ai-slop-design-and-numeric-prompts](anti-ai-slop-design-and-numeric-prompts.md) · [zero-asset-procedural-architecture-and-plan-walkthrough](zero-asset-procedural-architecture-and-plan-walkthrough.md) · [game-ready-3d-character-and-prop-pipeline](game-ready-3d-character-and-prop-pipeline.md)
