---
title: "kanaworksai-hue/beach-sandbox"
date: 2026-11-27
repo: "kanaworksai-hue/beach-sandbox"
commit: "c2c4607"
tags:
  - godot
  - rendering-device
  - compute-shader
  - shallow-water
  - hydraulic-erosion
  - procedural-simulation
summary: "Godot 4.7 RenderingDevice 计算着色器参考实现，将 KP07 浅水方程（512²）与可侵蚀湿润度/强度沙地高度场（1024²）进行全 GPU 驻留双向耦合，并通过 Texture2DRD 零回读驱动卡通水面折射、Beer-Lambert 吸收、26 万泡沫粒子与光子溅射焦散。"
domain: "frontend"
verdict: "全 GPU 耦合浅水方程与沙地侵蚀，零回读直出折射与焦散"
summary_en: "Godot 4.7 compute shader coupling KP07 shallow water and erodible sand on-GPU, feeding zero-readback Texture2DRD refraction, foam, and caustics."
visibility: "public"
---

# kanaworksai-hue/beach-sandbox

> 仓库地址：https://github.com/kanaworksai-hue/beach-sandbox · 审计版本：`kanaworksai-hue/beach-sandbox@c2c4607` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向图形程序员与 Godot 4 Forward+ 渲染管线开发者的**实时 GPU 浅水—沙地双向耦合参考实现**（非完整游戏工程）。在 `20.48 m × 20.48 m` 海湾沙盒中，水体每帧感知动态变化的地形床面，沙地则同时受水流冲刷、泥沙沉降、波浪拍击、渗透增湿与休止角滑坡驱动，天然涌现“湿润夯实沙堡墙抵御海浪 vs 干燥松散沙堆迅速坍塌”的物理差异（`scripts/sim/beach_sim.gd#L1-L20`、`README.md#L22-L38`）。
- **相比常规做法解决的关键痛点**：
  1. **消除动态地形上的浅水求解器负水深爆炸与虚假静水波**：严格采用 **Kurganov–Petrova 2007 (KP07)** 保正中心迎风有限体积格式（`KERNEL_STEP`），并通过 `KERNEL_BED` 用沙地 `4×4` 均值构造双线性连续床面并保持水深不变（`w = bc + h`），防止床面抬升/下挖时产生非物理水流或负水深（`shaders/compute/beach.compute#L148-L302`、`shaders/compute/beach.compute#L611-L647`）。
  2. **跨分辨率网格守恒双向传递**：沙地网格（`1024²`, `2 cm`）精度为水体网格（`512²`, `4 cm`）的 2 倍；沙→水通过 `2×2` 角点均值等价于 `4×4` 盒均值，水→沙通过 `[1 3 3 1]/4` 守恒上采样分配 `d_bed`，且悬沙 `hs` 作为水体第四守恒量随质量通量平流（`shaders/compute/beach.compute#L446-L464`、`shaders/compute/beach.compute#L615-L646`）。
  3. **零 GPU→CPU 全场回读的渲染耦合**：全部模拟与视觉纹理直接通过 `Texture2DRD` 绑定给空间着色器，包括植物/贝壳/海星（`prop.gdshader`）在顶点与阴影 Pass 中直接跟随沙面高度与法线倾斜，仅每 6 帧异步回读 `256²` 粗高度图供鼠标拾取（`scripts/sim/beach_sim.gd#L89-L91,L191-L195,L401-L406`、`shaders/render/prop.gdshader#L39-L66`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Godot `4.7`（`project.godot#L15` 指定 `Forward Plus` 渲染器，依赖主 `RenderingDevice` 计算着色器，不支持 `--headless` 与 Compatibility 后端，`scripts/main.gd#L81-L86`），核心逻辑为纯 GDScript + GLSL `#version 450` 计算着色器 + Godot 空间着色器（`.gdshader`/`.gdshaderinc`）。
- **关键目录树与职责划分**：
  - `scripts/sim/beach_sim.gd`：`BeachSim` 核心调度器（520 行），管理全部 `RenderingDevice` 资源、UBO 参数打包、双奇偶 UniformSet 乒乓切换、渲染线程同步调度与 `Texture2DRD` 零拷贝绑定。
  - `shaders/compute/beach.compute`：单文件聚合全部 16 个计算核（982 行），故意规避 `.glsl` 扩展名以防 Godot 自动导入为 `RDShaderFile`，由 `BeachSim._compile()` 注入 `#define KERNEL_<NAME>` 分核编译（`scripts/sim/beach_sim.gd#L12-L14,L214-L230`、`shaders/compute/beach.compute#L1-L3`）。
  - `scripts/sim/scenario.gd`：CPU 端生成初始海滩高度/湿度/压实度场（`cove` 海湾、`walls` 湿墙/干墙/沟渠、`conservation` 闭箱溃坝校验）。
  - `shaders/render/water.gdshader` / `terrain.gdshader` / `prop.gdshader` / `beach_common.gdshaderinc`：直接采样 `Texture2DRD` 的卡通化水体（折射、Beer-Lambert 吸收、天光 Fresnel、气泡泡沫）、沙地（湿度变色、高度场 AO、3 焦距焦散透镜）与道具贴地着色器。
  - `shaders/render/water_outer.gdshader` / `terrain_outer.gdshader` / `sky.gdshader` / `island.gdshader` / `cloud.gdshader`：外部解析海面（与计算边界同频 Eckart 色散波）与静态沙裙延伸，消除 `20.48 m` 模拟域边界接缝。
  - `scripts/main.gd`、`scripts/scene/{castle,props,cam_rig,shots,backdrop}.gd`：主场景控制、鼠标高度场射线步进与 12 步二分求交、沙堡建造序列、相机 Hermite 样条运镜与基准/守恒测试。

## 核心实现源码级剖析（附文件路径与行号）

1. **`RenderingDevice` 纹理精度分工、`Texture2DRD` 零拷贝与双 UniformSet 乒乓机制**（`scripts/sim/beach_sim.gd#L141-L279,L341-L415`、`shaders/compute/beach.compute#L41-L59`）：
   - **物理场 `RGBA32F` vs 渲染特效场 `RGBA16F`/`R16F`**：源码在 `_setup_rt()` 中并非全员半精度——为了避免浅水薄液膜与地形高差在多次子步进累加时被 FP16 量化抹平，核心物理状态 `_water[0..1]`（`512²`）、`_bed`（`512²`）、`_sand[0..1]`（`1024²`）、`_out[0..1]`（`1024²`）、`_fx[0..1]`（`512²`）全部使用 `DATA_FORMAT_R32G32B32A32_SFLOAT`（`_dbed` 为 `DATA_FORMAT_R32_SFLOAT`）；仅将纯视觉场的焦散梯度与焦散图 `_caus_grad`/`_caus_map`（`512²`）设为 **`DATA_FORMAT_R16G16B16A16_SFLOAT`（`rgba16f`）**，将泡沫粒子溅射图 `_foam_dots`（`2048²`）设为 **`DATA_FORMAT_R16_SFLOAT`（`r16f`）**（`scripts/sim/beach_sim.gd#L147-L180`、`shaders/compute/beach.compute#L41-L59`）。
   - **渲染线程隔离与零拷贝绑定**：`setup()`、`step()` 与 `free_rt()` 均通过 `RenderingServer.call_on_render_thread()` 投递到主渲染设备的渲染线程执行（`scripts/sim/beach_sim.gd#L137-L139,L333-L339`、`scripts/main.gd#L1040,L1056`）。初始化阶段将 `_water[0]`、`_bed`、`_sand[0]`、`_fx[0]`、`_foam_dots`、`_caus_map` 的 RID 直接赋给 `Texture2DRD.texture_rd_rid`（`scripts/sim/beach_sim.gd#L169,L191-L195`），渲染材质直接以 `sampler2D` 读取实时显存纹理，无中间纹理拷贝。
   - **双 UniformSet 奇偶乒乓与偶数子步约束**：`_compile()` 为每个计算核预建 `_sets[0][k]` 与 `_sets[1][k]` 两套 Descriptor Set，分别把 `binding 1`（`water_src`）与 `binding 2`（`water_dst`）绑定为 `[_water[0], _water[1]]` 与 `[_water[1], _water[0]]`（`scripts/sim/beach_sim.gd#L228-L245`）。`_step_rt()` 计算子步数 `n` 后强制 `n -= n % 2` 向下取**偶数**（`scripts/sim/beach_sim.gd#L344-L345`），保证水体子步循环结束时 `_parity` 回到 `0`（最新水体状态必定落在 `water_tex` 绑定的 `_water[0]`）。非水体多遍耦合（`FX`、`THERMAL_OUT/IN`、`EROSION`+`BED`）则通过 `rd.texture_copy()` 或末尾补一次 `BED` 来把最终态归位回 `_sand[0]` / `_fx[0]` / `_water[0]`（`scripts/sim/beach_sim.gd#L367-L400`）。

2. **Godot 4.7 KP07 GPU 浅水方程求解器、干湿边界保正与波浪边界**（`shaders/compute/beach.compute#L107-L122,L148-L369,L611-L647`）：
   - **守恒变量与斜率重构**：`water` 纹素存储 `(w = B + h, hu, hv, hs)`，即自由液面高程、X/Z 动量与悬沙浓度积。`slope4()` 用广义 `minmod3`（压缩参数 `theta = 1.3`）限制单元间梯度；`correctedW()` 依据东西/南北面高程 `B_minus`/`B_plus` 修正重构水位 `(wm, wp)`，消除干湿斜坡上的虚假水位梯度（`shaders/compute/beach.compute#L153-L180,L242-L255`）。
   - **KP07 通量与自适应去奇异化**：`faceFlux()` 计算干湿截断 `hL = max(wL - Bf, 0.0)`、特征波速 $a^\pm$ 与中心迎风通量 `(ap*FL - am*FR + ap*am*jump)/ad`（`shaders/compute/beach.compute#L182-L214`）。流速提取 `desing(h, hq, k4)` 采用 $\frac{\sqrt{2} h (hq)}{\sqrt{h^4 + \max(h^4, \kappa^4)}}$ 防止薄水层除以零，且在陡峭地形界面动态放大平滑阈值 `k4 = pow(max(kappa, 1.5 * |dB|), 4.0)`（`shaders/compute/beach.compute#L107-L110,L236-L240`）。
   - **源项离散、Manning 摩阻与干膜截断**：地形源项 `S` 使用界面水深均值 `-G * 0.5 * (hE + hW) * (BE_0 - BE_xm1) / DXW` 保证与通量离散严格静水平衡；积分时先更新水位，再对动量施加半隐式 Manning 摩阻 `(q + DT * R) / (1 + DT * fric)`（`n = 0.022`, `H_FRICTION = 3e-4`）；若水深 `hn < H_DRY (1e-5)` 则置零动量并保留悬沙待 `KERNEL_EROSION` 沉降；最后钳位最大流速 `vmax = 4.0 m/s`（`shaders/compute/beach.compute#L261-L300`）。
   - **造波松弛区与镜像固壁**：`KERNEL_BOUNDARY` 在南侧（`j < 2`）按 4 组 Eckart 色散关系波叠加潮位 `tide` 生成入射波，并在内侧 `relax = 50` 格内按二次衰减系数 `alpha = 0.06 * wgt^2` 吸收反射波；其余三边设为镜像反射边界，且底层沙网格外圈 4 个鬼单元通过 `sand_mirror()` 镜像内部地形，确保床面鬼单元与水面边界严格对称防漏水（`shaders/compute/beach.compute#L80-L88,L305-L369`）。

3. **沙地双向侵蚀耦合、毛细湿度扩散与两遍守恒热滑坡**（`shaders/compute/beach.compute#L124-L145,L372-L608`、`scripts/sim/beach_sim.gd#L383-L400`）：
   - **水→沙侵蚀与波浪拍击（`KERNEL_EROSION`）**：在 `h > WET_H (2 mm)` 处，挟沙能力 `cap = Kc * min(h, h_cap) * max(speed - v_crit, 0)^2`；侵蚀率 `erodibility(w, s)` 随松散度 `(1 - s)^3` 立方放大且干沙额外 `×1.5`；单帧单格侵蚀上限 `max_erosion = 4 mm`。干涸格将余留悬沙全数沉积（`dbed += sed; sed = 0`）。针对水下求解器无法作用于水面以上陡墙的问题，单独计算湿格向高处干格冲撞的 `impact(a, d, dir)`（对向两侧对称调用保证沙量守恒），并扣除渗透水量 `infiltration * (1 - sand_ws)`（`shaders/compute/beach.compute#L384-L442`）。
   - **保守上采样、湿度毛细与压实度演化（`KERNEL_SAND_APPLY`）**：使用 `[9, 3, 3, 1]/16` 核将粗网格 `d_bed` 守恒分配到 4 个细沙格；水下沙格以 `0.4/s` 增湿，水上沙格向海平面 `0.35 m` 毛细水位包络线松弛，同时进行 4 邻域侧向吸水扩散（松散沙 `12 cells²/s` vs 夯实沙 `1 cell²/s`，显式通量钳位 `<= 0.2` 防振荡）。沙柱强度 `strength` 受陡面高速水流、拍击与长期过饱和（`w > 0.9`）削弱，而在静水（`speed < 0.25`）下缓慢复压实至 `0.9`（`shaders/compute/beach.compute#L446-L520`）。
   - **两遍 Gather 滑坡与 Godot SPIR-V 避坑**：`THERMAL_OUT` 计算相对 8 邻域超出动态休止角 `max_tan(w, s) * (1 ± 0.15 jitter)` 的高度差并写入 `out1`/`out2` 流出量；`THERMAL_IN` 从 8 邻域汇总流入沙量，同时按厚度混合湿度与强度（滑坡沙强度打四折 `0.4 * in_s / in_amt`）。源码特别注明 Godot SPIR-V 编译路径拒绝 `OpVectorExtractDynamic`，因此 `THERMAL_IN` 用显式分支 `pick(vec4, int)` 替代向量动态下标（`shaders/compute/beach.compute#L523-L608`）。

4. **固定时间步长、算子分裂编排与 Compute 屏障**（`scripts/sim/beach_sim.gd#L333-L469`、`scripts/main.gd#L607-L654`）：
   - 主线程 `_process(delta)` 在交互模式钳位 `fdt = minf(delta, 1/30)`，固定/录制/测试模式锁定 `1/60 s`。
   - 渲染线程 `_step_rt()` 采用算子分裂：水体 `STEP+BOUNDARY` 以固定子步 `dt = 0.0014 s` 推进最多 `max_substeps = 16` 次（每帧约 12 次），而 `FX`、`PART`、`CAUS_*`、`EROSION`、`SAND_APPLY`、`THERMAL × 4`、`BED` 均按整帧 `frame_dt` 每帧执行一次。
   - 每次 `_dispatch_raw()` 在 `rd.compute_list_dispatch()` 后无条件插入 `rd.compute_list_add_barrier(cl)`（`scripts/sim/beach_sim.gd#L467-L468`），且在涉及 `rd.texture_copy()` / `rd.texture_clear()` / `rd.buffer_clear()` 时切分 `compute_list_end()` / `compute_list_begin()` 段（`scripts/sim/beach_sim.gd#L368-L401`）。

5. **水体着色、折射深度校验、Beer-Lambert 吸收与焦散/泡沫管线**（`shaders/render/water.gdshader#L57-L157`、`shaders/render/terrain.gdshader#L116-L147`、`shaders/compute/beach.compute#L706-L927`）：
   - **水体着色（注意：使用屏幕折射而非全屏 SSR）**：`water.gdshader` 将干格顶点压入沙下 `b - 0.03` 并在片元丢弃 `h < 0.8 mm`；法线由 `4 cm` 有限差分加 Vlachos 双相位流场法线 `flow_normal()` 合成；先以 `depth_tex` 线性深度校验偏移后的屏幕 UV `ruv` 是否击中前景物体（若 `refr_ld < frag_ld` 则回退 `SCREEN_UV`）来安全采样 `screen_tex`（按含气量 `aer` 切换 LOD 模拟浑浊）；透射率 `trans = exp(-absorption * h / max(nv, 0.35))` 实现红光快速衰减（`absorption = (5.0, 2.0, 1.3)`）并保底 `shallow_body = 0.18` 青色水体；反射采用手写 Schlick Fresnel 公式采样自定义 `sky_horizon`/`sky_zenith` 渐变并封顶 `max_reflection = 0.3`，且显式置 **`SPECULAR = 0.0`** 屏蔽 Godot 内置环境反射防止色彩过曝发白，在 `light()` 中另行计算 `pow(..., 2500)` 硬边缘卡通高光（`shaders/render/water.gdshader#L67-L157`）。
   - **GPU 泡沫粒子与光子溅射焦散**：`KERNEL_FX` 按涌浪破碎、Froude 数 `> 1.1` 水跃、前缘漫滩与陡坎撞击 4 类源在 262,144 粒子环形缓冲中生成气泡，`KERNEL_PART` 中点平流后非原子溅射进 `2048²` `R16F` `_foam_dots`，`foam_bubbles()` 近景阈值化出圆泡、远景 4-tap 足迹均值化防闪烁（`shaders/compute/beach.compute#L723-L839`、`shaders/render/beach_common.gdshaderinc#L48-L62`）。焦散在 `5.12 m` 周期环面上叠加 48 组色散波，由 `CAUS_SPLAT` 按 3 个焦距 `0.12 / 0.27 / 0.45 m` 做双线性定点 `atomicAdd` 溅射并经 `3×3` 帐篷滤波解析，沙地着色器再叠加 `26.6°` 旋转、低频噪声翘曲与水体实际曲率聚焦 `1 / (1 + f * lap)`（`shaders/compute/beach.compute#L842-L927`、`shaders/render/terrain.gdshader#L120-L146`）。

6. **画刷/道具/碰撞耦合与显存生命周期清理**（`scripts/sim/beach_sim.gd#L310-L326,L436-L448,L503-L520`、`scripts/main.gd#L570-L605,L1036-L1056`、`shaders/render/prop.gdshader#L39-L66`）：
   - **交互与道具耦合边界**：画刷 `dig`/`pile`/`stamp`（`KERNEL_BRUSH`）与倒水 `pour`（`KERNEL_POUR`）在主线程入队，于下一帧水体步进前修改 `sand_a` 或 `water_src` 并连跑两次 `BED` 保持水深不变（`scripts/sim/beach_sim.gd#L353-L362`）。鼠标拾取用每 6 帧异步回读的 `256²` `pick_heights` 做变步长射线步进 + 12 步二分精修（最大水平误差仅 `2.6 cm`）。注意工程**未接入刚体/动态碰撞体到浅水方程耦合**：贝壳、海星等道具仅在 `prop.gdshader` 顶点+阴影 Pass 中单向采样 `sand_tex` 并用 Rodrigues 旋转贴合沙面（`shaders/render/prop.gdshader#L39-L66`），不会被水流冲走，也不阻碍水流。
   - **安全清理顺序**：`free_rt()` 先将 6 个 `Texture2DRD` 的 `texture_rd_rid` 清空为无效 `RID()`，再依次释放 `_sets`、`_pipelines`、`_shaders` 与全部纹理/缓冲 RID；`main.gd` 在 `_quit()`、`_restart()`（`R` 键）及 `_exit_tree()` 通过 `_quitting` 守卫调用 `RenderingServer.call_on_render_thread(sim.free_rt)`，防止场景重载或退出时显存泄漏或引擎访问已销毁 RID（`scripts/sim/beach_sim.gd#L503-L520`、`scripts/main.gd#L1036-L1056`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **单文件多 `#define` 内核组织**：将 16 个紧耦合计算核写在同一个 `.compute` 文件（规避 `.glsl` 自动导入），共享所有结构体、UBO 布局与工具函数，消除跨文件 `std140`/`std430` 偏移漂移风险。
  - **渲染线程闭环与 `anim_time` 帧锁定**：将全局动画时钟 `anim_time` 由 `_process` 步长驱动而非 shader 内置 `TIME`，确保慢速逐帧离线录制（`--rec` / `--shots`）时焦散、天空云纹与水体波纹绝对平滑零抖动（`scripts/main.gd#L630-L631`、`docs/TECHNICAL.md#L268-L273`）。
  - **针对 Godot SPIR-V 的显式避坑**：不用动态下标访问 `vec4`，改用内联 `pick()` 辅助函数；不让 `Texture2DRD` 在未置空前释放底层 RID；偶次水体子步强制回归 `_water[0]` 避免材质读取错页。
- **局限、隐含假设与潜在坑点**：
  - **固定子步非自适应 CFL 与低帧率降速**：水体子步写死 `dt = 1.4 ms` 且上限 `max_substeps = 16`（`scripts/sim/beach_sim.gd#L25-L26`），一旦帧率跌破 ~45 fps，水面时间会慢于现实时间，而基于 `frame_dt` 的侵蚀/滑坡与单帧 `4 mm` 侵蚀封顶仍按渲染帧率结算（`README.md#L276`）。
  - **单层高度场与单一沙柱状态限制**：无法表现卷浪、飞溅或悬挑侵蚀，沙堡墙体内部与表层共享同一个 `wetness`/`strength`；且缺少床沙推移质（bedload），流出南边界松弛区的悬沙会永久损失（`README.md#L274-L278`）。
  - **湿干边界的微小体积漂移**：闭箱 60 s 溃坝测试中水量相对漂移 `+9e-5`（主要来自湿干边界 `max(hn, 0.0)` 截断），长时闭箱运行需定期校验或补偿（`README.md#L161,L281`）。
  - **强绑定 Forward+ 与桌面 GPU**：`RenderingServer.get_rendering_device()` 在 Compatibility/Web 与 `--headless` 下为 `null`，无法在纯 headless CI 中验证计算内核（`scripts/main.gd#L81-L86`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **Godot 4 `RenderingDevice` + `Texture2DRD` 多阶段计算模板**：直接复用 `BeachSim` 的“单 `.compute` 文件 + `#define KERNEL_*` 编译 + 双 `UniformSet` 奇偶绑定 + 偶数子步对齐 + `free_rt()` 先解绑 `Texture2DRD` 再释放 RID”脚手架，用于苔庭水波纹、反应扩散或动态雪地足迹模拟。
  2. **非侵入式道具贴地着色器（`prop.gdshader`）**：在任意高度场地形（地形侵蚀、雪地压缩、泥泞变形）上，直接复用顶点+阴影 Pass 采样高度图并用 Rodrigues 公式旋转法线对齐的方案，零 CPU 回读即可让植被/石块/装饰物始终贴合形变表面。
  3. **跨分辨率保守网格耦合与焦散光子溅射**：水/沙 `1:2` 分辨率下采用 `[9,3,3,1]/16` 守恒分配与 `4×4` 盒均值床面重构，以及 `CAUS_H → CAUS_SPLAT (atomicAdd) → CAUS_RESOLVE` 0.3 ms 实时焦散图管线，可直接移植至庭院池塘与浅溪场景。
- **关联 Pattern**：[godot-procedural-world-and-gpu-simulation](../patterns/godot-procedural-world-and-gpu-simulation.md)
