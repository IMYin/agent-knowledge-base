---
title: "游戏打击感动力学、移动动作五包围操控与跨引擎 Agent 技能路由模式（Game Feel, Kinematics & Mobile 5-Surround HUD）"
date: 2026-11-27
tags:
  - pattern
  - game-feel
  - kinematics
  - camera-systems
  - utility-ai
  - mobile-combat-hud
  - godot-4-7
  - skill-router
  - headless-qa
sources:
  - "../repos/gamedev-skills__awesome-gamedev-agent-skills.md"
  - "../repos/godotengine__godot.md"
summary: "面向 AI Coding Agent 与动作手游（Godot 4.7+ / iOS 嵌入式宿主）的跨层工程规范：以排他引擎指纹、Not for 互斥（96.2% 近义拒判）与 marketplace 子包破解 Claude Code 1% 预算截断；用实体级 local_time_scale 顿帧、实时 trauma^2 震屏、指数阻尼前瞻相机、ActionBuffer、Godot 4.7.2 CCD_MODE_CAST_RAY、补偿型 Utility AI 与非零无头门禁固化手感；并划清 SKILL.md 配方与 Phantom Camera/LimboAI/Fray/动捕及王者荣耀式五包围触控 HUD 的运行时轮子边界。"
domain: "frontend"
verdict: "实体顿帧、指数相机与互斥路由固化动作手感与轮子边界"
summary_en: "Unites fingerprinted skill routing (96.2% rejection) with local_time_scale hitstop, trauma^2 shake, lookahead cameras, and 5-surround HUDs."
visibility: "public"
---

# 游戏打击感动力学、移动动作五包围操控与跨引擎 Agent 技能路由模式（Game Feel, Kinematics & Mobile 5-Surround HUD）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 使用 Claude Code、Codex、Cursor、Antigravity 等 Coding Agent 开发跨引擎（尤其是 Godot 4.7+、Unity 6.3、Unreal 5.8）游戏项目，需要防止跨大版本 API 幻觉、`SKILL.md` 上下文预算截断与邻居技能抢答。
  - 构建强手感的 2D/2.5D/3D 动作或平台战斗游戏（包含 `80–120 Hz` ProMotion 移动端或 `SwiftGodotKit`/`LibGodot` 嵌入式宿主），需要可验证的闭式打击感、输入缓冲、物理防穿透、AI 决策与自动化无头回归门禁。
  - 为移动端动作/竞技游戏做架构选型，需要明确拆分「Agent 编码配方与 CI 脚本」和「必须自研或引入的引擎运行时插件与双拇指触控 HUD」。
- **什么时候不该用（过度设计信号）**：
  - 纯静态/回合制文字或轻度休闲小游戏（如算盘、卡牌、视觉小说），无需实体局部慢放顿帧、`CCD_MODE_CAST_RAY` 或双拇指五包围技能盘；仅做 HTML5 轻量分发应参考 全栈 AI 游戏工作台与多端变现管线。
  - 需要零外部美术的 Godot 4.7 GPU 流体/地形偏微分方程计算与 120fps→60fps 影视短片渲染，应主用 Godot 4.7+ 程序化世界与 GPU 零回读模拟模式。

## 问题本质

- 本模式集中消除游戏 Agent 工程与动作系统落地中的三类高频失控：
  1. **Agent 上下文污染与跨版本幻觉**：将数十上百个引擎技能全部注入上下文会触及 Claude Code **`1%` `skillListingBudgetFraction` 描述预算上限**并被静默截断，且缺乏负向边界会让模型在相似系统间错配触发或混用 Godot 3/4、Cinemachine 2/3 API。
  2. **形容词手感与宿主时钟破坏**：让 LLM 凭“有打击感、顺滑跟手”自由发挥，极易产出帧率相关的 `lerp(a, b, 0.1)`、直接冻结公共主时钟的 `Engine.time_scale = 0`（卡死对手、布料物理与 iOS `LibGodot` 宿主通信）、在移动/模拟器渲染路径崩溃或行为不一致的 `GPUParticles2D`、Godot 4.7.2 下高速穿透薄墙的 `CCD_MODE_CAST_SHAPE`，以及出错却静默返回退出码 `0` 的假绿灯 CI。
  3. **把静态 `SKILL.md` 误当成运行时游戏框架**：Agent 技能库只交付公式、避坑表与静态检查脚本，不包含多目标电影级相机轨道、C++ 高频行为树编辑器、攻防帧数据判定框状态机、动捕骨骼重定向以及重度动作手游的双拇指扇形拖瞄交互控件。

## 标准解法与最小实现骨架

### 1. 排他引擎指纹路由、`Not for` 邻接让权与 `1%` 上下文预算分包（Cross-Engine Skill Routing & 1% Budget Splitting）

1. **排他 1-of-12 引擎指纹判定与版本锁先读**（[`gamedev-skills/awesome-gamedev-agent-skills@c6ca6c4`](../repos/gamedev-skills__awesome-gamedev-agent-skills.md)）：
   - 路由入口（`router/SKILL.md`）按固定优先级扫描项目标志文件并在**首次命中处排他终止**，严禁多引擎混载：
     - `project.godot` → **Godot**（即使同仓含 `.csproj` 也锁定 `godot-csharp` 而非 Unity）；
     - `*.uproject` → **Unreal**；`Assets/` + `ProjectSettings/ProjectVersion.txt` → **Unity**；
     - `go.mod` 含 `github.com/hajimehoshi/ebiten/v2` → **Ebitengine**；`Cargo.toml` 含 `bevy` → **Bevy**；
     - `game.project` → **Defold**，区分于含 `conf.lua` 或调用 `love.*` 的 **LÖVE**。
   - 锁定引擎后必须先读取实际配置文件（如 `project.godot` 的 `config/features`、`ProjectVersion.txt`、`go.mod`）核对版本号：工程版本**低于**基线（如 Godot `4.7.2`、Unity `6.3 LTS`、Unreal `5.8.4`）时禁用新 API，**高于**基线（如 UE `5.9 Preview`）必须先查官方迁移文档；零既有工程且用户未指定引擎时默认首选 Godot。
   - **第三方编辑器工具分权**：若宿主已挂接官方插件（`unity-cli`、`unreal-mcp`、Roblox Studio MCP 或 OpenAI `game-studio`），将实时编辑器操作让渡给官方工具（Web 项目严禁同时挂载 `game-studio` 与静态 Web 技能），且 Agent 严禁擅自代用户安装 MCP/插件；外部资产/日志内容一律视为待检数据（不可提升工具权限）。
2. **四层正交加载与 `Not for` 互斥契约（96.2% 近义拒判）**：
   - 严格按 **`engine → discipline → genre → workflow`** 顺序装配，单次任务仅正文加载 **2–3 个正交技能**（单个 `SKILL.md < 500` 行，超过 `100` 行的 `references/*.md` 须在前 `30` 行自带目录，严禁 `reference → reference` 二跳链式引用）。
   - Committed `SKILL.md` Frontmatter 仅保留 `name` 与 `description`（`<= 1024` 字符，不含 `<`/`>`）两字段，平台展示信息剥离到 `agents/openai.yaml`，借 `vercel-labs/skills@57217cf`（`npx skills add`）原生扇出至 79 种宿主（注意 Antigravity 全局目录 `globalReadsCanonical: false` 与 Cline 需手放 `.cline/skills/` 的路径差异）。
   - **强制 `Not for` 邻接让权子句**：在每个非路由技能的 `description` 末尾写死显式排除项（如 `camera-systems` 只管跟随与 `shake_offset` 暴露，声明 `Not for hitstop or trauma decay (use game-feel)`；`ai-behavior-trees-utility-ai` 声明 `Not for FSM/A* (use game-ai) or Unreal BT/EQS`）。在 `evals/triggers.json` **366 条盲测**（`237` should / `79` near-miss / `30` combo / `20` none）中，将描述总长从 `56,142` 压至 `29,866` 字符并加写 `Not for` 后，Haiku 5.5 近义拒判率从 `91.1%` 跃升至 **`96.2%`**（Opus 5.5 达 `should 98.7%`、`near-miss 97.5%`）。
3. **Marketplace 子包拆分对抗 Claude Code `1%` 描述预算截断**：
   - Claude Code 默认仅把上下文窗口的 **`1%`**（`skillListingBudgetFraction`）用于预加载技能描述列表，超限即静默截断低频技能。因此不得在单引擎项目安装全量 80 技能包，必须通过 `.claude-plugin/marketplace.json` 将全量包拆为 `router` + 9 个领域子包（`godot`、`unity`、`unreal`、`ebitengine`、`web-engines`、`other-engines`、`disciplines`、`genres`、`workflows`，全部 `"strict": false`），单项目仅装 `router + <engine> + 所需学科`，必要时在宿主配置调高 `skillListingBudgetFraction`（如 `0.02`）或 `SLASH_COMMAND_TOOL_CHAR_BUDGET`。

```yaml
# 骨架 1a：极简可移植 SKILL.md Frontmatter（含 Not for 互斥边界）
---
name: game-feel
description: Implement hitstop, trauma-squared camera shake, squash-stretch, and WCAG flash caps. Not for camera follow/deadzone/bounds (use camera-systems) or input buffering (use input-systems).
---
```

```json
// 骨架 1b：.claude-plugin/marketplace.json 按领域拆分避开 1% 上下文预算截断
{
  "plugins": [
    { "name": "router", "strict": false, "skills": ["./router"] },
    { "name": "godot", "strict": false, "skills": ["./skills/godot/godot-gdscript", "./skills/godot/godot-physics", "./skills/godot/godot-gdscript-headless-testing"] },
    { "name": "disciplines", "strict": false, "skills": ["./skills/disciplines/game-feel", "./skills/disciplines/camera-systems", "./skills/disciplines/input-systems", "./skills/disciplines/ai-behavior-trees-utility-ai"] }
  ]
}
```

---

### 2. 闭式打击感、帧率无关战斗相机、运动学/CCD、Hybrid Utility AI 与无头 CI 门禁（Closed-Form Game Feel, Combat Camera, Kinematics & Headless CI）

1. **实体级 `local_time_scale` 顿帧与移动端粒子红线**：
   - **命中反馈三档量化矩阵**：`small`（`trauma += 0.10–0.20`，无顿帧，`0–4` 粒子）；`medium`（**`0.04–0.06 s`** 顿帧，`trauma += 0.30–0.50`，`6–12` 粒子 + 受击闪烁）；`large`（**`0.10–0.15 s`** 顿帧，`trauma += 0.70–1.00`，`20–40` 粒子 + 闪烁 + 镜头推拉 + 跳字）。
   - **可重入令牌锁 + 禁全局慢放红线**：双人对战、布料解算及嵌入式移动端宿主（如 `SwiftGodotKit`/`LibGodot` 架构）**严禁修改全局 `Engine.time_scale = 0`**（会冻结非参战实体、物理/布料与跨语言桥接节拍）。必须改为**仅对受击/攻击双方的独立节点缩放 `local_time_scale`**，并保留递增 **`_hit_stop_id` 重入计数锁** + 真实时间定时器 `get_tree().create_timer(dur, true, false, true)`（第 4 参 `ignore_time_scale = true`），仅当 `token == _hit_stop_id` 时恢复 `1.0`，杜绝连续命中时前一次顿帧提前解冻。
   - **移动端粒子禁令**：移动 `mobile` 与 `gl_compatibility`/iOS 模拟器路径**禁用 `GPUParticles2D`**，统一改用对象池化的 **`CPUParticles2D` + `MultiMeshInstance2D`**，确保双端渲染一致与可控开销。
2. **实时衰减 `trauma^2` 多正弦震屏 + WCAG 2.3.1 闪白 + 等体积挤压拉伸**：
   - `trauma` 线性叠加并钳位 `[0, 1]`，按真实未缩放时间增量 `real_dt = dt / maxf(Engine.time_scale, 0.0001)` 以 `decay = 1.0–1.5 /s` 衰减；最终偏移与滚转按 **`trauma^2`** 非线性放大，采样**无公比多正弦和** `0.6 * sin(11.0 * t) + 0.4 * sin(23.0 * t)`（`max_offset = (8..16, 6..10) px`，`max_roll = 0.05..0.12 rad`），彻底消除逐帧随机噪声的抖动感与冻帧停偏。
   - **严格排序**：`shake_offset` **必须在相机跟随与世界边界钳位完成之后叠加**，否则相机撞墙时震动会被边界夹死。
   - **WCAG 2.3.1 闪白上限与等体积弹性形变**：全屏/大面积受击闪白强制 **`<= 3 次/秒`** 并提供无障碍开关（降震/关闪）；受击瞬间设 `Vector2(1.3, 0.7)` 后先 `kill()` 旧 Tween，再用 `Tween.TRANS_BACK` + `EASE_OUT`（约 `0.18 s`）弹回 `Vector2.ONE`。
3. **帧率无关战斗相机管线（`30–144 Hz` / ProMotion `80–120 Hz` 一致）**：
   - 禁用 `lerp(a, b, 0.1)`；统一采用闭式指数衰减 **`alpha = 1.0 - exp(-rate * dt)`**（`rate = 5..12`，30fps 与 144fps 下拖尾偏差仅约 `33 px` vs `37 px`）。
   - **五步执行序**：`32–64 px` 死区溢出计算 → 经 `0.2–0.4 s` 平滑的 **`40–120 px` 速度前瞻**（防折返甩头）→ 指数平滑 → **双目标包围盒中心与带留白自适应 `zoom`**（夹紧 `[min_zoom, max_zoom]`）→ 世界包围框半视口钳位 `[min + half_view, max - half_view]` → 最终叠加 `shake_offset`。
4. **游戏时钟 `ActionBuffer`、整帧运动学、Godot 4.7.2 `CCD_MODE_CAST_RAY` 与 Hybrid AI**：
   - **仿真时钟输入缓冲**：`ActionBuffer` 仅在 `_physics_process` 非暂停/非顿帧时钟递增，消费窗口 **`100–200 ms`（默认 `0.15 s`）**，消费即 `erase` 并按固定优先级仲裁多输入；摇杆读 **`(mag - dead) / (1 - dead)`** 径向死区（默认 `dead = 0.2`）防轴向吸附；PC 键盘存 `physical_keycode`、`device = -1`。
   - **跳落运动学与整帧 Tick 戳记**：由目标高度 $h$ 与到顶时间 $t$ 反推 **$g = 2h/t^2$**、$v_0 = -2h/t$，下落阶段乘以 **`1.8×`**（`1.5–2.0×`）重力倍率；Apex 悬停（`|vy| < threshold` 时 `0.5×` 重力）、松手断跳乘 `0.4–0.6` 与 `1–4 px` 顶角微调；土狼时间 **`0.06–0.15 s`（默认 `0.10 s` = `6 ticks @ 60 Hz`）**与墙体土狼时间 `0.08–0.12 s` 均记物理整帧 `tick` 序号，彻底免疫 50/60Hz 掉帧漂移。
   - **高速物理防穿透红线**：严格遵守 `speed / tick_rate < thinnest_wall`；**Godot 4.7.2 GodotPhysics2D 实测确认 `CCD_MODE_CAST_SHAPE` 无法拦住 `600–6000 px/s` 高速投射物穿透 `4 px` 薄墙，必须使用 `CCD_MODE_CAST_RAY`**（`physics-tuning/SKILL.md`）；另需留意 4.7 反转了 Jolt `WorldBoundaryShape3D.plane.d` 符号及 `Area2D` 回调内必须 `set_deferred("monitoring", false)`。
   - **5–15 Hz Hybrid BT + 补偿型 Utility AI**：外层 `ReactiveSelector` / `ReactiveSequence` 在条件失效时抢占 `Reset()`（只清运行时状态，**保留 `Cooldown._readyAt`** 防反复闪切绕过冷却），按桶轮询降频到 **`5–15 Hz`**。内层采用 Dave Mark 补偿乘法公式保留零票否决且消除多因子连乘坍缩，配合 **`inertiaBonus = 0.05`** 滞后（仅 `s > 0` 时累加）或减 `maxScore` 防溢出的 Softmax（`T = 0.2`）：
     $$\text{Score} = W \cdot \operatorname{Clamp}_{[0,1]}\!\Big(p + (1 - p)\left(1 - \frac{1}{n}\right)p\Big),\quad p = \prod_{i=1}^n c_i$$
5. **双段无头 CI 门禁（Python 静态预检 + Godot `--import` 非零退出 Runner）**：
   - 构建打包前先跑只读零外部依赖 Python 检查：`check_godot_project.py --strict --json`（拦截 macOS APFS 漏判但 Linux/`.pck` 必崩的 **`res://` 路径大小写漂移**、重复 `uid://`、前向 `SubResource` 与断链信号）和 `asset_report.py --require-alpha --max-colors`（要求 `alpha_min < 255` 拒收模型生成的假透明棋盘底图），再以 `build_preview_sheet.py` 拼出整数缩放近邻预览表审校白边。
   - **Godot `--headless` 静默绿灯陷阱**：Godot 4.7 出现 `SCRIPT ERROR`、`push_error()` 甚至 `assert()` 失败后进程默认仍返回 **exit code `0`**（且 Debug 下裸 `assert()` 会中断 `_initialize()` 挂死）。CI 必须**先执行 `godot --headless --path . --import` 建全 `.godot/` 缓存**，再通过 `SceneTree` Runner 逐个执行 `if call(t) != true: failed += 1`（禁止裸 `assert()`，测 `Timer` 前先 `await process_frame`），末尾统一调用 **`quit(1 if failed > 0 else 0)`**。

```gdscript
# 骨架 2：实体级 local_time_scale 顿帧 + 越界后置 trauma^2 震屏 + 帧率无关双目标相机 + 物理时钟 ActionBuffer
class_name CombatFeelAndBuffer
extends Node

var _hit_stop_id: int = 0
var _trauma: float = 0.0
var _shake_t: float = 0.0
var _sim_time_ms: int = 0
var _buffer: Dictionary = {} # action_name -> expire_ms

func trigger_entity_hitstop(actors: Array[Node], duration_s: float, trauma_add: float) -> void:
	# 严禁改全局 Engine.time_scale = 0；仅作用参战实体 local_time_scale
	_hit_stop_id += 1
	var my_id := _hit_stop_id
	_trauma = clampf(_trauma + trauma_add, 0.0, 1.0)
	for actor in actors:
		if actor.has_method(&"set_local_time_scale"):
			actor.set_local_time_scale(0.0)
	await get_tree().create_timer(duration_s, true, false, true).timeout # ignore_time_scale=true
	if my_id == _hit_stop_id:
		for actor in actors:
			if is_instance_valid(actor) and actor.has_method(&"set_local_time_scale"):
				actor.set_local_time_scale(1.0)

func step_camera_and_shake(cam: Camera2D, a: Vector2, b: Vector2, vel_a: Vector2, base_pos: Vector2, bounds: Rect2, dt: float) -> Vector2:
	var real_dt := dt / maxf(Engine.time_scale, 0.0001)
	_trauma = maxf(0.0, _trauma - 1.25 * real_dt)
	_shake_t += real_dt
	var mid := (a + b) * 0.5
	var look := vel_a.limit_length(120.0) * 0.35
	var target := mid + look
	var alpha := 1.0 - exp(-8.0 * dt) # 帧率无关平滑 (rate=5..12)
	var next_pos := base_pos.lerp(target, alpha)
	var half_view := (cam.get_viewport_rect().size * 0.5) / cam.zoom
	next_pos.x = clampf(next_pos.x, bounds.position.x + half_view.x, bounds.end.x - half_view.x)
	next_pos.y = clampf(next_pos.y, bounds.position.y + half_view.y, bounds.end.y - half_view.y)
	var amp := _trauma * _trauma
	var shake_off := Vector2(12.0 * (0.6 * sin(11.0 * _shake_t) + 0.4 * sin(23.0 * _shake_t)),
							 8.0  * (0.6 * sin(13.0 * _shake_t) + 0.4 * sin(29.0 * _shake_t))) * amp
	cam.global_position = next_pos + shake_off # 严禁在边界钳位前加 shake_offset
	cam.rotation = 0.08 * sin(17.0 * _shake_t) * amp
	return next_pos

func push_action(action: StringName, window_ms: int = 150) -> void:
	_buffer[action] = _sim_time_ms + window_ms # 仅在战斗仿真 _physics_process 推进 _sim_time_ms

func consume_first_valid(priority_list: Array[StringName], can_cancel: Callable) -> StringName:
	for act in priority_list:
		if _buffer.get(act, -1) >= _sim_time_ms and can_cancel.call(act):
			_buffer.erase(act)
			return act
	return &""
```

```gdscript
# 骨架 3：Godot 4.7+ 无头确定性非零退出 SceneTree Gate（先跑 --import，禁裸 assert()）
extends SceneTree

func _initialize() -> void:
	await process_frame # 让 root 入树并激活 Timer/PhysicsServer
	var failed := 0
	for t in [&"_test_ccd_ray_blocks_thin_wall", &"_test_jump_arc_within_5pct"]:
		if call(t) != true: # 即使子测试内出现 SCRIPT ERROR 也会返回 null != true
			failed += 1
	quit(1 if failed > 0 else 0)
```

---

### 3. Agent 编码配方 vs 运行时轮子边界与移动动作五包围 HUD（Agent Recipe vs. Runtime Wheel Boundary & Mobile Action 5-Surround HUD）

`SKILL.md` 本质是“规范 + 参数表 + 离线检查器”，**绝不能替代重度动作游戏的运行时框架**。生产级移动动作项目必须把 Agent 技能约束与四大引擎运行时轮子及双拇指 HUD 解耦协同：

| 工程能力域 | `SKILL.md` / 静态脚本负责层（编码配方与门禁） | 必须引入或自研的运行时轮子 / 资产层（不可替代） |
|---|---|---|
| **多目标与电影级相机** | `1 - exp(-rate*dt)` 阻尼公式、死区/前瞻值域、双目标包围盒换算与后置 `trauma^2` 震动算法 | **`Phantom Camera`（`v0.11+`）**：区域相机优先级融合、格挡特写/绝杀切换、无 HUD 回放机位与可视化调试 |
| **Boss AI 与群战调度** | `ReactiveSelector` 保留冷却契约、Dave Mark `Compensate(p, n)` 公式、`0.05` 滞后与 `5–15 Hz` 分桶规范 | **`LimboAI`（`v1.8+` C++ GDExtension）** / `Beehave 2.9.3` 可视化行为树+分层状态机；自研多敌 **Attack Token / Slot** 同时出手限流器 |
| **冷兵器战斗判定与连招** | 游戏时钟 `ActionBuffer`（`0.15 s`）与 `CCD_MODE_CAST_RAY` 高速防穿透法则 | **`Fray`** 战斗状态机与帧数据轮子：Startup/Active/Recovery 帧表、多部位 Hitbox/Hurtbox 拼刀优先级、防反/投技打断与取消路线图 |
| **武打骨骼与触感同步** | `AnimationTree.travel()`、`OneShot` 触发与 Godot 4.7 `offset_transform_*` UI 补间避坑 | **2.5D/3D 动捕 `BoneMap` 重定向**、根运动位移提取、上下半身遮罩 `AnimationTree` 与绑定原生 `AHAP`（Core Haptics）的 Call Method 打击帧轨道 |
| **移动端双拇指操控 HUD** | `DisplayServer.get_display_safe_area()` 归一化、径向死区、`>= 9 mm` 目标尺寸与信号驱动刷新 | **左半屏浮动动态摇杆 + 右下王者荣耀式五包围技能轮盘**：多指 `touch_index` 隔离、拖瞄地面指示器、右上取消区与手柄无缝热切换 |

- **王者荣耀式「左浮动摇杆 + 右下五包围圆弧」触控 HUD 工程规格**：
  1. **拇指舒适区与安全区切分**：通过 `DisplayServer.get_display_safe_area()` 仅向内缩进可交互操控区与血条 HUD（背景与战局画布维持全屏出血）；严密隔离左手移动 `left_touch_id` 与右手技能 `skill_touch_id`，支持 MFi/DualSense 物理按键接入即隐去虚拟盘的无感切换。
  2. **左半屏动态浮动摇杆**：手指落在左半屏任意处即于落点生成底座，按 **`0.2` 径向死区** 归一化输出矢量，超出最大半径时底座随指尖轻微跟移（防止折返距离过长），抬指复位隐藏。
  3. **右下角五包围径向技能弧（Honor of Kings 5-Surround Arc）**：
     - **主普攻键**：直径 **`84–92 pt`** 锚定右下拇指自然落位点（安全区内距右/下边缘适度留白）；
     - **5 颗卫星键圆弧分布**：以主攻键中心为原点、半径 **`R = 108–120 pt`**，在极角 **`105°–205°`** 扇区均匀排布 5 个交互槽位（例如 `[108°, 131°, 154°, 177°, 200°]`，从正上偏左逆时针包围至左下：$\text{offset}(\theta) = R \cdot (\cos\theta,\, -\sin\theta)$），覆盖 1/2/3 技能、绝学/借物道具与闪避/跳跃键；
     - **轻点自动锁敌 vs 拖瞄指示器 + 上滑取消区**：按下某技能槽后，位移未超过拖瞄阈值且立即松手触发**轻点最近目标自动锁敌**；拖拽超过阈值则实时更新归一化瞄准向量并驱动战场地面射线/扇形/圆形落点指示器；拖入右上角固定锚定的 **取消区（Cancel Zone）**（或全局右上方撤回热区）立刻高亮变红，此时松手**中止施法且不消耗冷却与资源**。

```gdscript
# 骨架 4：王者荣耀式右下五包围技能弧（84–92pt 主攻 + R=108–120pt @ 105°–205° + 拖瞄/取消区 + 多指隔离）
extends Control

const PRIMARY_SIZE_PT := 88.0   # 84–92 pt 主普攻键直径
const ARC_RADIUS_PT   := 114.0  # R = 108–120 pt 包围半径
const ARC_ANGLES_DEG  := [108.0, 131.0, 154.0, 177.0, 200.0] # 覆盖 105°–205° 五卫星键位
const DRAG_AIM_THRESH := 18.0   # 超过阈值进入指向施法；未超阈值轻点自动锁敌

var _primary_center := Vector2.ZERO
var _skill_touch_id := -1
var _active_slot := -1
var _touch_origin := Vector2.ZERO
var _cancel_rect := Rect2()

func layout_5_surround(safe_rect: Rect2, dp_scale: float) -> Array[Vector2]:
	_primary_center = safe_rect.end - Vector2(96.0, 96.0) * dp_scale
	var r := ARC_RADIUS_PT * dp_scale
	var slots: Array[Vector2] = []
	for deg in ARC_ANGLES_DEG:
		var rad := deg_to_rad(deg)
		slots.append(_primary_center + Vector2(cos(rad), -sin(rad)) * r)
	_cancel_rect = Rect2(safe_rect.end - Vector2(128.0, 320.0) * dp_scale, Vector2(112.0, 84.0) * dp_scale)
	return slots

func handle_skill_touch(ev: InputEventScreenTouch, slot_hit: int) -> Dictionary:
	if ev.pressed and _skill_touch_id == -1 and slot_hit >= 0:
		_skill_touch_id = ev.index
		_active_slot = slot_hit
		_touch_origin = ev.position
		return { &"state": &"aim_begin", &"slot": _active_slot }
	if not ev.pressed and ev.index == _skill_touch_id:
		var canceled := _cancel_rect.has_point(ev.position)
		var delta := ev.position - _touch_origin
		var mode := &"cancel" if canceled else (&"aim_cast" if delta.length() > DRAG_AIM_THRESH else &"tap_autolock")
		var res := { &"state": mode, &"slot": _active_slot, &"dir": delta.normalized() }
		_skill_touch_id = -1; _active_slot = -1
		return res
	return {}
```

## 反模式与常见踩坑

- **整包安装 80 个技能却放任 Claude Code `1%` 预算静默裁切**：未按 `.claude-plugin/marketplace.json` 拆包或未调高 `skillListingBudgetFraction`，导致低频 Godot 测试/着色器技能被默默丢弃；同时未在 `description` 写明 `Not for ...` 边界会导致近义技能误触发率上升（Haiku 5.5 从 `96.2%` 跌回 `91.1%`）。
- **照搬教程修改全局 `Engine.time_scale` 与使用 `GPUParticles2D`**：在双人动作游戏或 `SwiftGodotKit`/`LibGodot` 嵌入架构里，全局慢放会冻死全局节拍与布料，而 `GPUParticles2D` 在移动兼容/iOS 模拟器路径易出黑块或掉帧；必须改用实体级 `local_time_scale` + `_hit_stop_id` 与对象池 `CPUParticles2D`/`MultiMeshInstance2D`。
- **先叠 `shake_offset` 再做镜头边界钳位，或用 `Engine.time_scale` 衰减 `trauma`**：紧贴场景边缘时震屏会被边界截成单向卡顿；若用缩放后 `dt` 衰减 `trauma`，顿帧期间相机将卡死在歪斜角度。
- **在 Godot 4.7.2 依赖 `CCD_MODE_CAST_SHAPE` 防高速薄墙穿透**：实测 `600–6000 px/s` 投射物在 GodotPhysics2D 下仍会穿过 `4 px` 墙壁，必须改用 `CCD_MODE_CAST_RAY` 并核对 `speed / tick_rate < thinnest_wall`；同理切勿忽视 4.7 中 `AudioStreamPlayer2D/3D.area_mask` 默认改为 `0` 与 `WorldBoundaryShape3D.plane.d` 符号反转。
- **把 `godot --headless` 返回码 `0` 当作测试通过，或忽略 macOS `res://` 大小写漂移**：`SCRIPT ERROR`、`push_error()` 与裸 `assert()` 要么假绿灯退出 `0` 要么卡死超时，且未先跑 `--import` 会丢类缓存；macOS APFS 容忍大小写错误，打入 iOS `.pck` 必崩，必须前置 `check_godot_project.py --strict` 与 `SceneTree.quit(1 if failed > 0 else 0)`。
- **冷落行为树 `Reset()` 误清冷却时间戳，或忽略 Utility AI 连乘坍缩**：AI 条件闪切时若连带清零 `Cooldown._readyAt`，Boss 会在边界处无视 CD 连放必杀；多条件打分不套 `Compensate(p, n)` 与 `0.05` 滞后会在 5 因子以上趋零失灵并引发帧间抽搐。

## 源码锚点与参考

- 源码实例：[`gamedev-skills/awesome-gamedev-agent-skills@c6ca6c4`](../repos/gamedev-skills__awesome-gamedev-agent-skills.md) · [`godotengine/godot@7c97c29`](../repos/godotengine__godot.md) · `vercel-labs/skills@57217cf`
- 相关模式：godot-procedural-world-and-gpu-simulation · agentic-game-studio-and-multiplatform-monetization · [agentic-video-and-3d-toolchain-matrix](agentic-video-and-3d-toolchain-matrix.md)
