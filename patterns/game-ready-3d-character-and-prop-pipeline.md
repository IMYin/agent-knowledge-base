---
title: "游戏可用 3D 角色与道具工程化全链路管线（Game-Ready 3D Character & Prop Pipeline）"
date: 2026-12-04
tags:
  - pattern
  - blender
  - 3d-character
  - rigging
  - uv-unwrapping
  - pbr-baking
  - mcp
  - fbx
  - unreal-engine
  - unity
sources:
  - "../repos/ProfRino__Blender-MCP-Assembly-Skill.md"
  - "../repos/Tencent-Hunyuan__Hunyuan3D-2.md"
  - "../repos/artellblender__springbones.md"
  - "../repos/danielboxer__UVgami.md"
  - "../repos/EL4CTEO__blender-skills.md"
  - "../repos/wrong-nebula__forma.md"
summary: "打通“可尺量硬表面纯代码测绘装配 vs 有机角色多视图裸模生成”分流路由、Blender 四路 Agent/MCP 协同、无头清洗/UVgami 展平/单图集 PBR 合批、分件零渗透刷皮与披风弹簧骨物理、四项动作数值 QA 及 Unity/Roblox FBX 与 Unreal PSK/PSA 往返导出的端到端游戏 3D 资产工程规范。"
domain: "multimodal"
verdict: "硬表面代码测绘、UVgami 合批与零渗透刷皮 3D 规范"
summary_en: "Routes hard-surface props to code and organic characters to generators, automating UVgami PBR baking, spring-bone rigging, and FBX/PSK exports."
visibility: "public"
---

# 游戏可用 3D 角色与道具工程化全链路管线（Game-Ready 3D Character & Prop Pipeline）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要为 Unity、Unreal Engine、Roblox 或 WebGPU/Three.js 批量交付低 Draw Call、可绑定动画、无破面且跨平台尺度一致的游戏级 3D 道具、模块化建筑与角色资产，并要求将单资产边际成本压在 `$0`（道具/本地角色）至 `$0.20–$0.60`（商业多视图角色裸模）。
  - 需要将 Agent（Claude Code / MCP）的试错能力与可重复执行的无头 Blender Python 流水线结合，彻底规避“手工修模不可复现、绑骨拉丝、Blender 4.x/5.x 动画 API 断代、引擎导入丢动作或四元数镜像翻转”等顽疾。
- **什么时候不该用（过度设计信号）**：
  - 若需求仅是单视角静态 2D 概念图、不可变形的远景极简占位块或纯展示性白模截图，无需引入完整骨骼隔离、图集合批、动画数值 QA 与跨引擎往返验证管线。

## 问题本质

- 独立游戏与 AIGC 3D 生产中最常见的五大失真根因并非“模型不够聪明”，而是几何/绑定/引擎契约缺失：
  1. **透视盲猜与长宽压扁**：把带透视的 AI 图交给代码建模会产出“空中漂浮方盒子”；把规整长方体建筑/枪械扔给 Image-to-3D 会被压成近似正方形底面并抹除细电线与文字 Logo。
  2. **AI 融合壳体引发的权重撕裂**：多视图生成器导出的是一体闭合壳（Fused Shell），直接套用自动权重或跨部件平滑权重会让手部骨骼渗入大衣/披风下摆，抬手即拔出尖刺。
  3. **高密白模与多材质 Draw Call 悬崖**：原始生成网格动辄 `400k–1.97M` 面且含大量未合并 UV 接缝重顶点与碎片贴图；未做 `3k` 群演 LOD 时同屏 `238` 个 `40k` 角色会跌至 `9 fps`。
  4. **插件运行期状态与无头批处理的隐性冲突**：`UVgami` 依赖 `bpy.app.timers` 在 `blender -b` 下静默空跑；`springbones` 与 `camera_shakify` 若不在导出前做视觉关键帧烘焙，进引擎后披风/抖动完全失效。
  5. **Blender 4.x/5.x 断代与引擎坐标系陷阱**：4.0 移除 `bone.layers`、5.0 移除 `action.fcurves` 转向 Slotted Actions；FBX 开启 `Apply Transform` 或未推入 NLA Strip 会损毁骨架与丢失动画，而 Unreal `.psk/.psa` 对根骨与子骨要求截然相反的四元数共轭规律。

## 标准解法与最小实现骨架

### 1. 生成路由分流与纯代码硬表面测绘装配（Route Split & Code-First Prop Assembly）

> **核心分流铁律**：能用尺子量出来的硬表面物件（枪械、载具、家具、箱体、电线/Logo、建筑）全走 **`$0` 纯代码**；只有需要雕塑的有机生物与英雄角色才走 **空手 A-pose 多视图裸模生成器 + Blender 后处理**。

#### A. 纯代码硬表面装配协议（`parts.json` + 连接图五铁律）

1. **正交参考图与前置坐标表**：生成无透视、平光、纯白背景、等比例的 `front` / `side` / `top` 正交蓝图（多图拼合须裁为独立文件），在生成任何网格前先提取 **`parts.json`**（记录各部件沿主轴的起止 cm、宽高与附着父件）并经人工确认；复杂道具采用 `CLAUDE.md` 固化全局规范 + **“一提示词一部件”独立新会话** + `768 px` 同视角并排对照（每部件 `<= 3` 轮修复）。
2. **连接图（Connection Map）与 [`ProfRino/Blender-MCP-Assembly-Skill@afad3b1`](../repos/ProfRino__Blender-MCP-Assembly-Skill.md) 五条几何铁律**：
   - **铁律 1 — 立方体锁定 `size=2`**：调用 `bpy.ops.mesh.primitive_cube_add(size=2)` 使局部顶点落在 `±1`，从而让 `obj.scale = (sx, sy, sz)` **直接等于各轴真实世界半展幅（Half-Extent）**，消除 `0.5` 倍数心算错误。
   - **铁律 2 — 禁止对斜向圆柱做 XYZ 欧拉旋转**：非竖直/轴对齐的一切有向杆件、斜撑与管线一律采用世界空间正交基 `make_beam(name, start, end, hw, hh)` 直接构造 `bmesh` 顶点与面——当 `|fz| >= 0.99`（近乎平行世界 Z 轴）时将参考上轴从 `(0, 0, 1)` 切换为 `(1, 0, 0)` 防叉乘退化，并显式调用 `bmesh.ops.recalc_face_normals`。
   - **铁律 3 — 循环内原地烘焙缩放**：每次 `obj.scale = (...)` 后必须**紧跟在循环体内**执行 `bpy.ops.object.transform_apply(scale=True)`，防止后续创建操作切换 `active_object` 导致漏应用；针对特定 Blender 版本 `transform_apply(scale=True)` 会连带将 `obj.location` 翻倍的缺陷（见 `seehiong/blender-mcp-bridge@e1cdb2c` `primitives.py#L610-L623`），需先暂存并清零 `obj.location`、应用缩放后再恢复位置。
   - **铁律 4 — 评估态包围盒反推与三轴 `>= 5 mm` 重叠审计**：禁止凭记忆硬编码跨接件长度，必须通过 `evaluated_depsgraph` 实时读取邻件包围盒极值反推跨度；拼接审计必须覆盖 **X/Y/Z 三轴全部 AABB 相交**且在连接轴满足 `>= 0.005 m`（`5 mm`）物理嵌入（修补原单轴 `verify_overlap` 的投影假阳性盲区与未评估原始网格盲区）。
   - **铁律 5 — Subsurf 内缩预补偿 `10%–15%`**：Catmull-Clark 细分修改器会向内拉缩边界（如 `0.30 m` 方块在 Level-2 后缩至 `~0.26 m`），细分前须将目标跨度乘以 `1.10–1.15` 预伸长，或对承重接缝改用不改变跨度的 `Bevel` 修改器（`2 mm, 1 segment`）；切忌对机械硬表面无条件全网格 `shade_smooth()`。
3. **纯 Rust 毫秒级硬表面快车道（[`wrong-nebula/forma@d968380`](../repos/wrong-nebula__forma.md)）**：
   - 对于精确尺寸的机械件、箱体/壳体、带孔法兰、齿轮、螺纹、管件、器皿与基础建筑灰盒（Blockout），无需启动 `953 MB` 的无头 Blender：可通过独立子进程调用 **`forma` CLI / `npx -y forma-3d` / `forma-mcp`**（`~1.7 MB` native / `~0.8 MB` WASM，4 工具 `723 tokens` MCP）。
   - 用声明式 `Forma-Pipe` + 语义选择器（`vertical`、`top_rim`、`outer_rim`、`top`、`sides`）替代易碎的 `bpy` 整数索引；默认 `strict_manifold` 自动回滚非流形破面；内置 `clearance(a, b)` 与 `section(part, z)` 做数值验收，`~4 ms` 零 GPU 输出 4 视图 `.png` 预览与矢量 `.svg` 蓝图，再导出 `.glb` 进入引擎或 Blender 做后续材质/烘焙。
   - **硬边界与合规红线**：① `GPL-3.0-or-later` 强传染许可，**严禁静态链接 `forma-core` 或将 `forma.wasm` 打包进闭源商业代码**，只允许作为外部 CLI/MCP 子进程消费输出资产；② 无骨骼绑定、无动画/NLA、无高到低 `EMIT`/法线烘焙与复杂节点材质，`.step` 为平面多面体而非 NURBS，复杂装配/程序化微结构与所有 Track B 有机角色仍走无头 Blender。
4. **程序化护甲与表面微结构补充**：
   - `nortikin/sverchok@2c65d4a`：适合需要参数化联动的机械锁链、建筑重复构件与拓扑阵列。通过剥离 `Reroute`/`Wifi`/静音节点构造纯拓扑 `graphlib.TopologicalSorter` 局部增量 DAG，几何数组驻留 Python 堆内存 `socket_data_cache` 绕开 Blender RNA/Undo 序列化瓶颈，以 `0.15 s` 帧预算定时器协程切片配合暂停 GC 与 `SKIP_UPDATE` 防重入，支持 5 种列表匹配（`SHORT`/`CYCLE`/`REPEAT`/`XREF`/`XREF2`）与无 `bpy.ops` 的 `BMesh`/`NumPy`/`Numba` 生成器。
   - `alessandro-zomparelli/tissue@896cc8e`：适合往角色胸甲、衣饰曲面平铺鳞片/铆钉/蜂窝甲片。其 `PATCH` 模式回溯 `SUBSURF`/`MULTIRES` 粗糙控制笼定位细分后规则 `[n, n]` 子栅格，经 `np_lerp2` / `@njit` 双线性插值、自适应厚度、`ARRAY` + `foreach_set` 零拷贝实例化，同步传递原网格**顶点组与形态键**；另提供非破坏式 `dual_mesh_tessellated` 与边界挤出保护的经典 `dual_mesh`，以及基于 `frame_change_post` 图拉普拉斯的各向异性 Gray-Scott 反应扩散纹理/权重生成。

#### B. 有机角色多视图生成路线与合规选型

- **输入设定表强制双铁律**：角色设定图必须为**空手（`EMPTY HANDS`，禁持武器/提灯防与手指焊死）、`A-pose`（双臂下垂约 `45°` 留出腋下布线）、平光灰/白底正交多视图**；严禁镜像伪造另一侧视图（会翻转斜挎肩带），并与生成槽位（`front / left / back / right`）严格一致（左右槽位错位会在后脑勺长出第二张脸；单正视图会脑补多余尾巴/肢体）。
- **生成底座对比决策**：

| 路线 | 典型代表（`owner/repo@sha`） | 成本 / 显存 / 速度 | 几何与贴图特点 | 硬性限制与工程取舍 |
|---|---|---|---|---|
| **本地两阶段开源生成** | [`Tencent-Hunyuan/Hunyuan3D-2@f8db630`](../repos/Tencent-Hunyuan__Hunyuan3D-2.md) | `$0`；仅 `shapegen` 最低 `6 GB` VRAM，Shape+Paint 全链路需 `16 GB` VRAM（Mac/本地受限按全局规则卸载 Colab L4 `24 GB`）；`8 GB` 便携版约 `4 min`/模（限 `40k` 面）；`-Turbo` 仅 `5` 步 | `ShapeVAE`（均匀+锐边双路 FPS）+ `FlashVDM` 稀疏 KV；`texgen` 串联 `Delight` 去高光、64 位 `atomicMin` CUDA 光栅化、双流 `UNet2p5D`、$\cos^4$ 反投影与 C++ `meshVerticeInpaint_smooth` 跨 UV 缝 3D 扩散补洞 | **`LICENSE` Section 1.l & 5.c 明确排除欧盟（EU）、英国（UK）与韩国（South Korea）**，禁令覆盖生成的 **`Output`** 展示与分发；且总 MAU 上限 **`1,000,000`（1M）**；`texgen` 源码多处硬编码 `.cuda()` |
| **开源纯白模对照底座** | `VAST-AI-Research/TripoSG@fc5c409` | 需 CUDA GPU；50 步 Rectified-Flow DiT（Scribble 版 16 步） | `3DShape2VecSet` 连续 SDF + `16` 层 Self-Attn `KV-Cache` + `512³` 八叉树提取，锐利折角极佳 | **无颜色/贴图/UV**；默认 `--faces -1` 直出 `0.8M–2.1M` 面易炸穿浏览器，须开 `planarquadric` QEM 减面；继承 HunyuanDiT 的 **EU 地域排除** |
| **商业多视图 API** | Tripo API v3 (`v3.1-20260211`) | `$0.20–$0.60`/个（多视图裸模 `20–30 credits` + PBR 贴图 `10–30 credits`，`136–179 s`） | 四方位槽位多视图保真度高，失败/取消不扣费 | **严禁购买收费重拓扑（`10–40 credits`）与自动绑骨（`25 credits`）**，后段全部由无头 Blender 免费替代 |

---

### 2. Blender Agent / MCP 四路工具链选型矩阵（Blender Agent/MCP 4-Way Toolchain Matrix）

交互布局探索与大批量生产必须拆层：实时 GUI MCP 用于摆件定型与材质调校，无头 CLI 用于幂等批量清洗、烘焙、动作 QA 与导出。

| 维度 | [`EL4CTEO/blender-skills@1a1cc6c`](../repos/EL4CTEO__blender-skills.md) | `ahujasid/mcp-for-blender@a5a8acf` | `seehiong/blender-mcp-bridge@e1cdb2c` | [`ProfRino/Blender-MCP-Assembly-Skill@afad3b1`](../repos/ProfRino__Blender-MCP-Assembly-Skill.md) |
|---|---|---|---|---|
| **运行形态与通信协议** | 无头 CLI（`blender -b --factory-startup --python-exit-code 1 -P`）+ `run()` 双模 | 实时 GUI FastMCP stdio + `:9876` 持久化加锁 TCP + `queue.Queue` + `50 ms` 单 Timer + `MSG_PEEK` 断连弃单 | Starlette HTTP Streamable（`:8008/mcp`，支持 n8n/React Studio）+ `:8888` 短连接 TCP + `5 ms` Timer + 自动 `ed.undo_push` | 纯 Markdown Skill（`222` 行），注入上述 MCP/CLI 代码生成提示词 |
| **Blender 版本基线** | **5.2 LTS+ / 5.3**（含完整 5.x 破坏性迁移表） | 3.0+ GUI 会话（**显式拒绝 `blender -b`**） | 4.2+ / 5.0 GUI 会话 | 版本无关（`bpy` / `bmesh` 通用原语） |
| **能力边界与防爆机制** | `@@JSON@@{...}` 单行输出隔离启动噪声；优先 Data API（`bpy.data`/`bmesh`/`foreach_get`）规避无头缺 3D View | 万能 `execute_blender_code` + `GPUOffScreen` `LOOK` 四合一接触表 + PolyHaven/Tripo/Hunyuan 编排 | **103 个强 Schema 具名工具**（105 声明 / **无 `exec()`**）+ 无 `eval()` 递归下降 `${param}` + `SessionRecorder/Player` 分支/`for_each` + FDM 规则与 3MF 修补 | 前置 Connection Map + `cube size=2` + `make_beam` + 循环内 `transform_apply` + 三轴重叠检查 |
| **资产 QA / 安全门禁** | `qa_check.py`（`BVHTree` `< 1 mm` z-fighting / 浮空 / 局部锚点内翻岛 / 节点链 `Non-Color` 审查）+ `BLENDER_WORKBENCH` `review_sheet.png` | 自动化必设 **`DISABLE_TELEMETRY=true`**（未同意仍发匿名计数）+ **`BLENDER_MCP_SAFE_MODE=1`** 默认拒绝 AST 白名单 | `design_rules.py` `withheld` 严格隔离实测值与默认值；支持 `Ctrl+Z` 逐工具撤回 | 10 项终态 Checklist + `audit_all()` 校验全网格 `rotation==0, scale==1` |
| **已知源码陷阱** | `qa_check.py` 超 `--max-tris`（`300k`）跳过重叠检查；无 GPU 容器 `EEVEE` 须退回 `CYCLES`/`WORKBENCH` | 默认未开 Safe Mode；Socket 按多次 `json.loads` 分帧；开放远程绑定无鉴权 | ① 插件 `_handle_client` 单次 **`recv(8192)` 截断**大载荷；② `SceneTools` **MRO 遮蔽** `RenderingTools.get_viewport_screenshot` 报 `TypeError`；③ 默认绑定 **`0.0.0.0:8888`** 与 `*` CORS；④ 插件 Queue `60 s` 超时早于客户端 `120 s`；⑤ `apply_modifier` 只加不应用 | 原版 `verify_overlap` 单轴检查会误放行侧向悬空；`verify_bounds` 未取 `evaluated_depsgraph`；`finalize` 无条件 `shade_smooth()` |

---

### 3. 网格清洗、群演 LOD、无头自动展 UV 与单图集 PBR 合批（Mesh Cleanup, Crowd LOD, Headless UV & Single-Atlas PBR Consolidation）

1. **绑定前网格清洗与群演 LOD 悬崖**：
   - Tripo 等生成器常导出 `+X` 朝向、近百万至 `197 万` 面且沿 UV 接缝存在大量未焊接重复顶点的模型（不焊接一抬臂即裂缝）。标准清洗流：对齐引擎前向与地面 `Z=0` 并应用变换 → **`merge_by_distance` 焊接重复点** → 重算外法线并清除**零长度法线面（Zero-length normals）**（防止引擎里出现白色圆片或黑色三角破面）→ 减面并从高模向低模烘焙基础色贴图。
   - **烘焙防黑金铁律**：基础色烘焙必须使用 **`EMIT`** 模式（严禁使用 `DIFFUSE`，否则高金属度材质会烘成全黑）；高模到低模若保留同一套 UV 可直接复用原粗糙度/金属度贴图。
   - **面数与 LOD 预算**：Unity/PC 主角 **`40,000–80,000` 面**（如 Hollow Warden 从 `395,358` 压到 **`80,000`** 单网格）；Roblox 单网格硬上限 **`<= 20,000`**；非主角群演必须同步生成 **`3,000` 面 LOD 副本**（实测同屏 `238` 个 `40k` 模型帧率跌至 **`9 fps`**）。
2. **无头自动展 UV 与 [`danielboxer/UVgami@6f27f00`](../repos/danielboxer__UVgami.md) `-b` 陷阱**：
   - **架构事实纠偏**：`UVgami` **并未集成 Ministry of Flat**，而是封装 **`OPTCUTS`**（变分最优切缝 + `stdin` 实时快照/提前 `stop` + 20 余种非流形/重边退出码）、**`PARTUV`**（`GEOMETRIC` / `TREE` / 基于 `uv` 隔离 venv 的 `PartField` AI 分块）与 **`XATLAS`**（纯 CPU 极速展平打包），并将所有重几何计算隔离在零 `bpy` 依赖的 `src/no_bpy/` Worker 中（自定义 `Unpickler` 映射扩展命名空间、磁盘日志流替代 OS Pipe 防死锁、小端 `.bin` 驱动 `uvgami-tools` 硬表面预分割，以及 Decimate 减面代理 + 复平面仿射焊接 $w = p \cdot z + q \cdot \bar{z} + r$ 无损还原高模与四边面）。
   - **致命 `blender -b` 无头陷阱**：`UVGAMI_OT_start.execute()` 将核心作业挂在 `bpy.app.timers` 上后立刻返回 `{"FINISHED"}`，而 **Blender 在 `-b` 后台模式永远不会触发 `bpy.app.timers`（`# blender never ticks bpy.app.timers with -b`）**，且开启 `autosave` 在未保存文件时会弹模态对话框阻塞。无头自动化**必须**复用 `dev/tests/blender/timer_pump.py` 的 `TimerPump` 手动泵推定时器并关 `autosave`，或直接脱离 Blender 调用 `dev/uvgami_cli/cli.py` 完成 `OBJ -> OBJ` 批处理（另注意 macOS 端触发 `PartuvEngine.stop()` 读取 `/proc` 会报 `FileNotFoundError`）。
3. **非破坏图层与单图集 Draw Call 合并**：
   - **内联 PBR 绘制与自动化烘焙（`ucupumar/ucupaint@9807cd7`）**：将 Photoshop 式图层/遮罩栈编译为寄生在 `ShaderNodeTree` 内的 `ShaderNodeGroup` 链表，并用 **`halt_update` / `halt_reconnect` 批量事务熔断器**规避属性回调 $O(N^2)$ 重连风暴；通过声明式 `YBakeTarget` 桥接临时 `ShaderNodeEmission` 一键导出引擎标准 ORM/RGBA 打包贴图，并内建 UDIM `foreach_get` + `swap_tile(1001, tilenum)` 瓦片互换与无射线 NumPy 二面角曲率计算（`fill_curvature_vcol`）。
   - **单图集合批降 Draw Call（`Grim-es/material-combiner-addon@eed9ca2`）**：四级节点追踪扫描 `Principled`/`MMD`/`MToon` → 图形指纹视觉去重 → 三后端矩形装箱（`BinaryTree` / `MaxRects` / `RectPack2D`）→ 物理展开超 `[0,1]` 平铺 UV（`np.clip(max_uv, 1, 25)` 防图集内采样越界串色）→ PIL 原点翻转仿射重映射 UV，压进**单张纹理图集与单一 `Principled BSDF`**（`Non-Color` 自动标注）。**实测源码坑**：`combiner_ops.py#L633-L634` 中 `_get_gfx()` 的 `img.resize(...)` 未写回变量 `img`，迁移/批处理需补齐 `img = img.resize(...)`，且执行前须复制网格以防原地篡改 UV 与强制 `image.pack()`。

---

### 4. 分件零渗透权重隔离、披风弹簧骨物理与 Blender 4.x/5.x 断代避坑（Zero-Bleed Weight Isolation, Secondary Cloak Physics & Blender 4.x/5.x API Traps）

1. **融合壳体拆件与代码规则锁权重（Zero-Bleed Isolation）**：
   - **联合双重判据切分**：按 **“贴图颜色 + 身体三维位置”** 标注每个三角面归属（头、躯干、左/右臂、左/右手、左/右腿、大衣、围巾、腰带）——仅靠颜色会把外套暗斑误划入围巾；在“手贴大衣、大衣贴腿”等接触非连续边界显式 `Split Edge`。
   - **骨架对齐与非流形兜底**：从 `5 cm` 正交网格打点输出 `joints.json` 并画点验收（肩节点偏高 `3 cm` 即明显拉长袖管）；双足人形直接复用 Mixamo 骨骼名匹配 Unity `Humanoid`。若网格有破洞触发 `Bone Heat Weighting Failed`，对网格副本执行 `Voxel Remesh` 绑定后再把权重 `Data Transfer` 回原网格。
   - **零渗透权重覆盖铁律**：自动权重后立刻用可重跑脚本覆写：① 刚性护甲、头/发、左右手、腰带/挂包 **`100%` 归属单一对应骨骼**；② **躯干、衣领、围巾、外套下摆对所有手臂骨骼权重强制归 `0`**；③ 每顶点限制 **`<= 4` 根骨骼**并归一化，散点顶点就近归并防悬空（如胡须掉在原地）。**严禁跨部件标签执行权重平滑（Never smooth weights across tagged parts）**——只允许在同部件肩/肘/膝内部局部分级平滑。
   - **最差 10 顶点数值姿态审计（`<= 3` 轮）**：跑 `arms up 90°`、`arms forward 60°`、`step`、`head turn 60°` 四组极限测试，打印相对 `Rest Pose` 的**最大拉伸边长**与**最差 10 个顶点及其权重骨骼**定点修口，最多迭代 `3` 轮即停止交人眼复核。
2. **次级布料物理、复合姿态与曲线润色**：
   - **弹簧骨链替代高开销布料模拟（[`artellblender/springbones@77ee0fb`](../repos/artellblender__springbones.md)）**：为每根物理骨骼挂接父骨绑定的静止目标空物体 `<bone>_spring_tail` 与世界空间自由质点 `<bone>_spring`，用半隐式欧拉步进结合 `sb_lock_axis` 单轴半空间防穿模锁定，驱动 `DAMPED_TRACK` / `COPY_LOCATION`。Hollow Warden 实战在 `129` 根总骨架中拆出 **`78` 根**专用披风弹簧骨（占 `60.5%`），彻底告别 `Cloth Sim` 自交穿模与木板式僵硬。（复现时需修复其 `pose_bone.head` 局部空间 vs 世界空间混用、首个碰撞网格 `break` 及每帧 `to_mesh()` 泄漏。）
   - **单控复合姿态与无环驱动扁平化（`Arminando/ActionPoser@b26a7e8`）**：`collect_all_variables()` 在构建期把多层 `COMBO` 修正姿态树递归展开为底层骨骼/属性叶子变量的单层 `min(...)` `SCRIPTED` Driver 写入 `constraint.eval_time`，绕开中间 `influence` 自引用触发的 Blender 依赖图环；`Edit Action` 模式自动快照全骨架、归零底姿并叠加前置基础临时约束实现无损修型。
   - **无漂移曲线润色（`aresdevo/animaide@d247d71`）**：`invoke()` 时先将选中曲线与邻帧冻结至只读字典 `original_keys`，拖拽期间基于原始快照执行 18 种逐曲线局部空间数学变形（`Freeze-Evaluate-Restore`），并用四点预览区间遮罩配合 `depsgraph_update_post` 增量重定位整段动作。
3. **Blender 4.x / 5.x 动画与骨骼 API 断代迁移矩阵**：

| 插件 / 节点 | 断裂版本与根因 | 跨版本兼容写法 / 参考范例 |
|---|---|---|
| [`artellblender/springbones@77ee0fb`](../repos/artellblender__springbones.md) | **Blender 4.0+ 崩溃**：`SB_OT_select_bone` 访问已移除的 `bone.layers` / `armature.layers` | 迁移为 `bone.collections`（Bone Collections API） |
| `Arminando/ActionPoser@b26a7e8` · `aresdevo/animaide@d247d71` | **Blender 5.0+ 崩溃**：直接读写已移除的 `action.fcurves` 与 `action.groups`（及 4.0+ `blf.size` 双参数变更） | 迁移为 Layered / Slotted Actions `channelbag` 遍历 |
| **5.x 正确范本**：`leomoon-studios/leomoon-lightstudio@fe279ac` (`5.1+`) · `EatTheFuture/camera_shakify@a59d9f9` (`4.4+`) · `DarklightGames/io_scene_psk_psa@27558f4` (`5.0+`) | — | 用 `action.slots.new(...)` + `action.layers[0].strips[0].channelbags.new(slot)` 或 `bpy_extras.anim_utils.action_ensure_channelbag_for_slot(action, slot)` 写入 `cb.fcurves`，再配 `foreach_set('co', ...)` 批量插帧 |

4. **导出前强制视觉关键帧烘焙（Mandatory Visual Keyframe Baking）**：
   - `springbones` 的 `frame_change_post` + `DAMPED_TRACK` 与 `camera_shakify` 的 **`4e5`（`400,000×`）预放大曲线 + 隐藏代理空物体 `ACTION`/`COPY_LOCATION`/`COPY_ROTATION` 驱动堆栈**均属于 Blender 运行期约束求值，**不会自动进入 FBX/glTF/PSA**。跨引擎导出或无插件移交前，必须对导出副本执行 **`bpy.ops.nla.bake(..., visual_keying=True, clear_constraints=True)`** 将合成结果坍缩为纯关键帧（或在引擎侧改挂 MagicaCloth / KawaiiPhysics 等实时骨链组件）。

---

### 5. 动作四项数值 QA、摄影棚转盘成片与跨引擎往返导出契约（Numeric Motion QA, Studio Turntable & Engine Round-Trip Export）

1. **单一 `Rest Pose` 动作编写与四项数值门禁**：
   - 全部动画剪辑必须基于同一套静息姿态编写并夹紧生理极限（膝肘单向弯曲、腕 `<= 60°`、单节脊柱 `<= 30°`、头部左右 `<= 70°`、双脚落地期启用 IK 钉死）。
   - 每条剪辑交付前先过 **4 项脚本数值门禁**，全绿后再出 Frame Sheet 视觉检查：**① 相对 Rest Pose 的最大边拉伸**；**② 全程最低顶点高度（`>= 0` 防穿地）**；**③ 落地支撑期脚滑距离/速度（`cm`）**；**④ 根骨漂移与循环首尾帧位姿差**。
2. **摄影棚打光转盘与实拍手持运镜**：
   - `leomoon-studios/leomoon-lightstudio@fe279ac`：以 `LLS_HANDLE` 球面极坐标控制台实现全棚联动转台，借助 `ctypes` UBO + `gpu.shader` GLSL 实现球极畸变细分 2D 灯板与 Cycles 23 接口柔光箱毫秒级像素对齐，并用 `Light Brush` 反射射线反解指灯角度、单 Slotted Action 跨 EEVEE `AREA` 与 Cycles `MESH` 双发光体共享动画，还可一键烘焙 32 位 EXR 环境贴图。
   - `EatTheFuture/camera_shakify@a59d9f9`：通过单 `Action` 多 `ActionSlot` 注入 9 套 CC0 实测抖动，借 `fps_factor` 锁死帧率无关节奏并支持渲染农场自动嵌入精简注册脚本 `camera_shakify_init.py`（注意复制相机后需运行 `object.camera_shakes_fix_global` 解绑同名空物体冲突）。
3. **跨引擎往返导出契约（Unity / Roblox FBX & Unreal `.psk/.psa`）**：
   - **Unity / Roblox FBX 契约**：导出时 **`Apply Transform` 必须关闭**（与 Armature 存在已知冲突损坏）、`Add Leaf Bones: off`、`scale = 1.0`；Blender 5 导出多段动画前须将全部动作推入 **NLA Strip**（否则静默丢弃）；**导出后必须重导入空 Blender 场景做往返校验**，核对骨骼数、三角面数、身高与全片段播放。Unity 人形选 `Humanoid`（`>= 22` Mixamo 骨）或动物 `Generic` + `Root` 并手动勾选 `Loop Time`；Roblox 限制单网格 `<= 20,000` 面、每顶点 `<= 4` 权重、零权重 `Root` 位于 `(0,0,0)`、武器挂点开启 `Keep Zero Influence Bones`、贴图 `<= 1024 px` 且法线为 **OpenGL** 格式，并在包内夹带一个已知 **`1 m` 探测方块（Probe Cube）** 拦截导入器静默篡改缩放。
   - **Unreal ActorX（`.psk` / `.psa`）契约（`DarklightGames/io_scene_psk_psa@27558f4`）**：基于无 `bpy` 依赖的 `psk_psa_py` 轮子执行零拷贝 `ctypes` 分节解析与按 `Sequence` 偏移懒加载 `seek`（导出端以 16 字节 `np.void` 行视角 `np.unique` 合并 Wedge 并强制 `sort_and_normalize_weights()`）。核心几何/四元数映射铁律：**① 根骨与子骨非对称共轭**（`.psa` 导出时子骨局部旋转取 `.conjugate()` 而根骨**绝不取共轭**；`.psa` 导入时仅对 `parent is None` 根骨取共轭）；**② 双向 UV V 轴翻转 `1.0 - v`**；**③ 双向三角面绕序 `face(2, 1, 0)` 翻转**（导出叠加负缩放轴奇偶判定）；**④ `.psk` 写出硬上限为 `65,536` Wedge 与 `256` 材质**（`.pskx` 32 位仅支持读取不支持写出；跨帧率 `INTERPOLATED` 缩放重采样分支需留意 `psa/importer.py#L171` 索引切片缺陷）。

#### 最小核心工程骨架（无头定时器泵 + 零渗透权重 + 视觉烘焙与往返验收）

```python
import bpy, bmesh, mathutils

# 1. ProfRino 正交基有向杆件（杜绝圆柱欧拉万向节错向）
def make_beam(name, start, end, hw=0.012, hh=0.010):
    s, e = mathutils.Vector(start), mathutils.Vector(end)
    d = e - s
    if d.length < 1e-6:
        return None
    f = d.normalized()
    up_ref = mathutils.Vector((1, 0, 0)) if abs(f.z) >= 0.99 else mathutils.Vector((0, 0, 1))
    r = f.cross(up_ref).normalized()
    u = r.cross(f)
    bm = bmesh.new()
    verts = [bm.verts.new(p + sr * hw * r + su * hh * u)
             for p in (s, e) for sr, su in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for quad in ((0,1,2,3),(7,6,5,4),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        bm.faces.new([verts[i] for i in quad])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

# 2. UVgami 等基于 bpy.app.timers 的插件在 `blender -b` 下的无头泵推与物理视觉烘焙
def bake_secondary_motion_for_export(obj, frame_start, frame_end):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    # 导出前坍缩 springbones / camera_shakify 约束与 4e5 预缩放驱动器
    bpy.ops.nla.bake(
        frame_start=frame_start, frame_end=frame_end,
        only_selected=False, visual_keying=True, clear_constraints=True,
        bake_types={'POSE' if obj.type == 'ARMATURE' else 'OBJECT'},
    )

# 3. 零渗透权重锁 + Blender 5 NLA 推入 + FBX 空场景往返验收
def enforce_zero_arm_bleed(mesh_obj, coat_face_indices, arm_bone_names, max_weights=4):
    arm_vgs = {mesh_obj.vertex_groups[b].index for b in arm_bone_names if b in mesh_obj.vertex_groups}
    coat_verts = {vi for fi in coat_face_indices for vi in mesh_obj.data.polygons[fi].vertices}
    for v in mesh_obj.data.vertices:
        if v.index in coat_verts:
            for g in list(v.groups):
                if g.group in arm_vgs:
                    mesh_obj.vertex_groups[g.group].remove([v.index])
    bpy.context.view_layer.objects.active = mesh_obj
    bpy.ops.object.vertex_group_limit_total(limit=max_weights)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
```

## 反模式与常见踩坑

- **拿透视图建模或拿生成器造硬表面建筑/枪械**：必出浮空方块、长向压扁与电线/文字丢失；应先定正交参考图与 `parts.json` 再纯代码拼装。
- **盲目忽略 `Hunyuan3D-2` / `TripoSG` 地域与商用条款**：`Hunyuan3D-2` 禁令覆盖欧盟/英国/韩国及生成的 **`Output`** 展示，且设 `1M MAU` 门槛；跨区商用发行前须切换合规生成接口或纯代码资产。
- **跨部件平滑权重或保留未焊缝 UV**：跨部件平滑必从外套下摆抽出一根跟随手腕的尖刺；未焊缝重顶点一绑骨就会沿着 UV 岛边裂口。
- **高模材质用 `DIFFUSE` 烘基础色 & 在 `blender -b` 里裸调 `UVgami`**：`DIFFUSE` 会把高金属度贴图烘成黑块（必须用 `EMIT`）；`blender -b` 永不触发 `bpy.app.timers`，裸调 `UVGAMI_OT_start` 会零产出静默退出。
- **跳过 `nla.bake` 物理烘焙与 FBX 空场景重导验证**：未烘焙的 `springbones` 和 `camera_shakify` 进引擎后一动不动；Blender 5 未推入 NLA Strip 的动作会被 FBX 导出器静默丢弃，打开 `Apply Transform` 会损毁骨架层级。

## 源码锚点与参考

- 源码实例：
  - 操控与装配：`seehiong/blender-mcp-bridge@e1cdb2c` · [`ProfRino/Blender-MCP-Assembly-Skill@afad3b1`](../repos/ProfRino__Blender-MCP-Assembly-Skill.md) · `ahujasid/mcp-for-blender@a5a8acf` · [`EL4CTEO/blender-skills@1a1cc6c`](../repos/EL4CTEO__blender-skills.md)
  - 模型与表面：[`Tencent-Hunyuan/Hunyuan3D-2@f8db630`](../repos/Tencent-Hunyuan__Hunyuan3D-2.md) · `VAST-AI-Research/TripoSG@fc5c409` · `nortikin/sverchok@2c65d4a` · `alessandro-zomparelli/tissue@896cc8e`
  - 绑定与动作：[`artellblender/springbones@77ee0fb`](../repos/artellblender__springbones.md) · `Arminando/ActionPoser@b26a7e8` · `aresdevo/animaide@d247d71`
  - UV 与 PBR 合批：[`danielboxer/UVgami@6f27f00`](../repos/danielboxer__UVgami.md) · `ucupumar/ucupaint@9807cd7` · `Grim-es/material-combiner-addon@eed9ca2`
  - 打光运镜与引擎导出：`leomoon-studios/leomoon-lightstudio@fe279ac` · `EatTheFuture/camera_shakify@a59d9f9` · `DarklightGames/io_scene_psk_psa@27558f4`
