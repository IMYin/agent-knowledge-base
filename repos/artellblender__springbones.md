---
title: "artellblender/springbones"
date: 2026-11-27
repo: "artellblender/springbones"
commit: "77ee0fb"
tags:
  - blender
  - physics-rigging
  - spring-bones
  - collision-detection
summary: "面向 Blender 角色次级运动（头发、衣摆、飘带）的轻量级单文件刚体弹簧插件，以“父骨骼锚定空物体 + 半隐式欧拉质点 + 阻尼追踪/复制位置约束”实现实时物理模拟、胶囊体/网格碰撞及关键帧烘焙导出。"
domain: "multimodal"
verdict: "单文件半隐式欧拉弹簧骨骼，以阻尼追踪实现实时碰撞烘焙"
summary_en: "Single-file Blender spring-bone add-on combining parent-anchored empties, semi-implicit Euler masses, capsule/mesh collisions, and keyframe baking."
visibility: "public"
---

# artellblender/springbones

> 仓库地址：https://github.com/artellblender/springbones · 审计版本：`artellblender/springbones@77ee0fb` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向需要在 Blender 视口中快速为角色头发、配饰、裙摆、动物尾巴添加弹簧弹性（Spring/Bouncy）次级动态的 3D 绑定师与游戏动画师（`spring_bones.py#L1-L8`）。
- **相比常规做法解决的关键痛点**：
  1. **零布料解算器重资产开销**：无需将骨骼链转换为高面数布料网格再通过 Surface Deform/Shrinkwrap 反绑回骨骼，直接在 Pose 模式下按骨骼勾选即可生效（`spring_bones.py#L652-L672`）。
  2. **兼容常规骨骼约束烘焙与引擎导出**：通过原生 `DAMPED_TRACK` / `COPY_LOCATION` 约束驱动骨骼并挂接 `frame_change_post` 回调，在停止模拟或执行 Blender `NLA Bake`（Visual Keying）后可剥离辅助空物体与约束，还原干净的关键帧用于 FBX 导出（`spring_bones.py#L466-L508, L571-L588`、`README.md#L20-L22`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python + Blender API（`bpy`、`bpy.app.handlers.persistent`、`mathutils.Vector`/`Matrix`）+ `numpy`（用于三角面最近点碰撞投影），`bl_info` 声明版本 `(1, 10, 10)`、最低支持 Blender `(2, 80, 0)`（`spring_bones.py#L1-L17`）。
- **仓库文件结构**（单文件插件形态）：
  - `spring_bones.py`（800 行）：全部实现集中于单一文件，涵盖全局/骨骼/物体自定义属性注册（`#L717-L798`）、物理步进与碰撞函数（`#L30-L372`）、辅助空物体与约束构建（`#L374-L508`）、交互式模态与动画帧回调 Operator（`#L511-L606`）以及 Bone/Object 属性面板 UI（`#L611-L713`）。
  - `README.md`（25 行）：明确标注处于 alpha 概念验证阶段及 `NLA Bake` 烘焙用法。

## 核心实现源码级剖析（附文件路径与行号）

1. **双空物体代理与半隐式欧拉（Symplectic Euler）物理循环**（`spring_bones.py#L39-L70, L161-L173, L408-L458`）：
   - **并非 Verlet 积分**：源码在 `bones_collec` PropertyGroup 中显式维护状态向量 `speed`（`FloatVectorProperty`）和 `last_loc`，并在 `spring_bone()` 中采用**半隐式欧拉**直接更新速度与位置，而非保存 `prev_pos` 做位置差分（`spring_bones.py#L161-L165, L717-L729`）。
   - **双辅助空物体（Helper Empties）分离静止目标与动态质点**：`update_bone()` 为每个开启 `sb_bone_spring` 的姿态骨骼生成两个隐藏且不可选的空物体（`#L424-L458`）：
     - `<bone>_spring_tail`：初始世界矩阵置于 `bone_tail`（开启旋转弹簧时）或 `bone_head`（开启位移弹簧时），随后通过 `parent = armature`、`parent_type = 'BONE'`、`parent_bone = parent_name` 绑定至父骨骼并保持初始 `matrix_world`（`#L446-L457`）。当父骨骼运动时，Blender 原生依赖图自动带出该空物体的世界坐标 `emp_tail_loc` 作为弹簧静止锚点（Rest Target）。
     - `<bone>_spring`：无父级约束的自由世界坐标空物体 `emp_head`，作为实际模拟质点参与动力学积分（`#L425-L434`）。
   - **每步积分公式**（`spring_bones.py#L59-L70, L161-L172`）：
     1. 合成加速度方向 `base_pos_dir = Vector((0, 0, -sb_gravity)) + (emp_tail_loc - emp_head.location)`，再加上各碰撞排斥向量 `push_vec`。
     2. 速度与阻尼更新：`bone.speed += base_pos_dir * pose_bone.sb_stiffness`；`bone.speed *= pose_bone.sb_damp`。
     3. 位置更新与全局权重插值：`emp_head.location += bone.speed`，再通过 `lerp_vec(emp_head.location, emp_tail_loc, sb_global_influence)`（`lerp_vec(a, b, t) = a*t + b*(1-t)`，`#L35-L36`）混合原始位置与静止目标。
     4. 最大拉伸半径限制：若 `sb_max_distance != 0.0` 且 `|emp_head.location - emp_tail_loc| > sb_max_distance`，则硬投影回以 `emp_tail_loc` 为球心、`sb_max_distance` 为半径的球面（`#L169-L171`）。

2. **双执行调度：`TIMER` 模态交互 vs `frame_change_post` 帧回调**（`spring_bones.py#L30-L33, L511-L588, L743`）：
   - 与许多实时插件不同，`artellblender/springbones@77ee0fb` **未使用 `depsgraph_update_post`**，而是提供两种互斥模式（UI 上通过 `col.enabled` 互斥锁定 `#L639, L647`）：
     - **交互模式（`SB_OT_spring_modal`，`#L511-L569`）**：执行 `update_bone()` 初始化约束与空物体后，向窗口管理器注册 `wm.event_timer_add(0.02, window=context.window)`（约 50 Hz 定时器 `#L535`）并挂起模态循环；每次收到 `'TIMER'` 事件即调用 `spring_bone(context)` 并返回 `{'PASS_THROUGH'}`（`#L519-L527`），确保拖动父骨骼时质点持续回弹；按 `ESC` 或再次点击触发 `cancel()` 清理定时器和临时约束/空物体（`#L548-L568`）。
     - **动画与烘焙模式（`SB_OT_spring` + `spring_bone_frame_mode`，`#L30-L33, L571-L588, L743`）**：`register()` 全局注册 `@persistent` 函数 `spring_bone_frame_mode` 至 `bpy.app.handlers.frame_change_post`（`#L743`）；`SB_OT_spring` 开启 `scene.sb_global_spring_frame = True` 并构建空物体/约束，后续仅在时间轴播帧或烘焙逐帧推进时才步进物理（`#L31-L33`）。

3. **胶囊体骨骼碰撞、网格三角面碰撞与单轴防穿模锁定**（`spring_bones.py#L72-L372`）：
   - **骨骼胶囊体（线段）碰撞**（`#L72-L128, L186-L201`）：以弹簧骨骼中点 `pose_bone_center = (pose_bone.tail + pose_bone.head) * 0.5` 为检测点，遍历 `sb_bone_collider == True` 的骨骼（支持通过 `sb_include_only` 字符串白名单过滤，默认 `"*"` `#L76-L78`）。调用 `project_point_onto_line(pose_bone_col.head, pose_bone_col.tail, pose_bone_center)` 将检测点钳位投影至碰撞骨段，当距离小于双方半径之和 `pose_bone_col.sb_collider_dist + pose_bone.sb_colliding_dist` 时，产生推力 `col_dir.normalized() * (sb_collider_dist - dist) * sb_collider_force`（`#L81-L88`）。
   - **碰撞单轴锁定（`sb_lock_axis`）**（`#L89-L125, L177-L183`）：针对膝盖/裙摆单侧穿模问题，若推力与骨骼指定局部轴（`+X/-X/+Y/-Y/+Z/-Z`）点积方向违背锁定规则，调用 `project_point_onto_plane` 将 `push_vec` 投影至正交平面并以 `lerp_vec(push_vec, locked_vec, 0.3)` 平滑抑制非法侧移（`#L90-L124`）。
   - **网格三角面精确最近点碰撞**（`#L132-L159, L204-L371`）：通过 `obj.evaluated_get(deps).to_mesh(...)` 获取评估网格，利用 `numpy` 实现的 7 个 Voronoi 区域 3D 点到三角形最近距离投影函数 `project_point_onto_tri(TRI, P)` 计算穿透深度并叠加排斥力（`#L150-L158`）。

4. **旋转追踪（`DAMPED_TRACK`）vs 位移跟随（`COPY_LOCATION`）与烘焙导出流**（`spring_bones.py#L460-L508, L571-L588`）：
   - **约束映射差异**（`#L466-L472`）：
     - `sb_bone_rot = True`（旋转弹簧，适合头发/尾巴链）：`<bone>_spring` 初始化在骨骼末端 `bone_tail`，骨骼添加 `DAMPED_TRACK` 约束（命名为 `'spring'`）指向该空物体，使骨骼绕根部旋转朝向动态质点，自然保持骨骼长度不变且无拉伸变形。
     - `sb_bone_rot = False`（位移弹簧，适合胸/臀等软组织弹性肉感）：`<bone>_spring` 初始化在骨骼根部 `bone_head`，骨骼添加 `COPY_LOCATION` 约束跟随质点产生平移弹跳。
   - **无内置 Bake Operator 的解耦烘焙流**（`#L487-L508, L571-L588`、`README.md#L20-L22`）：插件自身不实现 `bpy.ops.nla.bake` 封装，而是利用 Animation Mode 的 `frame_change_post` 机制配合 Blender 内置 `NLA Bake`（勾选 *Visual Keying*）。烘焙完成后点击 `Stop` 触发 `end_spring_bone()` 删除 `'spring'` 约束与所有 `_spring`/`_spring_tail` 空物体，即可留下纯粹的关键帧动画供 FBX/glTF 导出。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **用原生 Bone Parented Empty 充当目标锚点**：将静止位置计算（`<bone>_spring_tail`）全权交给 Blender 依赖图自带的 `'BONE'` 父子约束，使物理步进循环完全不必手动递归解算母骨骼世界矩阵或反复调用昂贵的 `context.view_layer.update()`（`spring_bones.py#L446-L457` 注释明确提到设置 `matrix_world` 以规避 depsgraph 更新性能损耗）。
  - **碰撞单轴投影抑制（`sb_lock_axis`）**：在弹簧碰撞排斥阶段引入轴向半空间过滤 + 平面投影软混合（`0.3`），用极低成本防止裙摆被推向错误方向（如向前穿入腿后侧）。
  - **全属性支持 `override={'LIBRARY_OVERRIDABLE'}`**：所有骨骼和场景配置均声明了 Library Override 标记（`#L748-L766`），便于资产链接（Link）进镜头文件后独立调参。
- **局限、隐含假设与潜在坑点**（基于 `artellblender/springbones@77ee0fb` 源码实证）：
  1. **局部坐标与世界坐标混用 Bug**：`spring_bone()` 中 `pose_bone.head` / `pose_bone.tail` 取自**骨架局部空间**（`#L82, L135`），而 `emp_head.location`（`#L69`）与网格顶点 `obj.matrix_world @ v_coord`（`#L145`）均在**世界空间**；一旦 Armature 物体本身存在位移、旋转或缩放，碰撞检测位置会彻底偏离骨骼实际位置。
  2. **多网格碰撞器只生效第一个 & 每帧内存/拓扑崩溃风险**：`update_bone()` 在收集网格碰撞体时写了 `break`（`#L476-L482`），导致场景里永远只有第一个开启 `sb_object_collider` 的网格有效；且 `spring_bone()` 每帧对每个碰撞骨骼调用 `object_eval.to_mesh()` 却从不调用 `object_eval.to_mesh_clear()`（`#L140`），同时遍历未应用修改器的 `obj.data.loop_triangles` 去索引 `evaluated_mesh.vertices`（`#L141-L144`），一旦碰撞体挂了 Subdivision/Mirror 等改变顶点数的修改器会直接越界报错。
  3. **Blender 4.0+ 兼容性断裂**：`SB_OT_select_bone` 访问已于 Blender 4.0 移除的 `data_bone.layers` / `data.layers`（`#L602-L604`），点击碰撞体列表的 Select 按钮会抛出 `AttributeError`。
  4. **无时间步长 `dt` 归一化与前向帧序校验**：`bone.speed += base_pos_dir * sb_stiffness`（`#L162`）直接假设固定帧率/固定 50Hz 步长；在帧率变化、时间轴倒放（scrub backward）或连续多帧跳跃时物理状态不会重置且方向失真；此外未对 `sb_spring_bones` 做父优先拓扑排序，依赖 `armature.pose.bones` 默认遍历顺序。
  5. **未定义 `end_spring_bone` 容错细节**：`end_spring_bone()` 首行判断若 `sb_global_spring` 为 True 则尝试移除 `self.timer_handler`（`#L488-L490`），但调用者 `SB_OT_spring` 并未定义 `timer_handler` 属性；另 `update_bone()` 清空集合的 `while i >= 0` 循环以 `i = len(col)` 起始，首轮 `.remove(len)` 越界（`#L384-L394`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **“原生约束锚点 + 运行时求解 + 剥离烘焙”三段式架构**：在任何 DCC（Blender/Maya）或程序化骨骼工具中做次级物理时，复用“辅助锚点追踪父骨骼 → 独立世界空间粒子积分 → 原生 `DAMPED_TRACK` 驱动 → `Visual Keying` 烘焙后一键清除辅助体与约束”的解耦管线，确保零运行期依赖并无缝对接 FBX/glTF 导出。
  2. **复现时必须修补的 4 项工程改造**：① 用 `armature.matrix_world @ pose_bone.head/tail` 统一所有碰撞点至世界空间；② 改用 `bones` 父子拓扑序遍历，并在 `frame_change_post` 中按 `frame == last_frame + 1` 做连续帧检查（跳回起始帧时重置 `speed` 与粒子位置）；③ 网格碰撞使用 BVH (`mathutils.bvhtree.BVHTree.FromObject(obj, deps)`) 替代每帧 `to_mesh()` + Python 双重循环遍历全三角形，性能可提升 1~2 个数量级且无内存泄漏；④ 将骨骼层操作迁移至 Blender 4.0+ `bone.collections`。
- **关联 Pattern**：[游戏可用 3D 角色与道具工程化全链路管线（Game-Ready 3D Character & Prop Pipeline）](../patterns/game-ready-3d-character-and-prop-pipeline.md)
