---
title: "ProfRino/Blender-MCP-Assembly-Skill"
date: 2026-11-27
repo: "ProfRino/Blender-MCP-Assembly-Skill"
commit: "afad3b1"
tags:
  - blender
  - mcp
  - agent-skills
  - procedural-modeling
  - geometry-verification
summary: "面向 execute_blender_code 代码驱动建模的轻量级单文件 Agent Skill，通过前置连接图规划、五条防错几何铁律（cube size=2、正交基 bmesh 梁替代圆柱欧拉旋转、循环内即时烘焙缩放、邻接包围盒反推跨度、Subsurf 10–15% 预伸长）与逐件重叠/终态审计闭环，根治 AI 装配模型散架与悬空顽疾。"
domain: "multimodal"
verdict: "五条几何铁律加连通图预规划，根治AI代码建模悬空散架"
summary_en: "Single-file Blender MCP modeling skill using connection graphs, ortho-basis bmesh beams, in-loop scale baking, and overlap audits to stop drift."
visibility: "public"
---

# ProfRino/Blender-MCP-Assembly-Skill

> 仓库地址：https://github.com/ProfRino/Blender-MCP-Assembly-Skill · 审计版本：`ProfRino/Blender-MCP-Assembly-Skill@afad3b1` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：为通过 MCP 代码执行工具（典型如 ahujasid/mcp-for-blender 的 `mcp__blender__execute_blender_code`）编写 `bpy` Python 脚本拼装多部件 3D 模型（家具、载具、建筑、角色道具、机械组件）的编码 Agent 提供纯约束型建模工作流（`SKILL.md#L1-L8`、`README.md#L1-L19`）。
- **相比常规做法解决的关键痛点**：LLM 直接一次性生成数百行 `bpy` 代码组装多零件时极易产出看似各部件都在、实则悬空错位的“爆炸散架模型”，该 Skill 精确锚定三大高频几何根因并给出工程化解法（`SKILL.md#L8-L13`）：
  1. **立方体半边长 2 倍比例混淆**：`primitive_cube_add(size=1)` 顶点位于 `±0.5`，模型常误把 `obj.scale = (0.6, ...)` 当成全长或半长导致所有尺寸静默腰斩、接口全部脱节。
  2. **圆柱体 XYZ 欧拉旋转朝向失控**：让圆柱体从点 A 指向点 B 时，LLM 心算三维欧拉角极其容易因 XYZ 旋序耦合而指错方向。
  3. **隐式零穿透空气缝隙**：零件之间只做到坐标“紧挨”而无物理重叠，在渲染灯光或细分曲面内缩下会出现明显可见的 ≥5mm 漏光缝隙。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：零外部依赖的纯 Markdown Skill + 内嵌可直接注入执行的 Blender Python（`bpy`、`bmesh`、`math`）代码片段（`SKILL.md#L1-L222`）。
- **完整仓库文件结构**（`ProfRino/Blender-MCP-Assembly-Skill@afad3b1`，共 4 个文件）：
  - `SKILL.md`（222 行）：YAML Frontmatter 路由元数据（`name: blender-assembly`）+ Phase 1～4 四阶段装配协议 + 5 个核心 Python 辅助函数源码 + 10 条强制工作流检查清单（`SKILL.md#L1-L222`）。
  - `.github/copilot-instructions.md`（18 行）：GitHub Copilot 仓库级精简挂载规则，自动将所有几何创建任务路由至 `SKILL.md`（`.github/copilot-instructions.md#L1-L18`）。
  - `README.md`（48 行，首行标题有原作者拼写笔误 `# Blender-MCP-Assemply-Skill`，`README.md#L1`）与视觉对比图 `Before vs After.png`。

## 核心实现源码级剖析（附文件路径与行号）

### 1. Phase 1：前置拓扑连接图（Connection Map）强制思维链（`SKILL.md#L14-L31`）

- 要求 Agent 在执行任何 `bpy` 几何调用之前，必须在首个代码块顶部用注释块写出**完整连接图（Connection Map）**，逐一显式列出：
  - 相接的两个部件名称及各自接触面（例如 `tabletop_bottom (Z=0.73) <-> leg_top (Z=0.74)`）；
  - 目标物理重叠量：**最低强制 `0.005m`（5mm）**（落地接触面除外，如 `leg_bottom (Z=0.01) <-> floor (Z=0.00)`）；
- 这一前置声明强制模型先在符号空间对齐接触坐标，从源头避免后续写到第 5 个部件时遗忘第 1 个部件的实际界限。

### 2. Phase 2：五条防错几何构造启发式（`SKILL.md#L32-L145`）

1. **Rule 1 — 所有立方体强制 `size=2`**（`SKILL.md#L34-L51`）：
   - 立方体 `size=S` 时本地顶点位于 `±S/2`，设置 `scale=K` 后世界半展幅为 `K * S/2`。
   - 统一锁定 `bpy.ops.mesh.primitive_cube_add(size=2, ...)` 使局部顶点落在 `±1`，从而让 `obj.scale = (sx, sy, sz)` **直接等于各轴真实半展幅（Half-Extent）**（例如 `scale=(0.60, 0.30, 0.02)` 即精确对应 `1.2m × 0.6m × 0.04m` 桌面），消除系数 `0.5` 心算误差，并与原生即代表真实半径的圆柱/球体 `radius` 语义一致。
2. **Rule 2 — 禁止对圆柱执行欧拉角旋转，改用正交基 `make_beam()` 显式构建有向件**（`SKILL.md#L52-L98`）：
   - 明确禁止先建默认竖直圆柱再配 `rotation_euler` 去对准斜撑/车轴/桌腿；凡垂直坐标轴（`vertical posts, wheels, hubs`）之外的一切有向跨接件，一律使用内置 `make_beam(name, start, end, hw=0.012, hh=0.010)` 直接在世界空间计算顶点写入 `bmesh`：
     - 计算方向矢量差并做零长退化保护（`if L < 1e-6: return None`，`SKILL.md#L63-L66`），归一化得到前向单位轴 $\mathbf{f} = (f_x, f_y, f_z)$；
     - 构造局部右轴 $\mathbf{r} = \text{normalize}(\mathbf{f} \times \mathbf{u}_{\text{ref}})$，其中**工程关键在于万向节/共线奇异值防护**：当 $|\mathbf{f}_z| \ge 0.99$（近乎垂直的杆件与世界 Z 轴近乎平行）时，自动把参考上轴从 `(0, 0, 1)` 切换为 `(1, 0, 0)`，避免叉乘结果为零向量引发除零崩溃（`SKILL.md#L68-L71`）；
     - 再计算正交上轴 $\mathbf{u} = \mathbf{r} \times \mathbf{f}$，分别以 `start` 与 `end` 为中心按截面半宽 `hw`、半高 `hh` 沿 `±r` 和 `±u` 展开 8 个顶点并连成 6 个四边面，最后 `bm.to_mesh(mesh); bm.free()` 生成 `rotation_euler=(0,0,0)` 的纯零旋转有向梁（`SKILL.md#L72-L93`）。
3. **Rule 3 — 循环体内部紧跟 `transform_apply(scale=True)`**（`SKILL.md#L99-L116`）：
   - 指出在循环批量创建网格时，后续操作极易意外切换 `bpy.context.active_object`，导致拖到循环外统一 `transform_apply` 时漏应用或误应用到其他物体，因此规定 `transform_apply(scale=True)` 必须在 `obj.scale = (...)` 之后**立即、原地**调用。
4. **Rule 4 — 跨接部件尺寸从实测邻件包围盒动态推导**（`SKILL.md#L117-L132`）：
   - 禁止凭规划记忆硬编码“必须连接零件 A 与 B 的横梁长度/宽度”（如猜 `half_span = 0.28`），必须先调 `verify_bounds("Part_A")` 与 `verify_bounds("Part_B")` 取实时极值反推 `(b_b['x'][1] - b_a['x'][0]) / 2`，防止上游微调后下游出现悬空。
5. **Rule 5 — Subdivision Surface 内缩预补偿 10%–15%**（`SKILL.md#L133-L145`）：
   - Catmull-Clark 细分修改器会向内拉缩几何边界（例如 `0.0–0.30m` 的方盒在 Level-2 细分后仅剩约 `0.26m`），导致原本算好重叠的接头脱开；规定细化前按目标伸展乘以 `1.10–1.15`（示例 `1.13`），或者对承重结构件改用不改变包围盒跨度的 `Bevel` 修改器。

### 3. Phase 3 & Phase 4：逐件空间碰撞门禁与终态变换清零审计（`SKILL.md#L146-L222`）

- **逐件包围盒与最小交叠校验**（`SKILL.md#L146-L176`）：
  - `verify_bounds(name)` 计算 `[obj.matrix_world @ v.co for v in obj.data.vertices]` 得出世界坐标系 `x/y/z` 极值并打印日志；
  - `verify_overlap(name_a, name_b, axis='z', min_overlap=0.005)` 按一维区间交集 `min(a[axis][1], b[axis][1]) - max(a[axis][0], b[axis][0])` 计算穿透深度，小于 `min_overlap` 时显式打印 `GAP WARNING`，要求立即修复后再造下一零件（`SKILL.md#L165-L176`）。
- **作用域隔离的终态烘焙与场景审计**（`SKILL.md#L178-L222`）：
  - `finalize(name)` 先 `select_all(action='DESELECT')` 隔离作用目标，再依次烘焙旋转与缩放 `transform_apply(location=False, rotation=True, scale=True)`、把原点移至几何质心 `origin_set(type='ORIGIN_GEOMETRY', center='MEDIAN')`、开启 `shade_smooth()` 并取消选中（`SKILL.md#L183-L193`）。
  - `audit_all()` 遍历全场景所有 `MESH` 对象，校验四舍五入至 3 位小数后的 `rotation_euler == (0.0, 0.0, 0.0)` 与 `scale == (1.0, 1.0, 1.0)`，汇总输出 `All transforms clean: True/False`（`SKILL.md#L195-L206`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **高信噪比“认知防呆 + 代码模板”打包**：全文仅 222 行、零配置、零安装门槛，把 LLM 最易算错的欧拉旋转与立方体尺寸陷阱直接替换为带奇异点保护的 `make_beam()` 与带 `GAP WARNING` 的自检函数，显著压缩试错对话轮次。
  - **10 条可机械复核的 Checklist**（`SKILL.md#L209-L222`）：收尾阶段强迫模型逐项核对 `audit_all()` 数值，而非靠视觉截图盲猜是否贴合。
- **局限、隐含假设与潜在坑点（源码实测缺陷）**：
  1. **`verify_overlap` 单轴检查存在“投影假阳性”盲区**：`SKILL.md#L165-L173` 只检查单一轴向（如 `axis='z'`）的区间交集；如果一根桌腿在 Z 轴嵌入桌面 1cm，但在 X 或 Y 方向已经完全偏离桌面边缘悬空在空气中，单轴 `verify_overlap(..., axis='z')` 仍会打印 `OK`。严密装配检查需同时验证 X/Y/Z 三轴 AABB 均相交（或借用 BVH 接触测试）。
  2. **`verify_bounds` 读取未评估的基础网格 `obj.data.vertices`**：`SKILL.md#L154` 未通过 `bpy.context.evaluated_depsgraph_get()` 获取评估网格。一旦对象挂载了尚未 apply 的 `Subsurf`、`Mirror`、`Array` 或 `Bevel` 修改器（恰好 Rule 5 重点讨论了 Subsurf 内缩！），`verify_bounds` 测得的仍是修改器生效前的原始顶点，无法反映真实渲染边界。
  3. **`make_beam` 仅输出四棱柱截面且未校准面法线绕序**：`SKILL.md#L61-L93` 仅能生成矩形截面的方梁，无法直接替代圆形截面管道/圆柱；且手写面索引 `[(0,1,5,4), ...]` 未调用 `bmesh.ops.recalc_face_normals`，若 `start -> end` 与截面手性组合反转可能产生局部内翻法线。
  4. **`finalize()` 无条件调用 `shade_smooth()` 破坏硬表面棱角**：`SKILL.md#L191` 对所有模型（含建筑、家具、机械硬表面方盒）统一施加全局 `shade_smooth()` 而未启用 `shade_smooth_by_angle` 或自动平滑/加权法线，在低面数硬表面零件上会导致明显渐变发黑伪影。
  5. **默认米制与无头视角盲区**：最小重叠阈值 `0.005` 硬编码假设 Blender 默认米制（`1 unit = 1m`），若切换为 seehiong/blender-mcp-bridge 的 `scale=0.001` 毫米场景则会变成 `0.005mm`（过小）；且纯几何规则未覆盖材质/视觉检查，需配合 [EL4CTEO/blender-skills](./EL4CTEO__blender-skills.md) 的 `qa_check.py` 与多视角接触表补全。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **补全三轴与评估态的装配校验模板**：在项目私有 Blender Skill 中保留该仓库的 Phase 1 Connection Map + `size=2` + `make_beam` 核心思想，但将 `verify_bounds` 升级为读取 `evaluated_depsgraph` 网格，将 `verify_overlap` 升级为 `x/y/z` 三轴全相交校验（且至少在非分离方向达到 `min_overlap`），并在 `make_beam` 中增加圆截面选项与 `recalc_face_normals`。
  2. **跨引擎“两点正交基建杆”范式**：`make_beam`（带 `abs(fz) < 0.99` 防共线回退）可原封不动迁移至 Three.js、WebGPU 或程序化城市/场景脚手架中，用于生成任意空间管线、栏杆、桥梁斜拉索而彻底免除四元数/欧拉角旋转顺序 Bug。
- **关联 Pattern**：[游戏可用 3D 角色与道具工程化全链路管线（Game-Ready 3D Character & Prop Pipeline）](../patterns/game-ready-3d-character-and-prop-pipeline.md) · [Agent 驱动视频剪辑、2D/3D 动画与跨宿主技能选型矩阵](../patterns/agentic-video-and-3d-toolchain-matrix.md)
