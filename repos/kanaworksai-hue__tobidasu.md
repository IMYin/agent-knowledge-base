---
title: "kanaworksai-hue/tobidasu"
date: 2026-11-27
repo: "kanaworksai-hue/tobidasu"
commit: "b3edd8f"
tags:
  - godot
  - godot-plugin
  - 2d-to-3d
  - tilemap
  - diorama
  - camera-projection
  - procedural-mesh
summary: "面向 Godot 4.7+ 的纯 GDScript 2D TileMapLayer 转 3D 立体微缩景插件，在单个 ArrayMesh 中同时编码 2D 平面坐标与 3D 立体目标（含折叠铰链墙、斜面屋顶、逐像素回转体素树、花草/水体/洞口），借助着色器插值与 tile 级防溢色稳定像素滤镜实现零跳变 2D ⇄ 3D 动画切换。"
domain: "frontend"
verdict: "单网格双坐标编码加防溢色滤镜，2D瓦片无缝折成3D微缩景"
summary_en: "Godot 4.7+ pure-GDScript plugin encoding 2D and 3D coords in one ArrayMesh for seamless shader-driven TileMapLayer diorama transitions."
visibility: "public"
---

# kanaworksai-hue/tobidasu

> 仓库地址：https://github.com/kanaworksai-hue/tobidasu · 审计版本：`kanaworksai-hue/tobidasu@b3edd8f` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Godot 4.7+ 像素风 2D 游戏开发者与动画创作者的纯 GDScript 插件（`addons/tobidasu/plugin.cfg`）。无需手动建模或外部资产，直接读取现有 `TileMapLayer` 与 `Sprite2D`/`AnimatedSprite2D`，生成可交互、可运行时在“像素精确 2D 俯视图”与“3D 立体微缩景观（Diorama）”间平滑往返弹出的三维场景（`README.md#L21-L58`、`addons/tobidasu/tobidasu_3d.gd#L1-L12`）。
- **相比常规做法解决的关键痛点**：
  1. **告别 2D 地图与 3D 模型两套资产切换时的画面跳变**：将“2D 平面坐标（`VERTEX`）”与“3D 目标坐标（`CUSTOM0.xyz`）”编码进**同一个 `ArrayMesh`**，使 `pop = 0`（`shade = 0`）时渲染出的每一个像素严格对齐原 2D `TileMapLayer`（`addons/tobidasu/tobidasu_builder.gd#L6-L18`、`addons/tobidasu/tobidasu_pop.gdshader#L119-L148,L275-L276`）。
  2. **无需美术重绘即可还原 3/4 俯视角像素语义**：针对常见像素图块（地形、房子立面与屋顶、3/4 视角树木/鸟居/石灯笼、水塘、花卉草簇、水井/隧道口），仅凭 `TobidasuRule` 规则与像素亮度/颜色连通域即可自动完成折立铰链、山形屋顶、回转像素体素化与地下基础土层生成（`addons/tobidasu/tobidasu_rule.gd#L8-L130`、`addons/tobidasu/tobidasu_builder.gd#L929-L1589`）。
  3. **消除透视视角下像素图集的跨格溢色与远景闪烁**：通过向图块中心回缩 `UV_INSET = 0.02` px、在片元内按 `v_tile` 硬钳位 UV，以及结合 `dFdx/dFdy` 与分块生成盒滤波 mipmap 的 `texel_stable_rect()`，兼容 Forward+ 与 Web/Compatibility 渲染器（`addons/tobidasu/tobidasu_builder.gd#L679-L687`、`addons/tobidasu/tobidasu_pop.gdshaderinc#L45-L72`、`addons/tobidasu/tobidasu_3d.gd#L479-L492`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 GDScript + Godot Spatial Shader（`.gdshader` / `.gdshaderinc`），声明兼容 Godot `4.7+` 以及 Forward+ / Compatibility（Web）双渲染后端（如用 CPU 积分图烘焙 `R8` 高度场 AO 替代屏幕空间 SSAO，`addons/tobidasu/tobidasu_builder.gd#L1601-L1653`）。
- **关键目录树与职责划分**（注：仓库内**不包含**展示视频中的演示场景文件，见 `README.md#L61,L163`）：
  - `addons/tobidasu/plugin.cfg` & `plugin.gd`：注册编辑器底部 **Tobidasu** 面板（`TobidasuPanel`），监听节点选择（`Tobidasu3D` 或 `TileMapLayer`）并注入 `EditorUndoRedoManager`。
  - `addons/tobidasu/tobidasu_3d.gd`：`Tobidasu3D` 主节点（492 行），管理 `ArrayMesh` 与材质构建、移动部件跟随（`follow`）、2D 精灵立体立牌（`sprites`）、局部夜间灯光（`set_lights`）及全链路参数同步。
  - `addons/tobidasu/tobidasu_builder.gd`：`TobidasuBuilder` 核心几何构造器（2,453 行），负责多层像素光栅化、Chamfer 距离穹顶、贪心顶面/侧面网格合并、建筑折立/屋顶/Cross-Gable、3/4 视角回转体素树、花草、程序化水井/隧道口、高度场 AO 与夜景窗格掩码生成。
  - `addons/tobidasu/tobidasu_rule.gd` & `tobidasu_rule_set.gd`：10 种弹出模式资源定义及与 `TileSet` 自定义数据层（`tobidasu_mode` / `tobidasu_height` / `tobidasu_offset`）的优先级合并逻辑。
  - `addons/tobidasu/tobidasu_panel.gd`：编辑器/运行时图集刷子标注面板，支持左键涂刷、右键擦除、中键吸管与撤销重做。
  - `addons/tobidasu/tobidasu_pop.gdshader` & `tobidasu_pop.gdshaderinc`：核心 `2D ⇄ 3D` 顶点动画插值（直线、铰链 `pop_hinge`、随动屋盖 `pop_lid`）、`texel_stable` 稳定像素采样、风吹摇摆、云影、岩层/土壤纹理与夜间发光。
  - `addons/tobidasu/tobidasu_billboard.gdshader` & `tobidasu_water.gdshader`：角色立牌 Y 轴公告板（带最小俯仰可见角约束）与网格对齐半透明水面波纹着色器。
  - `addons/tobidasu/tobidasu_critters.{gd,gdshader}` & `tobidasu_wires.{gd,gdshader}`：纯顶点/片元着色器驱动的 8 种生态粒子（蝴蝶、萤火虫、落叶、蜜蜂、蚂蚱、锦鲤、雪花、烟雾 `MultiMesh`）与抛物线垂度电线/索道丝带。

## 核心实现源码级剖析（附文件路径与行号）

1. **双态顶点编码与 10 类规则驱动的像素高度场重建**（`addons/tobidasu/tobidasu_builder.gd#L6-L18,L377-L645`、`addons/tobidasu/tobidasu_rule.gd#L8-L19`）：
   - **单一双态网格布局**：每个顶点同时携带 `VERTEX`（2D 平面位置，各图层按 `FLAT_EPS * layer` 微阶梯错开防 Z-fighting）与 `CUSTOM0.xyz`（3D 目标位置）、`CUSTOM0.w`（空间波纹延迟 `delay_at(x, z)`）、`CUSTOM1.xyz`（3D 法线）、`CUSTOM1.w`（侧面深度或屋盖墙高）、`COLOR`（门洞填充标志、内侧方向编码、几何体 `kind / 8`、墙行数 `rw / 8`）以及 `CUSTOM2`（树木风吹根部枢轴或井桶升降参数）（`addons/tobidasu/tobidasu_builder.gd#L6-L18,L667-L702`）。
   - **多图层光栅化与语义分流**：`_rasterize_layer()` 遍历全部 `TileMapLayer` 的有效单元格，先解析旋转/翻转位（`_cell_flip`），按 `TobidasuRuleSet.find_rule_for_tile()` 匹配规则或 `TileSet` 自定义图层覆写（`tobidasu_rule_set.gd#L42-L70`）。`ROOF`/`WALL`、`TREE`、`PROP` 抽离为独立构造集合；地面层与堆叠层（`BLOCK` / `LUMA` / `DOME` / `WATER`）逐像素（`alpha >= 0.5`）写入全局像素缓冲（`_w × _h`），当 `stack_on_below` 开启时叠加下层高度（`tobidasu_builder.gd#L409-L532`）。
   - **轮廓压低、下沉描边与 Chamfer 穹顶**：`BLOCK`/`DOME` 模式检测暗色外轮廓像素（`luma < outline_luma` 且邻接透明或地图外）保持在 `outline_height = 0.03`，避免暗边形成细黑柱；`sink_colors` 匹配像素按 1–3 圈 BFS 距离坡度下沉；`DOME` 模式以 `group_key()` 区分连通域并通过**双向扫描 Chamfer 距离变换**计算每个像素到边界的距离，按 $(d / r)^{\text{exp}}$ 隆起为圆润灌木或尖顶圆锥（`tobidasu_builder.gd#L469-L627`）。

2. **贪心合并顶面、逐像素边界侧墙扫面与 UV 防溢色工程**（`addons/tobidasu/tobidasu_builder.gd#L679-L687,L721-L925`、`addons/tobidasu/tobidasu_pop.gdshaderinc#L45-L72`、`addons/tobidasu/tobidasu_pop.gdshader#L146-L148,L174-L178`）：
   - **单 Tile 内贪心矩形合并与接缝微叠**：`_emit_top_faces()` 在每个 `tile_px × tile_px` 图块内通过 `_grow_rect()` 贪心合并同图层、同 `PX_WATER` 标志、同高度（`|Δh| < 1e-5`）的像素矩形为单个 Quad，并向外扩展 `SEAM_OVERLAP = 0.0015` 格以彻底掩盖 T 型接缝针孔（`tobidasu_builder.gd#L721-L789`）。
   - **X/Z 像素边界侧墙游程合并**：`_emit_side_faces()` 沿垂直（`0.._w`）与水平（`0.._h`）像素边逐线扫描，只要相邻两像素高度差 `> 1e-5` 且属性键 `[hi_h, lo_h, dir, layer, tile_xy, wall_kind]` 一致，即合并为一条侧墙 Quad（2D 态退化为贴边零宽度共线面）。地图边缘自动标为 `KIND_SOIL`/`KIND_SOIL_CLIFF`，片元着色器据此在 `v_h3 < 0` 处渲染分层泥土切面或在落差 `>= 0.15` 处渲染层状岩石（`tobidasu_builder.gd#L817-L925`、`tobidasu_pop.gdshader#L205-L221`）。
   - **防图集串色三重保险**：① 几何端 `_quad()` 将四角 UV 向面心回缩 `UV_INSET = 0.02` px，避免顶点落在图块接缝线上；② 顶点端通过 `atlas_grid` 计算出面所属图块起点 `v_tile`（`flat vec2`）传给片元；③ 片元端用 `clamp(UV * ts_f, v_tile + 0.5, v_tile + tile_px - 0.5)` 锁定采样在当前图块半像素内，彻底防止开启 MSAA 时边界外插采到邻格透明像素并被误判为夜景亮窗/门洞；④ `texel_stable_rect()` 用 `dFdx/dFdy` 在近处保持 1 屏幕像素硬边抗锯齿、在远处基于 `_mipmapped()` 预生成的 RGBA8 盒滤波 mipmap 采样且同样钳位在 `[lo+s, hi-s]` 之内（`tobidasu_builder.gd#L679-L687`、`tobidasu_pop.gdshader#L81-L85,L146-L148,L174-L178`、`tobidasu_pop.gdshaderinc#L45-L64`）。

3. **建筑折立状态机、3/4 视角回转体素树与程序化模板**（`addons/tobidasu/tobidasu_builder.gd#L929-L1589,L1659-L1704,L2064-L2406`）：
   - **建筑铰链折立（`ROOF` + `WALL`）**：4-连通聚类建筑矩形，`wall_top` 上方为屋顶、`wall_top..cy1` 为墙体。墙面正面（`KIND_HINGE`）和通过 `_folded()` 压平在墙前的两侧墙/山墙三角面在 `pop` 动画中绕地面铰链线旋转 `90°` 立起（`pop_hinge`）；屋顶面（`KIND_LID`）在山脊线处劈分为前后两坡并借助 `pop_lid()` 同步追踪正在圆弧上升的立面顶端（`tobidasu_builder.gd#L1028-L1163`、`tobidasu_pop.gdshaderinc#L23-L36`）。`gable = true` 的 `"^"` 屋脊图块会被切分为 5 片三角面，使平面的小山墙三角区域精确折成前向立面（`tobidasu_builder.gd#L1176-L1215`）。`wall_recess` 支持底层内缩形成骑楼/雁木回廊；`_mark_windows()` 从图块边界向内洪水填充匹配 `glow_colors`，仅将**未触及边界的封闭窗格**写入 `glow_mask.r` 用于夜间自发光，墙体透明孔洞（`COLOR.r = 1`）则在 3D 中填充为暗色门洞并在夜间透出室内暖光（`tobidasu_builder.gd#L1659-L1704`、`tobidasu_pop.gdshader#L183-L189,L258-L274`）。
   - **3/4 视角回转像素体素树（`TREE`）**：将所有 4-连通非暗边像素团按像素行聚为切片，计算每行跨度中心与半径（或在图块边界截断处推算被遮挡半树中心，支持 `tree_layers` 叠层、`tree_square` 方柱塔楼、`tree_runs` 多烟囱分枝、`tree_frame` 镂空铁塔仅生成前后 1px 薄片及 `tree_dome` 蘑菇顶盖衰减），通过 `_z_uncovered()` 剔除被相邻体素遮挡的内部侧面后生成封闭 3D 体素。所有像素面在 `pop = 0` 时正交压平回原像素坐标，而底层原图块作为 `_emit_sunk_tile()` 在 `pop = 1` 时沉入地下以在 2D 下保留暗色描边（`tobidasu_builder.gd#L1258-L1589,L2036-L2060`）。
   - **植物与模板对象**：`bloom_colors` 将地面花朵色块抬升为带 1px 茎柱的飘浮花冠并用周围草色填补下方地面（`tobidasu_builder.gd#L1916-L2025`、`tobidasu_pop.gdshader#L231-L250`）；`tuft_colors` 生长为像素草叶并按 `tuft_extra` 在空白处生成平面对角坍缩为点的纯 3D 草丛；`PROP` 内置双格水井（带 `CUSTOM2.w < 0` 周期升降打水桶）与石砌拱门隧道口（按最暗色彩列自动定位洞口并生成带烟熏与拱顶石像素的垂直立面）（`tobidasu_builder.gd#L2102-L2352`）。

4. **`2D ⇄ 3D` 动画管线、立牌防压扁约束与相机投影策略**（`addons/tobidasu/tobidasu_3d.gd#L281-L475`、`addons/tobidasu/tobidasu_pop.gdshaderinc#L1-L72`、`addons/tobidasu/tobidasu_billboard.gdshader#L23-L43`、`README.md#L87`）：
   - **波浪延迟与缓动**：`delay_at(x, z)` 按距地图中心椭圆距离（Z 轴乘 `1.3`）加轻微正弦扰动生成 `0..1` 连续延迟（确保相邻面在弹出瞬间严丝合缝）。着色器内 `pop_progress()` 取滑窗 `window = 0.35` 后经 `ease_out_back(k)`（`overshoot = 1.6`）弹性弹出；所有纯 3D 效果（风吹弯曲 `v_fx`、高度场 AO、云影、亮窗、草丛/花朵、生态生物 `TobidasuCritters`、电线 `TobidasuWires`、水面透明化 `v_show`）都在 `pop → 0` 时平滑归零，保证 2D 视图像素零污染（`addons/tobidasu/tobidasu_pop.gdshader#L119-L144,L227-L274`、`addons/tobidasu/tobidasu_water.gdshader#L25,L39-L41`）。
   - **相机投影边界说明**：经源码全量核验，`addons/tobidasu/` 插件内部**不包含**任何 `Camera3D` 控制或自动投影切换代码；相机过渡由外层场景脚本自管。`README.md#L87` 给出的配套相机契约是：**`pop = 0` 时使用正交俯视相机对齐像素网格，随着 `pop` 升至 `1` 切换/推拉为同等取景框的透视相机并同步俯仰倾斜**（若需完全无跳变 Dolly-Zoom 衔接，通常需在极小初始 FOV 透视与正交投影间用 `distance = ortho_size / (2 * tan(fov/2))` 对齐视口宽高）。
   - **角色立牌（`Sprite2D`/`AnimatedSprite2D`）防边缘消失机制**：`Tobidasu3D._update_cards()` 每帧提取精灵当前帧/图集区域及翻转状态并平滑插值脚下地形高度 `ground_y`；`tobidasu_billboard.gdshader` 将卡片绕脚底从平躺转至 Y 轴面向相机，但显式计算相机仰角 `t = asin(normalize(cam - base).y)` 并限制站立倾角 `a <= PI - asin(min_facing) - t`（默认 `min_facing = 0.6`），防止当俯视相机尚未降下、而卡片已先垂直立起时退化成看不见的细线（`addons/tobidasu/tobidasu_billboard.gdshader#L33-L42`）。

5. **移动部件跟随（`follow`）、纯顶点生态 `MultiMesh` 与垂度线缆**（`addons/tobidasu/tobidasu_3d.gd#L85-L108,L288-L322`、`addons/tobidasu/tobidasu_critters.gd#L90-L278`、`addons/tobidasu/tobidasu_wires.gd#L45-L118`）：
   - **移动载体跟随（列车/缆车）**：子 `Tobidasu3D` 设置 `follow` 指向主地图并绑定移动中的小 `TileMapLayer`；`_update_follow()` 实时把相对 2D 变换映射为主地图网格坐标，复用主地图中点的 `pop_curve()` 高度与 `delay_override` 同步弹出（`follow_ground = false` 时截断 `e <= 1.0` 禁止缆车过冲反弹），并设置 `clip_rect` 裁切进出隧道或地图边界的网格（`addons/tobidasu/tobidasu_3d.gd#L288-L322`、`addons/tobidasu/tobidasu_pop.gdshader#L179-L181`）。
   - **零物理/零 CPU 更新生态动画**：`TobidasuCritters` 仅用单个 `MultiMeshInstance3D` 驱动每种生物（蝴蝶双翼、萤火虫、落叶、蜜蜂、蚂蚱、锦鲤、雪花、烟雾），除 `smoke` 源在出生周期更新实例变换外其余全在 `tobidasu_critters.gdshader` 顶点着色器按 `TIME` 驱动（`addons/tobidasu/tobidasu_critters.gd#L210-L248`、`addons/tobidasu/tobidasu_critters.gdshader#L74-L194`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **2D/3D 双几何状态同构**：在同一 `ArrayMesh` 顶点属性里同时携带 `VERTEX`（2D）与 `CUSTOM0`（3D），彻底消除切换模型时的资源替换闪烁与节点对齐误差，且可随时停在任意中间态 `pop ∈ (0, 1)`。
  - **兼容性优先的程序化细节（AO + 稳定像素）**：不依赖 Forward+ 专属的屏幕空间 SSAO 或计算着色器，而是用 CPU 积分图（Summed-Area Table）在 $O(W \cdot H)$ 时间内烘焙高度场 AO（`tobidasu_builder.gd#L1632-L1653`），加上 `texel_stable_rect` 的解析导数抗锯齿，让桌面与 WebGL/Compatibility 呈现效果高度一致。
  - **TileSet 原生自定义数据无侵入标注**：将刷子标签直接存入 `TileSet` Custom Data Layers 并广播至所有翻转替代块（alternatives），集成 `EditorUndoRedoManager`（`tobidasu_panel.gd#L254-L280`）。
- **局限、隐含假设与潜在坑点**：
  - **全量 GDScript CPU 重建，无局部增量更新**：每次修改单个 TileMap 格子都需调用 `Tobidasu3D.build()` 在主线程重建整张网格、`ao_image` 与遮罩（`tobidasu_3d.gd#L141-L195`、`README.md#L138`），大图层实时地形破坏会触发卡顿。
  - **图集与美术假设强耦合**：要求同一 `Tobidasu3D` 下图块尺寸统一（`tile_px` 取自首个图层）、建议使用 `16 px` 且按 2 的幂对齐的图集（`README.md#L139`）；且 `prop: "well"` 硬编码写死了 `tile_px == 16` 与未翻转假设，甚至注释直接指向 Kenney Tiny Town 特定像素布局（`tobidasu_builder.gd#L2077,L2095-L2126`）。
  - **建筑拓扑与精灵旋转限制**：建筑仅支持矩形包围盒且必须呈现“屋顶行在上、立面行在下”的排布（不支持 L 型、四坡攒尖顶或斜向建筑，`README.md#L135`）；`_update_cards()` 注释明确不支持旋转过的 `Sprite2D`（`tobidasu_3d.gd#L407`），且不支持角色物理碰撞。
  - **时钟源不统一隐忧**：`Tobidasu3D.anim_clock`（水井）与 `TobidasuCritters._smoke_clock`（烟雾）走 `_process(delta)` 累加，而风吹植物、云影、水面波纹与其他 7 种生态粒子均直接读取着色器全局 `TIME`（`tobidasu_pop.gdshader#L93,L167`、`tobidasu_water.gdshader#L24,L43`、`tobidasu_critters.gdshader#L86`），若做时间缩放或离线固定帧率录制需自行替换为全局 Uniform。
  - **高顶点密度风险**：`TREE` 模式（逐像素体素框）与逐像素边界侧墙在复杂地图上会产生可观的 Quad 数量，在移动/Web 端受限于三角面预算。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **像素图集无溢色与防远景闪烁管线（`texel_stable_rect` + `v_tile` clamp）**：任何 3D 像素风场景（如地面苔藓贴图、像素牌匾、粒子图集）均可直接复用 `tobidasu_pop.gdshaderinc#L45-L64` 的 `dFdx/dFdy` 像素边缘插值 + 预生成分块 RGBA8 mipmap + `v_tile` 硬钳位方案，兼顾近景锐利与远景零摩尔纹。
  2. **双几何态 Morph-in-Shader 模式**：若未来需要在平面手绘平面图/文字卡片与 3D 立体景物之间做无缝弹出过渡，可复用 `VERTEX`（初态）+ `CUSTOM0/CUSTOM1`（终态）+ 空间中心波纹延迟 `delay_at()` + `ease_out_back` 滑窗模型。
  3. **2D 立牌视角保底机制（`min_facing`）**：凡是在俯视切换至平视运镜中使用的 2D 纸片立牌（人物、灯笼、苔藓牌），均可复用 `tobidasu_billboard.gdshader#L33-L42` 的相机仰角自限位角公式，防止卡片转至视角切线方向而瞬间“变纸片消失”。
- **关联 Pattern**：[godot-procedural-world-and-gpu-simulation](../patterns/godot-procedural-world-and-gpu-simulation.md)
