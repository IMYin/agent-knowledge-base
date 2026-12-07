---
title: "gamedev-skills/awesome-gamedev-agent-skills"
date: 2026-11-27
repo: "gamedev-skills/awesome-gamedev-agent-skills"
commit: "c6ca6c4"
tags:
  - agent-skills
  - gamedev
  - godot
  - game-feel
  - skill-router
  - combat-systems
  - asset-pipeline
summary: "面向 12 款主流游戏引擎的 Agent Skills 模块化知识库与 CI 验证体系（1 路由 + 79 技能）：以引擎指纹分包与 29,866 字符极简描述突破 Claude Code 1% skillListingBudgetFraction 截断上限，内置纯标准库/Pillow 确定性校验器、366 题触发评测集及覆盖 Godot 4.7.2、动作打击感、镜头、输入缓冲与 Hybrid BT/Utility AI 的数值化工程配方。"
domain: "frontend"
verdict: "引擎指纹分包破预算截断，79 项游戏手感技能配确定性校验"
summary_en: "79-skill game-dev knowledge base for 12 engines breaking Claude's 1% listing budget via engine routing, deterministic validators, and 366 evals."
visibility: "public"
---

# gamedev-skills/awesome-gamedev-agent-skills

> 仓库地址：https://github.com/gamedev-skills/awesome-gamedev-agent-skills · 审计版本：`gamedev-skills/awesome-gamedev-agent-skills@c6ca6c4` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：遵循开放 [Agent Skills](https://agentskills.io) 标准的跨引擎游戏开发技能目录（共 **80** 份 `SKILL.md` = `1` 份主路由 `router` + `79` 份专项技能，外加按需加载的 `references/`、`scripts/` 与 `assets/`），服务使用 Claude Code、Cursor、Codex、Antigravity、Gemini CLI 等编码 Agent 的独立开发者与游戏工程团队（`docs/COMPATIBILITY.md#L1-L75`）。
- **相比常规做法解决的关键痛点**：
  1. **对抗「1% 上下文描述预算截断」**：Claude Code 默认将所有已装技能的 `description` 限制在上下文窗口 `1%` 的列表预算内（`skillListingBudgetFraction`），超出即静默丢弃冷门技能（`docs/COMPATIBILITY.md#L84-L88`，`evals/RESULTS.md#L29-L32`）。全仓最初改写版本总描述达 **56,142 字符**，最终通过严格限长（`<= 1024` 字符）、在 `description` 内显式声明 `Not for ...` 边界与 `.claude-plugin/marketplace.json` 按引擎拆包，把全量描述压至 **29,866 字符**，并由 `router` 按「1 引擎 + 1~2 学科/类型」最小化读取正文。
  2. **用可验证数值配方 + 无头测试脚本取代 LLM 空洞形容词**：在移动、平台跳跃、打击感、镜头、AI、音频响度等模块中直接给出经真实工具链（Godot `4.7.2` headless、`.NET 10`、`glslangValidator`、`ffmpeg ebur128`）跑通的闭式公式、阈值区间与可返回非零退出码的回归测试模板，防止 Agent 混淆 Godot 3.x/4.x、Cinemachine 2.x/3.x 或编造不存在的引擎 API。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：
  - 全仓共 **293** 个非 `.git` 文件：`.md` **213**、`.py` **37**、`.yaml` **12**、`.go` **8**、`.json` **5**、`.gd` **5**、无后缀脚本 **3**、`.luau` **3**、`.png` **2**、`.txt` **2**、`.svg` **1**、`.yml` **1**、`.html` **1**。
  - **0 个运行时引擎插件**：无 C++ GDExtension、无 Godot Addon、无 Unity Package 运行时代码；所有 Python 校验脚本仅依赖 Python 3.10+ 标准库，仅光栅图质检脚本额外依赖 `Pillow>=10,<14`（`skills/disciplines/create-game-assets/SKILL.md#L120-L122,L197`）。
- **关键目录树与职责划分**（`SKILL.md` 总数 **80**）：
  - `router/`（**1** 技能）：主调度入口 `SKILL.md` + `references/{engine-detection,routing-table,custom-engines}.md`。
  - `.claude-plugin/marketplace.json`：定义全量包 `gamedev`、`router` 及 9 个按领域拆分的子插件包。
  - `skills/godot/`（**16** 技能，基线 Godot `4.7.2`）：覆盖 GDScript、C#、节点/场景、信号/组、2D 移动、Tilemap、物理、UI Control、动画、着色器、3D、Resources、音频、多人联机、导出、无头测试。
  - `skills/unity/`（**9** 技能，基线 `6.3 LTS / 6000.3`）、`skills/unreal/`（**6** 技能，基线 `5.8`）、`skills/ebitengine/`（**1** 技能，基线 `v2.10.6`）、`skills/web-engines/`（**6** 技能：Phaser `4.2.1`、PixiJS `8.22`、three.js `r187`）、`skills/other-engines/`（**12** 技能：Bevy `0.20`、pygame-ce `2.5.8`、LÖVE `11.5`、Defold `1.14.1`、Roblox 8 项）。
  - `skills/disciplines/`（**15** 跨引擎学科）：`create-game-assets`、`game-ai`、`ai-behavior-trees-utility-ai`、`procedural-gen`、`dialogue-systems`、`save-systems`、`audio-design`、`shader-programming`、`physics-tuning`、`level-design`、`input-systems`、`game-feel`、`game-ui-ux`、`camera-systems`、`performance-optimization`。
  - `skills/genres/`（**9** 类型模板）：`platformer`、`roguelike`、`rpg`、`fps-shooter`、`tower-defense`、`card-game`、`visual-novel`、`survival-crafting`、`puzzle`（**注**：无专门的 `action`、`fighting` 或 `beat-em-up` 格斗/近战动作类型技能）。
  - `skills/workflows/`（**5** 流程）：`game-jam`、`prototype-fast`、`steam-publish`、`itch-publish`、`game-docs`。
  - `scripts/`、`evals/`、`tests/`、`docs/`：CI 静态校验器、366 条触发评测集与 19 个单元测试模块（`tests/test_*.py`）。

## 核心实现源码级剖析（附文件路径与行号）

### 1. Layer 1 · Router 引擎探针、最小技能路由与 1% Skill Budget 分包架构

1. **排他性引擎指纹扫描与版本锁先读**（`router/SKILL.md#L53-L88`，`router/references/engine-detection.md#L1-L74`）：
   - 按精确优先级扫描 12 类项目特征文件并**在首次命中处排他停止**（如 `project.godot` → Godot、`*.uproject` → Unreal、`Assets/` **且** `ProjectSettings/ProjectVersion.txt` → Unity、`go.mod` 含 `ebiten/v2` → Ebitengine、`Cargo.toml` 含 `bevy` → Bevy 等）。
   - 专门内置 **7 条消歧规则**（`engine-detection.md#L46-L74`）：例如存在 `project.godot` 时即便同仓有 `.csproj` 也强制判定为 Godot C#（`godot-csharp`）而非 Unity；区分 Defold（`game.project`）与 LÖVE（`conf.lua` 或调用 `love.*` 的 `main.lua`）及纯 Lua；同一 `package.json` 含多个 Web 渲染器时以当前文件实际 `import` 为准。
   - **强制先读锁死版本**：要求先查 `project.godot` 的 `config/features`、`ProjectVersion.txt`、`.uproject`、`go.mod` 等，若项目版本低于仓库基线不得使用新 API，高于基线则先提示用户并核对迁移指南（`router/SKILL.md#L77-L88`）。
2. **三类可叠加分类、重叠裁决与渐进式披露**（`router/SKILL.md#L90-L282`，`router/references/routing-table.md#L105-L206`）：
   - 每次任务只装配「**1 引擎技能集（若已知）+ 按需 Discipline + 最多 1 个 Genre + 独立 Workflow**」，严格按照 `engine → discipline → genre → workflow` 顺序加载（通常仅读取 **2~3** 个 `SKILL.md` 正文，禁止整目录预读；`references/` 仅在子任务触及深度参数时按需打开）。
   - **所有权冲突裁决表**（`router/SKILL.md#L163-L180`）：明确双技能交叉时的主责方，例如「coyote time / 跳跃缓冲 / 可变跳高」归 `platformer` 主导而非 `input-systems`；「纯概念 BT/Utility AI」归 `ai-behavior-trees-utility-ai` 而非 `game-ai`；「HUD 规范 vs 控件 API」分别由 `game-ui-ux` 与 `godot-ui-control` 联合接管；并硬性列出 4 类**无归属关键词陷阱**（游戏内 Steamworks SDK、Unity VFX Graph、UE 源码编译、React Three Fiber）与诚实缺口清单，禁止模型幻觉编造技能名（`routing-table.md#L153-L206`）。
   - **第三方官方编辑器工具分工**（`router/SKILL.md#L231-L252`）：当会话已挂载 Unity/Roblox Studio/Unreal MCP 或 OpenAI `game-studio` 时，交由官方插件执行实时编辑器操作，本仓库仅提供模式规范与验证脚本；Web 游戏严禁同时加载 `game-studio` 与本仓 Web 技能；**严禁主动替用户安装任何插件或 MCP**。
3. **Marketplace 分包抗截断机制**（`.claude-plugin/marketplace.json#L7-L256`，`docs/COMPATIBILITY.md#L84-L97`）：
   - 将 80 份 `SKILL.md` 拆分为 1 个全量包 `gamedev` + `router` + 9 个子包（`godot`、`unity`、`unreal`、`ebitengine`、`web-engines`、`other-engines`、`disciplines`、`genres`、`workflows`），全部设 `"strict": false` 以显式路径挂载。用户在单引擎项目下只需安装 `router` + 对应引擎子包（如 `godot` 仅 16 个技能），彻底避开 Claude Code `1%` 上下文窗口（`skillListingBudgetFraction`）下的描述截断。

### 2. Layer 2 · 确定性 Skill Linter、触发率基准评测与光栅资产质检管线

1. **纯标准库 Skill CI 校验器**（`scripts/validate-skills.py#L17-L434`）：
   - **硬错误门禁**：`SKILL.md` 行数必须 `< 500`（`MAX_LINES = 500`）；YAML Frontmatter 仅允许 `name` 和 `description` 两键（`ALLOWED_FRONTMATTER`，拒绝平台私有字段以保持可移植性，见 `docs/COMPATIBILITY.md#L90-L107`）；`name` `<= 64` 字符、小写连字符且必须严格等于父目录名；`description` `<= 1024` 字符且禁止 `<`/`>`；技能目录只允许 `{SKILL.md, agents, assets, references, scripts}`；校验所有 fenced code 外的 Markdown/HTML 相对路径链接与 `assets/*.json` 语法。
   - **结构同步校验**：`validate_openai_yaml()` 要求 `agents/openai.yaml` 的 `short_description` 在 `25–64` 字符之间且 `default_prompt` 必须提及 `$<skill_name>`（`#L129-L150`）；`validate_marketplace()` 核验 `.claude-plugin/marketplace.json` 中 `gamedev` 及 9 个分类子包与磁盘文件集合 1:1 完全相等（`#L318-L374`）；`validate_router_and_catalog()` 强制每个非路由技能出现在 `routing-table.md` 中，且 `README.md` 声明的精确技能总数（`79 skills`）一致（`#L377-L393`）。
   - **作者规范告警（`--strict` 转失败）**：非路由技能 `description` 须含 `Not for ...` 邻接边界子句；正文须含 `## Gotchas` 章节；超过 **100** 行的 `references/*.md` 必须在首 **30** 行内提供目录，且禁止引用同目录其他 `references/*.md`（强制由 `SKILL.md` 统一挂载，避免多跳加载，见 `#L221-L256`）。
2. **盲测触发评估框架与实测数据**（`scripts/run-trigger-evals.py#L25-L453`，`evals/README.md#L12-L91`，`evals/RESULTS.md#L6-L60`）：
   - `evals/triggers.json` 共收录 **366** 条真实口语化请求：`237` 条 `should`（每技能 `>= 3` 条）、`79` 条 `near-miss`（每技能 `>= 1` 条，专挑易混淆邻居关键词）、`30` 条 `combo`（2~3 技能协同）与 `20` 条 `none`（非游戏请求）。
   - 评测器将所有 `name + description` 注入 `selector_prompt()`，通过标准输入驱动外部裁判 CLI（如 `claude -p`、`codex exec -`，零内置 API Key），解析最后一段 JSON 数组并忽略 `router` 计分。
   - **2026-11-11 公开基准（Opus 5.5 / Haiku 5.5）**：精简到 `29,866` 字符并加入 `Not for` 边界后，Opus 5.5 达 **Precision 0.973 / Recall 0.963**（`should 98.7%`、`near-miss 97.5%`、`combo 80.0%`、`none 100%`）；Haiku 5.5 的 `near-miss` 拒判率从改版前 **91.1%** 显著跃升至 **96.2%**（`combo 90.0%`、`Precision 0.945 / Recall 0.966`）。
3. **零 LLM 光栅资产质检与预览拼图管线**（`skills/disciplines/create-game-assets/SKILL.md#L102-L174`，`scripts/asset_report.py#L18-L137`，`scripts/build_preview_sheet.py#L16-L85`，`references/art-direction.md#L8-L69`，`references/raster-pipeline.md#L6-L62`）：
   - **规范化工作流**：先用 `assets/art-direction-brief.md` 锁定 10 维视觉轴（禁止用「beautiful/cinematic」或活体画师名替代系统参数），建 `assets/asset-manifest.json` 跟踪 `technical` 与 `verification.technical_checks_passed` 字段及 Steam 生成式 AI 披露来源（`assets/asset-manifest.json#L10-L38`）。
   - **`asset_report.py` 确定性门禁**：基于 Pillow 10+ 校验尺寸（`--expect-size WxH`）、调色板上限（`--max-colors N`，通过 `getcolors(maxcolors=N+1)` 判超限）与真透明通道（`--require-alpha` 不仅查 `A` 通道存在性，还强制 `alpha_min < 255`，**直接拦截模型画出的伪棋盘格/纯色假透明图**），并输出 `transparent_pixels` 与 `content_bounds`（`alpha.getbbox()`）JSON 报告供 CI 阻断。
   - **`build_preview_sheet.py` 接触表核验**：按路径排序输入，渲染 `#c9c9c9`/`#eeeeee` `12 px` 棋盘底，用 `Image.Resampling.NEAREST` 整数倍缩放（`scale >= 1` 时 `math.floor(scale)`）居中拼入深灰底（`#202124`，默认 `4` 列、`192 px` 格、`12 px` 间距），供人工/模型肉眼检查边缘白边光晕（alpha fringe）、体积漂移与底座偏移（注：边缘色外溢修复本身写在 `SKILL.md#L149-L151` 指南中，未在 `asset_report.py` 内做半透明像素色差自动检测）。

### 3. Layer 3a · Godot 4.7.2 核心工程原语：运动学、动画状态机、物理/着色器/UI/音频与无头测试

1. **2D 角色运动学与 Godot 4.7 新特性**（`skills/godot/godot-2d-movement/SKILL.md#L22-L147`，`references/controller-recipes.md#L6-L70`，`assets/test_character_controller.gd#L24-L121`）：
   - 严格区分 `MOTION_MODE_GROUNDED`（平台跳跃，读 `get_gravity()` 与 `is_on_floor()`）与 `MOTION_MODE_FLOATING`（俯视角 8 向，`Input.get_vector()` 自动应用径向死区并归一化防斜向超速）；`move_and_slide()` **无参数**且自带 `delta` 乘法，外部仅给 `velocity` 赋值；手工反弹/扫掠才调 `move_and_collide(velocity * delta)`。
   - 强调 Godot `4.7` 新增的 `CollisionShape2D/CollisionPolygon2D.one_way_collision_direction`（默认 `Vector2(0, 1)`，允许单向墙而不必旋转节点），以及用 `set_collision_mask_value(layer, false)` 短暂取消地面层掩码来实现安全下落穿台（避免关掉平台自身 shape 影响他人）；移动平台使用 `AnimatableBody2D` + `sync_to_physics`。
   - 附带独立可执行的 `SceneTree` 无头控制器验收脚本 `test_character_controller.gd`：自动构造 `WorldBoundaryShape2D` 地板与缺省 `InputMap`（并打印 `note:` 警示），在 `120` 物理帧内验证落地、起跳、左右移动与 `1 s` 内停稳，失败返回退出码 `1`。
2. **动画分层所有权、`AnimationTree` 与 Godot 4.7 Tween**（`skills/godot/godot-animation/SKILL.md#L17-L141`，`references/animation-tree-and-tween.md#L8-L104`，`assets/test_animation_states.gd#L18-L56`）：
   - 明确**单属性单一所有权铁律**：`AnimationPlayer` 存关键帧剪辑（用 **Call Method 轨道** 在精确攻击帧开启碰撞盒，注意编辑器预览出于安全不执行 Call Method 必须实机测），一旦 `AnimationTree` 激活则全面接管轨道，代码只调用 `playback.travel(&"state")`（通过 `parameters/playback`）或 `AnimationNodeOneShot`（`ONE_SHOT_REQUEST_FIRE`）做受击叠加。
   - **Godot 4.7 新坑点与 API**：UI `Container` 内子节点无法直接 tween `position/scale/rotation`，4.7 起须开启 `offset_transform_enabled = true` 并 tween 纯视觉属性 `offset_transform_scale/_rotation/_position`（`SKILL.md#L113-L115`）；新增 `Tween.tween_await(signal).set_timeout(5.0)`（`animation-tree-and-tween.md#L84,L102-L104`）；无头验证脚本 `test_animation_states.gd` 通过切到 `ANIMATION_CALLBACK_MODE_PROCESS_MANUAL` 手动 `tree.advance(0.05)` 验证所有状态可达性。
3. **物理层掩码、着色器无头预编译、Control 布局与音频总线检查**（`skills/godot/godot-physics/SKILL.md#L29-L174`，`godot-shaders/SKILL.md#L52-L173`，`godot-ui-control/SKILL.md#L28-L169`，`godot-audio/SKILL.md#L18-L148`，`godot-nodes-scenes/scripts/check_godot_project.py#L364-L1183`）：
   - **物理与 Jolt 4.7 坑**：区分 `collision_layer`（我是谁）与 `collision_mask`（我扫描谁），`Area2D` 信号回调内禁用直接修改 `monitoring`（必须 `set_deferred("monitoring", false)`）；3D 默认 Jolt 引擎下 `face_index` 默认恒为 `-1`（需手动开 `enable_ray_cast_face_index` 约增 25% 内存），且 **Godot 4.7 反转了 Jolt `WorldBoundaryShape3D` 的 `plane.d` 符号**（`godot-physics/SKILL.md#L149-L173`）。
   - **着色器与 UI**：`.gdshader` 仅 `load()` 不会编译，必须调用 `shader.get_shader_uniform_list()` 才触发 Dummy 驱动无头编译器输出 `SHADER ERROR`（`godot-shaders/SKILL.md#L131-L132`）；UI 推荐 `canvas_items` + `expand` 与 `set_anchors_and_offsets_preset()`（单改 `anchors_preset` 不重置像素 offset），并提供跨分辨率（`1152x648`、`1536x648`、`1152x864`）无头 `SubViewport` 越界与手柄焦点检查（`godot-ui-control/SKILL.md#L114-L143`）。
   - **音频 4.7 默认值陷阱**：`AudioStreamPlayer2D/3D.area_mask` 在 4.7 起默认改为 `0`（不勾选区域层则混响区完全不生效）；音量为 0 时不能传 `linear_to_db(0.0)`（得 `-inf`），须显式 `set_bus_mute(idx, true)`；Web 端默认 `Sample` 播放会跳过总线特效与 `AudioStreamGenerator`。附 `check_audio_buses.gd` 静态核对所有 `.tscn/.tres/.gd` 的总线名是否存在。
   - **纯 Python 项目完整性体检（`check_godot_project.py`）**：1,273 行零依赖解析 `project.godot`、`.tscn/.tres` 文本资源与非压缩二进制 `RSRC` UID（识别 `RSCC` 压缩头防误报），拦截大小写拼写不一致（macOS 正常但导出 `.pck` 必崩）、重复 UID、未声明/后声明 `SubResource`、错位 `parent=` 与断链信号。
4. **无头测试核心铁律**（`skills/godot/godot-gdscript-headless-testing/SKILL.md#L16-L154`）：
   - **核心规律：Godot 在出现 `SCRIPT ERROR`、`push_error()` 甚至 `assert()` 失败后退出码仍为 `0`**，唯有 `SceneTree` 脚本显式调用 `quit(1 if failed > 0 else 0)` 才能门禁 CI；禁止使用裸 `assert()`（Debug 下会直接中止 `_initialize()` 导致进程挂死永不退出），测试函数末尾必须 `return true` 以便 `if call(t) != true` 捕获中途运行时报错；新鲜检出必先跑 `godot --headless --path <project> --import` 生成 `.godot/` 类缓存；任何 `Timer` 测试前必须先 `await process_frame` 让 `root` 入树。

### 4. Layer 3b · 跨引擎动作战斗核心配方：打击感、镜头、输入缓冲、触屏/UI、固定步长与 Hybrid AI

1. **打击感数学与分级模型**（`skills/disciplines/game-feel/SKILL.md#L48-L162`，`references/feedback-recipes.md#L12-L104`）：
   - **三档事件配方表**（`SKILL.md#L50-L54`）：
     | 档位 | Trauma | Hit-stop | 粒子数 | 额外反馈 |
     |---|---|---|---|---|
     | `small` | `0.10–0.20` | 无 | `0–4` | 轻触发音效 |
     | `medium` | `0.30–0.50` | `0.04–0.06 s` | `6–12` | 受击闪烁 |
     | `large` | `0.70–1.00` | `0.10–0.15 s` | `20–40` | 闪烁 + 镜头推拉 + 跳字 |
   - **Trauma 震动模型**：`trauma` 线性叠加并钳位 `[0, 1]`，按真实时间衰减（`real_dt = dt / maxf(Engine.time_scale, 0.0001)`，防止冻帧期间震动停在歪斜偏移），最终振幅取 `trauma^2 * strength`（`max_offset = (8..16, 6..10) px`，`max_roll = 0.05..0.12 rad`，`decay = 1.0..1.5 / s`），采样无公比多正弦和（如 `0.6*sin(11t) + 0.4*sin(23t)`）而非逐帧随机噪声。
   - **可重入 Hit-stop 计数锁**：递增 `_hit_stop_id`，用 `create_timer(duration, true, false, true)`（第 4 参 `ignore_time_scale = true`）在真实时间等待，仅当 `my_id == _hit_stop_id` 时恢复 `Engine.time_scale = 1.0`，避免连续双刀命中时第一刀提前解冻第二刀；另提醒 Godot/Unity 的时间缩放**不放慢音频**，且大面积闪烁必须遵循 WCAG 2.3.1（`<= 3 次/秒`）并内置降低震动/关闭闪烁无障碍开关。
   - **挤压拉伸与超调复位**：瞬态设为 `Vector2(1.3, 0.7)` 后以 `Tween.TRANS_BACK` + `EASE_OUT`（约 `0.18 s`，或 Unity `EaseOutBack` `c1 = 1.70158`）弹回 `Vector2.ONE`，每次重触发必须先 `kill()` 旧 Tween。
2. **帧率无关镜头、死区前瞻与双目标取景**（`skills/disciplines/camera-systems/SKILL.md#L50-L152`，`references/follow-and-framing.md#L14-L106`）：
   - 禁用每帧固定 `lerp(a, b, 0.1)`，统一采用指数衰减 `t = 1 - exp(-rate * dt)`（`rate = 5..12`，2D 手工测试验证 `30 FPS` 与 `144 FPS` 下拖尾距离一致约为 `33 px` vs `37 px`）或阻尼弹簧 `SmoothDamp`。
   - **2D 管线执行序**：先算超出死区盒（`32–64 px`）的溢出量 → 叠加平滑后的速度前瞻（`40–120 px`，经 `0.2–0.4 s` 过渡防折返甩头）→ 指数平滑 → 按可视矩形半宽 `[min + half_view, max - half_view]` 钳位边界 → **最后再叠加 `shake_offset`**；对于双人/多目标战斗取包围盒中心并按盒宽+边距反算 `zoom`（夹在最小/最大缩放间）。
3. **输入缓冲、物理摇杆死区与按键审计**（`skills/disciplines/input-systems/SKILL.md#L50-L238`，`references/buffering-and-accessibility.md#L6-L70`）：
   - **动作缓冲器（`ActionBuffer`）**：以**游戏仿真时间（`_physics_process` 累计，冻帧/暂停时冻结）**记录按键时间戳，消费窗口 **`100–200 ms`（默认 `0.15 s`）**，单次消费即 `erase` 并对同时合法的多动作按固定优先级仲裁；必须使用径向死区 `(mag - dead) / (1 - dead)`（默认 `dead = 0.2`）加指数响应曲线，防止方形轴向死区吸附；PC 键盘绑定存 `physical_keycode` 兼容 AZERTY/DVORAK，手柄绑定 `device = -1` 避免锁死 1 号口，附无头冲突审计脚本 `tools/audit_bindings.gd`。
4. **平台跳跃手感数学与校验器**（`skills/genres/platformer/SKILL.md#L52-L152`，`references/feel-tuning.md#L18-L251`，`scripts/jump_tuner.py#L29-L266`）：
   - 由设计师指定「跳跃高度 $h$（格）」与「到顶时间 $t$（秒）」，反推 $g = 2h/t^2$、$v_0 = -2h/t$，下落重力倍率 `1.5–2.0×`（起始 `1.8×`），并暴露标准欧拉积分 `-v0 * dt / 2`（~5% 矮跳误差）与半步积分对比。
   - **全整帧 Tick 戳记（防浮点计时器在 50/60 Hz 掉帧）**：土狼时间 `0.06–0.15 s`（默认 `0.1 s`，`6 ticks @ 60 Hz`）、跳跃缓冲 `0.1–0.15 s`（默认 `0.12 s`）、Apex Hang（`|vy| < threshold` 且长按时重力减半 `0.5×`）、松手断跳乘 `0.4–0.6`（或 Celeste `0.2 s` 恒速托举）、上升撞顶 `1–4 px` 边缘绕过修正（Corner Correction）、墙体土狼时间 `0.08–0.12 s` 与 `0.10–0.15 s` 蹬墙锁转向。附 `jump_tuner.py` CLI 校验导出实跑 `t,y` CSV 轨迹（误差 `> 5%` 退出 1）。
5. **移动端 UI 安全区、事件驱动 HUD 与 3 级分层**（`skills/disciplines/game-ui-ux/SKILL.md#L33-L155`，`references/layout-and-flow.md#L14-L150`）：
   - 屏幕安全区规范化公式 `anchorMin = (safe.x/W, safe.y/H)`、`anchorMax = ((safe.x+safe.w)/W, (safe.y+safe.h)/H)`（Godot 读 `DisplayServer.get_display_safe_area()` 乘伸缩比并在 `size_changed` 重算，只缩进生命/计时等关键 HUD，允许背景出血）；触屏命中目标 `>= ~9 mm`，对比度正文 `>= 4.5:1` / 大字关键元素 `>= 3:1`；用屏幕栈 + Godot 4.5+ `focus_behavior_recursive` / `mouse_behavior_recursive` 实现模态焦点陷阱，且全量 HUD 由信号事件驱动并在连接时立即推入初值。
6. **固定时间步、CCD 实测陷阱与 Hybrid BT + Utility AI**（`skills/disciplines/physics-tuning/SKILL.md#L48-L209`，`references/timestep-and-ccd.md#L14-L126`；`skills/disciplines/ai-behavior-trees-utility-ai/SKILL.md#L28-L162`，`references/{behavior-tree-core,utility-ai-system,best-practices-and-pitfalls,practical-examples}.md`）：
   - **物理隧道与 Godot 4.7.2 实测踩坑**：速度上限约束 `speed / tick_rate < thinnest_wall`；实测 **Godot 4.7.2 GodotPhysics2D 下 `CCD_MODE_CAST_SHAPE` 无法拦截 `600–6000 px/s` 高速细圆穿透 `4 px` 墙，唯有 `CCD_MODE_CAST_RAY` 成功阻断**（`physics-tuning/SKILL.md#L184-L186`）；并给出 `tunnel_test.gd` 与 `rate_probe.gd`（对比 `--fixed-fps 30` 与 `144`）。
   - **AI 分层决策（BT 外包 + Utility 内选）**：顶层用 `ReactiveSelector` / `ReactiveSequence` 保证条件丢失立即触发 `Reset()` 抢占（仅清执行期状态，**刻意保留 `Cooldown._readyAt`** 防止闪切绕过冷却），决策频率降至 `5–15 Hz` 并按桶轮询时间分片（`best-practices-and-pitfalls.md#L26-L37`）。内部招式/目标选择使用 Dave Mark **补偿系数乘法模型**：
     $$\text{Score} = W \cdot \text{Clamp}_{[0,1]}\!\left(p + (1 - p)\left(1 - \frac{1}{n}\right)p\right),\quad p = \prod_{i=1}^n c_i$$
     保留 `0` 值一票否决权同时消除多条件连乘坍缩；配合 `inertiaBonus = 0.05` 滞后奖励（仅对 `s > 0` 生效）或减 `maxScore` 防溢出的 Softmax（`T = 0.2`）防止 AI 帧间摇摆。
   - **其他动作/战斗相关类型补充**：`rpg` 给出源码级源 ID 属性修改栈与防免疫减伤比公式 $\text{dmg} \cdot K / (K + \text{def})$（默认 $K = 100$、`±10%` 浮动、最终一次性取整，`rpg/SKILL.md#L49-L86`）；`roguelike` 给出 Blake2b 隔离分流随机种子与 Albert Ford 对称阴影投射（`run-seeds-fov.md#L35-L85`）；`fps-shooter` 给出钟表步进射速（防低帧率吞弹）与 2~3 点射线检测顺序（`fps-shooter/SKILL.md#L73-L87`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **受预算约束的路由工程化**：将「`<= 1024` 字符精简 `description` + 必写 `Not for` 邻接排他句 + `marketplace.json` 按引擎分包 + 366 题双模型盲测」做成闭环 CI，直接解决大型 Skill 仓在 Claude Code / Cursor 中既超限截断又频繁误触发的顽疾。
  - **「文档即测试」的真实工具链验证**：不是停留在口头建议，而是自带 `asset_report.py`、`jump_tuner.py`、`check_godot_project.py`、`check_audio_buses.gd`、`test_character_controller.gd`、`test_animation_states.gd`、`tunnel_test.gd` 与 `rate_probe.gd`，且明确提示 Godot `--headless` 报错仍返回 `0` 的工程陷阱。
  - **可迁移的高信噪比数值表**：`game-feel`、`camera-systems`、`platformer`、`rpg`、`audio-design` 均以可调区间 + 反模式对比写死边界条件，能直接作为代码生成约束。
- **局限、隐含假设与潜在坑点（Layer 4 诚实工程边界）**：
  1. **纯 Markdown 规范 + Python 校验脚本，零运行时框架代码**：全仓不提供任何开箱即用的 C++ GDExtension 或 GDScript Addon，亦未封装社区成熟的动作/镜头/AI 运行时轮子（仅在版本注记中提及可接入 `PhantomCamera v0.11.0.4`、`LimboAI 1.8.1`、`Beehave 2.9.3`，完全未覆盖连招/帧数据插件如 `Fray`）。
  2. **缺乏专门的格斗/冷兵器近战动作游戏（Action/Fighting）与多敌战斗令牌轮子**：`skills/genres/` 的 9 个类型中没有 `action`/`fighting`/`beat-em-up`；受击硬直（hitstun）、格挡硬直（blockstun）、起手/判定/收招（startup/active/recovery）帧表、取消窗口（cancel window）以及群战场景下限制同时攻击敌人数量的 **Attack Token / Slot 调度器** 均未系统编写。
  3. **缺少重度移动端动作 / MOBA 触屏技能轮盘原语**：`input-systems` 与 `godot-ui-control` 仅覆盖基础虚拟摇杆（Godot 4.7 `VirtualJoystick`）、径向死区与基础按钮（`references/buffering-and-accessibility.md#L42-L50`，`layout-and-theming.md#L108-L113`），完全没有类似《王者荣耀》的 **5 环绕技能轮盘 + 拖拽施法地面指示器（扇形/圆形/直线）+ 滑入取消区（Cancel Zone）+ 轻点自动锁敌与长按拖瞄判别** 实现。
  4. **全局 `Engine.time_scale` 顿帧与 `GPUParticles2D` 建议在嵌入式宿主项目中的架构冲突**：`game-feel/SKILL.md#L101-L109` 与 `feedback-recipes.md#L97-L98` 默认通过修改全局 `Engine.time_scale` 做 Hit-stop 并默认推荐 `GPUParticles2D`。在双人对战、联机或如 `guozhao-ios`（`SwiftGodotKit` + `rendering_method="mobile"`）的嵌入式 iOS 架构中，全局 `Engine.time_scale` 会污染公共时钟与跨语言桥接节拍（必须改为角色局部 `local_time_scale` 顿帧），且 `GPUParticles2D` 在特定移动兼容路径下不如 `CPUParticles2D` + `MultiMeshInstance2D` 对象池可控。
  5. **缺少 iOS 宿主级帧率治理、热降频与双渲染后端深水区细节**：`godot-export/references/presets-and-cli.md#L92` 对 iOS 仅一句话带过（`exports an Xcode project; build/sign/submit through Xcode`）；`godot-3d-essentials/SKILL.md#L20-L23` 仅浅层提示 `mobile` 与 `gl_compatibility` 缺少部分 3D 后效，完全未涉及 **iOS ProMotion 动态刷新率治理（大厅 `CADisplayLink` 降频保热 vs 战斗 `80–120 Hz`）**、**`SwiftGodotKit` / `LibGodot` 异步消息桥接**，以及**真机 Metal `mobile` 与 iOS 模拟器 `gl_compatibility`（GLES3）双后端的 2D 着色器精度/纹理管线差异**。

## 可复用的模块或设计模式

- **如何迁移到未来项目（重点面向 `guozhao-ios` 与自研 Skill 库建设）**：
  1. **直接可复用到 `guozhao-ios`（Godot 4.7 + SwiftUI + `SwiftGodotKit`）的数值配方与质检工具**：
     - **战斗反馈与镜头（需按红线适配）**：直接移植 `game-feel` 的 `trauma^2` + 多正弦镜头震动（衰减与时间增量改接实时时钟）、`0.04–0.06 s`（轻招）/`0.10–0.15 s`（重击破防）Hit-stop 档位（**切记在 `guozhao-ios` 中仅作用到受击/攻击者 `local_time_scale`，严禁改全局 `Engine.time_scale`**）、受击 `Vector2(1.3, 0.7)` 挤压弹回与 `camera-systems` 的双武者包围盒取景 + `1 - exp(-rate * dt)` 阻尼前瞻；粒子遵循 `guozhao-ios` 的 `CPUParticles2D` + `MultiMeshInstance2D` 对象池红线。
     - **四门派连招输入缓冲与 Boss AI**：用 `input-systems` 的游戏时钟 `ActionBuffer`（`0.10–0.15 s` 连招预约窗口 + 固定优先级消费）对接 `CombatArena` 触控指令桥接；为 `BossAIController` 引入 `ai-behavior-trees-utility-ai` 的「外层 `ReactiveSelector` + 内层补偿型 `UtilitySelectorNode`（`inertiaBonus = 0.05` 防 AI 招式抽搐）」与 `5–15 Hz` 决策降频。
     - **零成本引入两类离线门禁**：（a）直接拷贝 `skills/disciplines/create-game-assets/scripts/{asset_report,build_preview_sheet}.py` 校验 24 骨纸片人武者各部位 PNG 的真实透明通道与像素尺寸，生成棋盘格接触表目视排查黑/白边光晕；（b）在 CI 中接入 `godot-nodes-scenes/scripts/check_godot_project.py` 与 `godot-gdscript-headless-testing` 的 `SceneTree` 退出码包装器（配合 `--import` 与 `quit(1 if failed > 0 else 0)`）回归 `godot/` 场景断链与招式状态机。
  2. **可复用到自身 `agent-knowledge-base` / `.agents/skills` 生态的基础设施**：
     - 直接借鉴 `scripts/validate-skills.py`（前 500 行限制、`Not for` 邻接排他、>100 行参考文件首 30 行目录强制、`.claude-plugin/marketplace.json` 同步验证）与 `scripts/run-trigger-evals.py`（3 `should` + 1 `near-miss` + `combo` + `none` 四象限盲测框架），预防跨项目多技能仓库的触发漂移与上下文预算溢出。
- **关联 Pattern**：[游戏打击感动力学、移动动作五包围操控与跨引擎 Agent 技能路由模式](../patterns/game-feel-kinematics-and-mobile-combat-hud.md)
