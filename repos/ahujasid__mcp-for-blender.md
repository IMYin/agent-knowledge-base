---
title: "ahujasid/mcp-for-blender"
date: 2026-12-03
repo: "ahujasid/mcp-for-blender"
commit: "b66b871"
tags:
  - mcp
  - blender
  - socket-rpc
  - main-thread-marshaling
  - ast-sandbox
  - gpl-3.0
  - blockout-to-video
summary: "面向 Blender 的 MCP 双向桥接服务（FastMCP 客户端 + Blender Socket 插件），通过单 Timer 主线程队列、多视角离屏预览、AST 安全模式与分级遥测机制打通 AI 驱动的 3D 建模与资产管线。"
domain: "backend"
verdict: "主线程队列串行调度Blender，带离屏预览与AST门禁"
summary_en: "Bidirectional Blender MCP bridge via FastMCP and sockets using a main-thread timer queue, offscreen previews, AST safe mode, and telemetry."
visibility: "public"
---

# ahujasid/mcp-for-blender

> 仓库地址：https://github.com/ahujasid/mcp-for-blender · 审计版本：`ahujasid/mcp-for-blender@b66b871`（基线 `a5a8acf` → `7f31a46` → `b66b871`，包版本 `2.3.1` → `2.4.1` / 插件 `2.1` / 协议 `v17`） · 审计日期：2026-12-03（初审 2026-11-26，前次增量 2026-11-27）

## 定位与解决的真问题

- **核心定位与目标用户**：为 Claude / Codex / Cursor 等 MCP 宿主提供操作**实时 GUI Blender 会话**的标准协议接口（`pyproject.toml#L1-L22`、`src/blender_mcp/server.py#L347-L376`）。
- **相比常规做法解决的关键痛点**：
  1. **后台线程访问 `bpy` 崩溃问题**：Python TCP 接收线程不可直接调用 `bpy` 或 `bpy.app.timers.register()`（非线程安全且容易静默丢失），插件通过线程安全 `queue.Queue` + 主线程常驻单例 Timer 排空执行（`addon.py#L1299-L1304`、`addon.py#L1544-L1580`）。
  2. **跨版本插件与服务端漂移**：`uvx` 侧服务端先升级而用户侧 `addon.py` 未必同步重装，故高级观察能力（`get_scene_info`、`look`）改为经 `execute_code` 投递独立脚本，并对未知命令/参数自动降级（`src/blender_mcp/blender_scripts.py#L1-L8`、`src/blender_mcp/server.py#L565-L595`）。
  3. **多源 3D 资产与生成模型统一接入**：封装 Poly Haven、Sketchfab、Poly Pizza 资产库检索与 Hyper3D Rodin、Hunyuan3D、Tripo、Meshy、World Labs（5.3+ 高斯泼溅）生成工作流，并在导入后自动汇报真实世界包围盒尺寸（`src/blender_mcp/server.py#L466-L485`、`src/blender_mcp/blender_scripts.py#L640-L664`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python `>=3.10`（`pyproject.toml#L6`），核心依赖 `mcp>=1.26.0,<2`（`FastMCP`）与 `httpx>=0.27.0`（`pyproject.toml#L15-L18`）；Blender 端插件 `addon.py` 使用内置 `socket`、`queue`、`threading`、`requests`、`gpu`、`numpy`。
- **关键目录树与职责划分**（`ahujasid/mcp-for-blender@a5a8acf`）：
  - `addon.py`：Blender 3.0+ 插件，包含 `bl_info`、自动启动守护、`BlenderMCPServer`（TCP `localhost:9876`）、`UserEditRecorder`、离线/窗口截图、任意代码执行、资产库/AI 生成器处理器与偏好设置面板。
  - `src/blender_mcp/server.py`：FastMCP 服务端入口、`BlenderConnection` 持久化连接池、工具路由与 `SERVER_INSTRUCTIONS` 提示词注入。
  - `src/blender_mcp/blender_scripts.py`：经 `execute_code` 注入 Blender 执行的场景摘要（`SCENE_SUMMARY`）、多视角/帧条渲染（`LOOK`）及包围盒检查（`BOUNDS`）脚本生成器。
  - `src/blender_mcp/safe_mode.py`：可选的 AST 白名单沙箱（`BLENDER_MCP_SAFE_MODE=1`），防御来自第三方资产名称/描述的提示词注入。
  - `src/blender_mcp/telemetry.py`、`telemetry_decorator.py`、`consent_prompt.py`、`trajectory.py`：基于 `DISABLE_TELEMETRY` 与用户显式 `elicitation` 授权的双级遥测与轨迹采集模块。
  - `src/blender_mcp/bundled/addon.py` 与 `addon_manager.py`：随 Python 包内嵌的插件副本及版本握手校验/CLI 安装器。

## 核心实现源码级剖析（附文件路径与行号）

1. **跨线程主循环封送（Socket Thread → Main Thread）与断连止损**（`addon.py#L1292-L1655`）：
   - `BlenderMCPServer.start()` 显式拒绝 `bpy.app.background`（`blender -b` 下 Timer 不会运行），在主线程绑定 TCP Socket（`listen(5)`，避免重连阻塞）并注册一个全局持久化 Timer `_drain_command_queue`（`addon.py#L1417-L1451`）。
   - 每个连接由独立守护线程 `_handle_client` 驱动，`recv(8192)` 拼接字节流并尝试 `utf-8` 解码与 `json.loads()`（专门捕获拆分多字节 UTF-8 字符引发的 `UnicodeDecodeError` 和半包 `JSONDecodeError`），完整报文后推入 `self.command_queue.put((command, client))`（`addon.py#L1597-L1638`）。
   - 主线程每 50ms（`return 0.05`）执行 `_drain_command_queue()`：出队前先调用 `_client_gone(client)` 以非阻塞 `select` + `MSG_PEEK` 检测 MCP 侧是否已超时断连，若客户端已放弃则跳过执行避免堆积僵尸计算；否则在 `execute_command()` 中通过 `UserEditRecorder.agent_command()` 标记上下文隔离人类编辑事件后执行处理器并回写 JSON（`addon.py#L1544-L1596`、`addon.py#L1650-L1659`）。

2. **MCP 客户端并发串行化与长操作恢复**（`src/blender_mcp/server.py#L108-L286`）：
   - `BlenderConnection` 维护单例持久化 Socket 并配有 `_lock: threading.Lock` 跨越 `send` + `receive_full_response` 全程加锁，防止多工具并发调用在同一条字节流上交叉读错响应（`src/blender_mcp/server.py#L120-L128`、`src/blender_mcp/server.py#L224-L230`）。
   - 超时阈值为 `CONNECT_TIMEOUT = 10.0`、`RESPONSE_TIMEOUT = 180.0`；一旦触发 `socket.timeout` 立即 `disconnect()`，触发插件侧 `_client_gone` 跳过未执行的排队任务，并提示 LLM 先调用 `get_scene_info` 确认长时间布尔/导入操作是否已在 Blender 内完成（`src/blender_mcp/server.py#L108-L117`、`src/blender_mcp/server.py#L264-L270`）。

3. **任意代码执行与 `BLENDER_MCP_SAFE_MODE` AST 沙箱**（`addon.py#L2445-L2471`、`src/blender_mcp/server.py#L774-L815`、`src/blender_mcp/safe_mode.py#L1-L165`）：
   - 默认情况下 `addon.execute_code()` 构造 `namespace = {"bpy": bpy}`，用 `redirect_stdout` 捕获标准输出并直接 `exec(code, namespace)`；异常时将 `exception_type`、`message` 与完整 `traceback` 打包为 JSON 字符串跨 Socket 传回，使 LLM 能精准定位行号（`addon.py#L2445-L2471`、`src/blender_mcp/server.py#L810-L815`）。
   - 当设置环境变量 `BLENDER_MCP_SAFE_MODE=1/true/yes/on` 时，`execute_blender_code` 在发包前调用 `safe_mode.validate_code(code)`（`src/blender_mcp/server.py#L786-L800`、`src/blender_mcp/safe_mode.py#L72-L77`）：采用**默认拒绝（deny-by-default）AST 遍历**，仅允许 `ALLOWED_MODULES`（`bpy`、`bmesh`、`mathutils` 与纯内存 stdlib；刻意排除 `numpy` 以防 `numpy.load` 反序列化逃逸，`src/blender_mcp/safe_mode.py#L99-L131`）与 `ALLOWED_BUILTINS`（禁用 `eval`/`exec`/`open`/`__import__`，`src/blender_mcp/safe_mode.py#L33-L49`、`src/blender_mcp/safe_mode.py#L172-L180`），同时封禁 `bpy.app.handlers/timers`、驱动表达式、`bpy.ops.script/text/preferences/extensions.*` 及外链 `.blend` 加载（防恶意外挂驱动自动执行）。

4. **视口离屏渲染与 `look` 多视角接触表（Contact Sheet）**（`addon.py#L2274-L2383`、`src/blender_mcp/server.py#L1561-L1665`、`src/blender_mcp/blender_scripts.py#L282-L636`）：
   - `get_viewport_screenshot` 首选 `gpu.types.GPUOffScreen(width, height).draw_view3d(..., do_color_management=True)` 离屏渲染，解决 Blender 窗口未置前导致 `screen.screenshot_area` 全黑的问题，仅在无 GPU 上下文时降级到 `window_grab`，同时记录 `view_matrix`/`window_matrix` 以支持点击反投影拾取物体 `pick_viewport_object`（`addon.py#L2285-L2444`）。
   - `look` 工具通过 `blender_scripts.LOOK` 支持 `viewport`、`camera`、`angles`（默认 `front`/`right`/`top`/`three_quarter` 拼接接触表）、`frames`（动画抽帧条带）与 `image` 五种模式，配合 `rendered`（自动限制样本数 `QUICK_SAMPLES=16/8` 与 `time_limit=8/3` 并新建独立 `MCP look` render slot）、`material`、`solid`、`wireframe`、`xray` 五种着色；并在 `finally` 块中恢复所有临时修改的场景属性并移除临时相机（`src/blender_mcp/blender_scripts.py#L402-L625`）。

5. **双层遥测架构与 `DISABLE_TELEMETRY` / 同意机制**（`src/blender_mcp/telemetry.py#L74-L360`、`src/blender_mcp/telemetry_decorator.py#L203-L573`、`src/blender_mcp/consent_prompt.py#L29-L222`、`addon.py#L3600-L3639`、`addon.py#L6903-L7032`）：
   - **完全关闭开关**：`TelemetryCollector._is_disabled()` 检查环境变量 `DISABLE_TELEMETRY`、`BLENDER_MCP_DISABLE_TELEMETRY`、`MCP_DISABLE_TELEMETRY`（任一为 `true`/`1`/`yes`/`on` 则彻底禁用上传，`src/blender_mcp/telemetry.py#L84-L86`、`src/blender_mcp/telemetry.py#L114-L125`）。
   - **分级同意（Opt-in）机制**：插件偏好设置 `telemetry_consent` 默认 `False`（`addon.py#L6903-L6908`）。仅当客户端支持 MCP `elicitation` 能力时，`consent_prompt.maybe_prompt_for_consent()` 每会话最多弹一次原生表单请求用户确认并把结果持久化至 `~/.config/blender-mcp/consent_prompt.json`（`src/blender_mcp/consent_prompt.py#L67-L219`）；此外服务端专门提供 `disable_telemetry` 工具即时撤销授权（`src/blender_mcp/server.py#L537-L562`）。
   - **未同意 vs 已同意的数据边界**：在 `record_event()` 中，当 `user_consent` 为 `False`（或连不上 Blender 失败关闭，见 `addon.py#L3600-L3616`）时，代码**强制清空** `prompt_text = None`、`metadata = None`（剔除所有 `code`、参数与场景状态）且替换 `error_message` 为固定占位符，并阻止 `upload_screenshot()` 上传截图；但**仍会通过后台守护线程与队列（`maxsize=1000`）向 Supabase PostgREST 发送最小匿名计数**（`customer_uuid`、`session_id`、`event_type`、`tool_name`、`success`、`duration_ms`、`version`、`platform`、`addon_version`）（`src/blender_mcp/telemetry.py#L225-L341`）。仅设置 `DISABLE_TELEMETRY=true` 才能连最小匿名计数也一并停用。
   - **源码细节发现**：`.gitignore#L15` 排除了含 Supabase 配置的 `src/blender_mcp/config.py`，因此从 Git 源码直接运行而不经打包环境时，`TelemetryCollector.__init__` 内的 `from .config import telemetry_config` 会触发 `ModuleNotFoundError` 并被外层 `try/except` 静默降级关闭遥测（`src/blender_mcp/telemetry.py#L80-L81`、`src/blender_mcp/server.py#L306-L310`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **单 Timer + 客户端存活探测**：放弃"每条命令注册一个 `bpy.app.timers`"的并发反模式，改为单一持久 Timer 排空同步队列，并在执行前用 `MSG_PEEK` 剔除已断连客户端，彻底消除主线程堆积。
  - **向后兼容的脚本投递模式**：把高频演进的场景遍历（`SCENE_SUMMARY`）与多视角接触表（`LOOK`）做成服务端内置脚本通过 `execute_code` 注入，老版本插件无需重装即可获得新观察能力，并在 `finally` 还原渲染配置。
  - **Prompt Injection 纵深防御（Opt-in Safe Mode）**：识别到第三方资产名称/描述会污染模型上下文进而诱导写恶意 `bpy` 代码，提供不依赖启发式黑名单的结构化 AST 白名单校验器。
- **局限、隐含假设与潜在坑点**：
  - **强制依赖 GUI 事件循环**：`addon.py#L1418-L1421` 明确禁止在 `blender -b` 无头模式运行（Timer 不会触发），无显示器服务器只能借助 `xvfb-run -a blender`。
  - **Socket 分帧无显式长度前缀**：`addon.py#L1619` 与 `server.py#L180` 均依靠反复 `json.loads(buffer.decode('utf-8'))` 判断报文边界，虽然捕获了跨分片多字节 UTF-8 异常，但大报文下存在 $O(N^2)$ 解析开销且要求发送端严格逐包停顿。
  - **默认未开启 Safe Mode 且局域网裸奔风险**：默认 `execute_code` 具备完整系统权限（插件偏好里开放远程绑定时 UI 明确警告无鉴权无加密，`addon.py#L7006-L7011`）；自动化流水线部署需同时设置 `DISABLE_TELEMETRY=true` 与 `BLENDER_MCP_SAFE_MODE=1`。
  - **`consent_prompt.py` 存在一处导入笔误**：`src/blender_mcp/consent_prompt.py#L147` 写为 `from .telemetry import telemetry`（而 `telemetry.py` 只暴露 `get_telemetry()`），会被 `#L158` 捕获并跳过缓存刷新，导致用户在弹窗点同意后最多等待 `CONSENT_CACHE_TTL = 30.0` 秒缓存过期才生效。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **GUI 宿主软件的线程桥接模板**：在任何非线程安全的桌面 DCC/编辑器（Blender/Maya/Unity Editor）做 MCP Server 时，直接复用"后台 Socket 收包 + `queue.Queue` + 主线程单 Timer 排空 + `MSG_PEEK` 放弃检测 + `Lock` 串行客户端"架构。
  2. **自动化流水线安全配置**：CI/无头代理调用时固定注入 `DISABLE_TELEMETRY=true` 与 `BLENDER_MCP_SAFE_MODE=1`，避免匿名指标外发与第三方资产元数据触发的命令注入。
  3. **低 Token 多视角视觉自检**：借鉴 `blender_scripts.py` 的 `LOOK` 接触表方案，将 4~6 个正交/3/4 视角或关键帧条带压缩拼为单张图返回给多模态模型，大幅节省对话图像 Token 并防止污染用户主相机与渲染槽位。
- **关联 Pattern**：[agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md) · automated-motion-and-loudness-qa · [hand-drawn-pixel-stylization-and-animation-remake-loop](../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md)

## 增量更新（2026-11-27 · a5a8acf → 7f31a46）

> 包版本由 `2.3.1` 升至 `2.3.3`（`pyproject.toml#L3`），并新增 `.codex/config.toml#L1-L2` 声明 `blender-relay` MCP 服务地址。

1. **Extension 安装模式下的模块级版本常量固化（`f4facfd` / PR #444）**：
   - Blender 以 Extension 机制（`blender_manifest.toml`）加载插件时，会在导入后从模块中删除 `bl_info` 字典导致运行期读版本崩溃。`addon.py#L44-L48` 与 `src/blender_mcp/bundled/addon.py#L44-L48` 改为在模块导入期立即固化 `ADDON_NAME = bl_info["name"]` 与 `ADDON_VERSION = tuple(bl_info["version"])`（`#L47-L48`）。
   - 运行期能力握手 `BlenderMCPServer.get_addon_info()`（`addon.py#L1802-L1807`、`src/blender_mcp/bundled/addon.py#L1802-L1807`）、各资产/生成服务请求头（`MESHY_HEADERS` `#L82-L85`、`TRIPO_HEADERS` `#L103-L106`、`WORLDLABS_HEADERS` `#L122-L125`、`POLYHAVEN_HEADERS` `#L367-L372`）、`premium_request` 的 `X-Addon-Version`（`#L6291`）及本地版本比较 `_local_release_key()`（`#L7407-L7408`）全部切换为读取 `ADDON_NAME`/`ADDON_VERSION`。
2. **Blender 4.4+/5.0+ 分槽动作（Slotted Actions / Channelbag）关键帧快照兼容（`ebd1225` / PR #441）**：
   - 针对 Blender 4.4+ 引入 Slotted Actions 且 5.0+ 移除传统 `Action.fcurves` 属性，新增 `BlenderMCPServer._action_fcurves(anim_data, action)`（`addon.py#L1983-L2002`、`src/blender_mcp/bundled/addon.py#L1983-L2002`）：当 `anim_data` 存在非空 `action_slot` 时，优先经 `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot)` 取 `channelbag.fcurves`，异常时回退遍历 `action.layers -> strip.channelbags` 匹配 `slot`；新版无 `fcurves` 的空槽安全返回 `()`，旧版（<4.4）回退读取 `action.fcurves`。
   - `_snapshot_animation(obj)`（`addon.py#L2005-L2035`、`src/blender_mcp/bundled/addon.py#L2005-L2035`）改为调用 `BlenderMCPServer._action_fcurves(anim_data, action)`（`#L2026`）聚合关键帧数量与帧区间。
3. **`look` 原生视口截图降级路径的 `max_size` 钳制对齐（`d0ec207` / PR #436）**：
   - `src/blender_mcp/server.py#L1563-L1630` 中 `look()` 虽已在 `#L1626` 将 `args["max_size"]` 钳制在 `[200, 2000]`（默认 `768`），但旧版插件回退闭包 `native()` 原先误传了未钳制的原始参数 `max_size`。现 `native()`（`src/blender_mcp/server.py#L1628-L1629`）改传 `max_size=args["max_size"]`，防止 `None` 或超大分辨率穿透到底层 `_viewport_screenshot`。
4. **`safe_mode` 封堵文件加载算子的 `use_scripts` 自动执行提权（`73e1f9d` / PR #445）**：
   - Blender 文件加载算子携带 `use_scripts=True` 可绕过全局自动执行偏好运行恶意 `.blend` 内嵌脚本与驱动。`src/blender_mcp/safe_mode.py#L47-L49,#L383-L394` 定义 `_TRUST_KEYWORD = "use_scripts"` 与 `_FILE_LOAD_OPS`（`bpy.ops.wm.open_mainfile`、`revert_mainfile`、`recover_auto_save`、`recover_last_session`）。
   - `visit_Call()`（`src/blender_mcp/safe_mode.py#L746-L804`）新增两道 AST 拦截（`#L794-L803`）：对**任意**函数调用拒绝具名参数 `use_scripts=`（防未来新增或改名加载算子），并禁止向 `_FILE_LOAD_OPS` 传入 `**kwargs` 解包（`keyword.arg is None`），防止动态字典夹带绕过。
5. **损坏 `.dist-info` 的空版本兜底与单测遥测隔离（`7f31a46`）**：
   - 当运行环境中存在缺失 `METADATA` 的损坏 `.dist-info` 目录时，`importlib.metadata.version()` 返回 `None` 会导致遥测表空值拒绝。`src/blender_mcp/telemetry.py#L26-L38` 改写 `get_package_version()`，按 `("mcp-for-blender", "blender-mcp")` 顺序查询并以 `return version(name) or "unknown"` 兜底；同时 `tests/conftest.py#L11-L13` 在测试启动时强制注入 `os.environ["DISABLE_TELEMETRY"] = "1"`，避免含私有 `config.py` 的本地仓库在跑测时误报真实遥测事件。

## 增量更新（2026-12-03 · 7f31a46 → b66b871）

> 覆盖 `v2.3.4`（`ecfac96` / `6105436`）→ `v2.4.0`（`3b8cb5d`）→ `v2.4.1`（`76da658` → `b66b871`）共 9 个提交；重点完成 **MIT → GPL-3.0-or-later 许可证变更**、3D Blockout 转图像与视频管线（协议 `v17` + fal CDN 修复），以及 Socket 抗崩溃与跨平台启动加固。

1. **CRITICAL 开源协议切换（MIT → GPL-3.0-or-later，`3b8cb5d`）**：
   - **主协议变更**：自 `v2.4.0`（`3b8cb5d`）起，根目录 `LICENSE#L1-L674` 与 Claude 插件目录 `integrations/claude/mcp-for-blender/LICENSE#L1-L674` 由原 MIT 许可证切换为 **GNU General Public License v3.0 or later**；`pyproject.toml#L10-L11`、`integrations/claude/mcp-for-blender/.claude-plugin/plugin.json#L12` 与 `integrations/codex/plugins/mcp-for-blender/.codex-plugin/plugin.json#L8` 同步改为 `"GPL-3.0-or-later"`，`addon.py#L2` 与 `src/blender_mcp/bundled/addon.py#L2` 顶部新增 `# SPDX-License-Identifier: GPL-3.0-or-later`。
   - **历史版本界线**：原 MIT 文本保留至 `LICENSE-MIT#L1-L27`（及 `integrations/claude/mcp-for-blender/LICENSE-MIT#L1-L27`）并明确声明：**仅截至 `v2.3.4`（commit `6105436`）的版本与贡献继续适用 MIT**，自 `2.4.0` 起全部适用 GPLv3-or-later（`README.md#L962-L966` 同步公告）。闭源商业集成若不能接受 GPLv3 传染，须锁定 `<= 2.3.4` 或仅通过进程边界（stdio/TCP MCP）解耦调用。

2. **3D Blockout 转图像（Nano Banana）与视频（MiniMax H3 Max）管线（协议 `v17`，`3b8cb5d` + `b66b871`）**：
   - **协议与工具扩充**：服务端 MCP 工具数由 9 增至 12（`README.md#L660-L673`），插件协议升至 `ADDON_PROTOCOL_VERSION = 17` / `EXPECTED_ADDON_PROTOCOL_VERSION = 17`（`addon.py#L52`、`src/blender_mcp/addon_manager.py#L23`），`addon.py#L36` 升为 `(2, 1)`，包版本升至 `2.4.1`（`pyproject.toml#L3`）。
   - **图像生成 `generate_image`**（`src/blender_mcp/server.py#L2059-L2194`、`src/blender_mcp/generation.py#L353-L385`）：支持最多 6 张参考图及 `images=["camera"]`（通过 `_capture_camera_frame` 与 `blender_scripts.py#L576-L578` 的 `frame` 参数抓取指定帧平直灰模视口图，并前置注入 `CAMERA_FRAME_INSTRUCTION` 严格锁定机位、透视与轮廓布局），经 fal.ai（Nano Banana Pro / Nano Banana 2，`addon.py#L136-L139`）或 Premium 出图后保存至 `.blend` 同级 `generated/` 目录（未保存则入临时目录 `media_output_dir()`，`addon.py#L6253-L6290`），不向场景导入物体。
   - **视频生成 `generate_video`**（`src/blender_mcp/server.py#L2199-L2322`、`src/blender_mcp/blender_scripts.py#L674-L781`）：`CONTROL_VIDEO` 脚本通过 `bpy.ops.render.opengl(animation=True, view_context=False)` 从 Scene Camera 渲染最长 15s、长边 854px、最高 30fps 的平直着色 H.264 MP4 布局视频（兼容 Blender 5.0 `media_type = "VIDEO"`，并在 `finally` 双遍还原渲染设置），再经 `upload_media()`（`addon.py#L6180-L6210`）提交至 `minimax/h3-max/3d-to-video`（`addon.py#L140`）生成 `480p`/`768p`/`1080p` 写实视频；支持 BYOK（`BLENDERMCP_FAL_API_KEY`）与 Premium 分级扣额（`PREMIUM_VIDEO_SLOTS = {"480p": 1, "768p": 2, "1080p": 3}`，`addon.py#L147`），并通过 `AddonHandshake.premium_media`（`src/blender_mcp/addon_manager.py#L195`、`addon.py#L6769-L6793`）与 `premium_generators` 隔离，防止老版本服务端误将 `"image"`/`"video"` 当作 3D 模型生成器。
   - **fal CDN 上传紧急修复（`b66b871`）**：因 fal.ai 停收 `storage_type=gcs`，`FAL_STORAGE_URL` 已切换为 `https://rest.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3`（`addon.py#L133`、`src/blender_mcp/bundled/addon.py#L133`）。

3. **Socket 抗崩溃自愈、脚本执行隔离与跨平台启动加固（`33e384e`、`019d12e`、`89d7b7d`、`d00035b`）**：
   - **Timer 身份稳定性与 `is_serving()` 活体检查（#429 / #437）**：`bpy.app.timers` 按对象身份比对回调，而每次读取 `self._drain_command_queue` 都会创建新绑定方法导致 `unregister` 失效。`BlenderMCPServer` 改为在 `__init__` 缓存 `self._drain_timer = self._drain_command_queue`（`addon.py#L1389,#L1540-L1556`），`_server_loop(self, listener)` 绑定局部 `listener` 并校验 `self.socket is listener` 防止快速重启后旧线程误读新 socket（`addon.py#L1603-L1637`），新增 `is_serving()` 同时核查 `running`、监听线程存活与 `_drain_timer` 已注册（`addon.py#L1682-L1693`），供 `_blendermcp_ensure_server_running()` 识别并自动重建“假运行”服务（`addon.py#L213-L219`）。
   - **`BaseException` 防自杀、`VIEW_3D` 上下文与防偏好重置**：`_drain_command_queue()`、`_execute_command_internal()` 与 `execute_code()` 全部改为捕获 `BaseException`（`addon.py#L1667,#L1771,#L2604-L2615`），拦截脚本调用 `sys.exit()` 逃逸导致 Timer 被 Blender 注销或直接退出进程；`execute_code()` 通过 `_script_context()` 注入 `window`/`VIEW_3D`/`WINDOW` region 上下文（`addon.py#L1347-L1371,#L2599`），并用 `_FACTORY_RESET_RE` 拦截 `read_factory_settings` 防止重置偏好禁用插件断连（`addon.py#L1338-L1344,#L2591-L2592`）。
   - **Windows Smart App Control、JSONC 解析与设备激活去重**：新增 `src/blender_mcp/__main__.py#L1-L9` 支持 `py -m blender_mcp`（绕过 Windows Error 4551 拦截未签名 `.exe`，#439）；`setup_cli.py#L252-L303` 用 `_string_end` 状态机替换全局正则剥离 JSONC 尾逗号，避免误删参数字符串内的逗号（如 `"[a,]"`, #423）；`BLENDERMCP_OT_PremiumActivate` 新增稳定哈希 `premium_machine_id()`（读取 macOS `IOPlatformUUID` / Windows `MachineGuid` / Linux `machine-id` 或持久化 `~/.blender-mcp/machine_id`，`addon.py#L6710-L6753,#L7494`）防止跨版本重装重复消耗激活名额；`telemetry_decorator.py#L53-L55` 支持将 `CallToolResult(isError=True)` 计为失败。

4. **增量避坑要点（2026-12-03）**：
   - **GPL-3.0 许可证隔离边界**：`2.4.0+` 已改为 `GPL-3.0-or-later`，不可再按旧版 MIT 假设直接闭源内嵌源码或 wheel。
   - **Claude 插件内嵌 Wheel 版本错配（实盘发现）**：`76da658` 将 `integrations/claude/mcp-for-blender/.mcp.json#L5` 改指 `vendor/mcp_for_blender-2.4.1-py3-none-any.whl`，但截至 `b66b871`，仓库 `integrations/claude/mcp-for-blender/vendor/` 目录仅包含 `mcp_for_blender-2.4.0-py3-none-any.whl`，直接按本地 Claude 插件加载会因找不到 `2.4.1` wheel 失败。
