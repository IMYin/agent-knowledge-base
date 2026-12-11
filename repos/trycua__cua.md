---
title: "trycua/cua (libs/cua-driver)"
date: 2026-12-03
repo: "trycua/cua"
commit: "3ba6c9d"
tags:
  - agent
  - computer-use
  - rust
  - mcp
  - macos
summary: "剖析 trycua/cua 下纯 Rust 实现的跨平台后台桌面自动化驱动 cua-driver（v0.73.0）：覆盖 MCP 2026-07-28 stdio 协议、SkyLight SPI 非抢焦投递、query/since 增量快照、QuickJS run_script 与 UniFFI 多语言 SDK，及遥测/AGPL 边界。"
domain: "agent"
verdict: "Rust跨平台非抢焦桌面驱动与MCP底座"
summary_en: "MIT Rust background computer-use driver with MCP stdio, SkyLight SPI input, QuickJS batching, and UniFFI SDKs (AGPL perception optional)."
visibility: "public"
---

# trycua/cua (libs/cua-driver)

> 仓库地址：https://github.com/trycua/cua · 审计版本：`trycua/cua@3ba6c9d`（`v0.73.0`） · 审计日期：2026-12-03

## 定位与解决的真问题

- **核心定位与目标用户**：`libs/cua-driver` 是 `trycua/cua` 仓库中的跨平台后台计算机操控运行时（MIT 许可），面向需要操控原生桌面与 Electron/浏览器应用的 MCP Agent（Antigravity、Claude Code、Codex、Cursor）以及通过 Python/TypeScript 嵌入原生的客户端应用开发者。
- **相比常规做法解决的关键痛点**：
  - 传统 `CGEventPostToPid` 会跳过 WindowServer 的活动监控唤醒（activity-monitor tickle），导致 Chromium/Catalyst 等应用拒收后台合成事件，而直接前台点击又会抢焦点与移动真鼠标；`cua-driver` 在 macOS 通过 AX RPC 与 SkyLight SPI 双轨实现后台非抢焦交互。
  - 全量桌面无障碍树动辄 40–100 KB（2,000–5,000 节点），`cua-driver` 通过默认 250 节点上限、`query` 过滤、`since: "latest"` 行级 diff 与 `run_steps`/`run_script` 复合执行大幅压缩上下文与 LLM 往返耗时。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Rust Workspace（2021 edition，15 个 crate，release 启用 `fat` LTO 与 `strip = "symbols"` 并将 Mac arm64 二进制压至 ~24.8 MB）；异步核心基于 `tokio`；内嵌脚本沙箱基于 `rquickjs` `0.14`；跨语言绑定采用 `uniffi = "=0.31.0"`；macOS 截图采用原生 `screencapturekit`；可选视觉扩展采用 `ort`（ONNX Runtime）。
- **关键目录树与职责划分**（均位于 `libs/cua-driver/` 下）：
  - `rust/crates/cua-driver/`：CLI 入口、MCP stdio 代理（`proxy.rs`）、UDS 守护进程（`serve.rs`）、本地 MCP HTTP 端点（`mcp_http.rs`）、技能分发（`skills.rs`）、Agent 自动接入（`connect.rs`）与遥测（`telemetry.rs`）。
  - `rust/crates/cua-driver-core/`：跨平台工具协议、`element_token` 生命周期、`window_state_view` 增量视图、`run_steps`（`batch_tools.rs`）、QuickJS `run_script`（`script_tool/`）、权限模式与策略引擎（`authorization.rs`）及 CDP 绑定浏览器核（`browser/`）。
  - `rust/crates/platform-macos/`（及 `platform-windows/`、`platform-linux/`）：各 OS 后台输入合成、ScreenCaptureKit/SkyLight 跨 Space 抓屏与 TCC 引导。
  - `rust/crates/cua-driver-sdk/` & `cua-driver-bindgen/`：`CuaDriver` 原生库与 Python（`python/src/cua_driver/`）/ TypeScript（`typescript/src/`）UniFFI 包装。
  - `rust/crates/cua-perception/`：独立可安装的离线视觉区域解析扩展（`v0.2.2`，含 AGPL-3.0-only OmniParser 注意事项）。

## 核心实现源码级剖析（附文件路径与行号）

1. **MCP 双协议栈与 `/Applications/CuaDriver.app` TCC 归因**（`libs/cua-driver/rust/crates/cua-driver/src/proxy.rs#L1-L21,#L1038-L1057`；`cli.rs#L1762-L1825`；`mcp_http.rs#L325-L355`）：
   - `cua-driver mcp` 通过 stdio 同时支持现代 MCP `2026-07-28`（无需 `initialize` 即可调用工具发现与 `skill://cua-driver/...` 资源读取，并返回 `resultType: "complete"` / `cacheScope: "private"`）与兼容 `2025-06-18`；其回环 HTTP 端点则明确锁定仅支持历史版 `2025-06-18` 并在收到 `2026-07-28` 时返回报错指向 stdio。
   - 在 macOS 上，若直接由终端/IDE 启动裸二进制，TCC 权限会归属宿主终端且失去应用级 Cursor Overlay；因此 `cli.rs#L1762-L1785` 通过 `/usr/bin/open -n -g` 精确按 `/Applications/CuaDriver.app` 路径拉起后台服务实例并监听 UDS，`proxy.rs` 充当无感知 JSON-RPC stdio 代理。

2. **快照句柄隔离、`query` 与 `since: "latest"` 行级增量视图**（`libs/cua-driver/rust/crates/cua-driver-core/src/element_token.rs#L7-L74,#L138-L160`；`window_state_view.rs#L32-L48`；`platform-macos/src/tools/get_window_state.rs#L37-L104`）：
   - `element_token` 采用 `<snapshot_id>:<element_index>`（如 `s0000002a:11`），由原子递增 `SNAPSHOT_COUNTER` 铸造，且严格按 `session` 隔离（匿名单次 CLI 调用结束后即失效，文档提示跨步需传同一 `session` 标签）。同会话下对同一 `(pid, window_id)` 重新快照会淘汰旧句柄，并在 `stale_token_without_pid` 报错中主动附带 `current_snapshots` 列表助模型自愈，避免盲目重读。
   - `get_window_state` 默认将树格式收紧为单一紧凑 Markdown（`tree_format: "markdown"`）并把默认遍历上限从 2,000/5,000 压至 `DEFAULT_MAX_ELEMENTS = 250`；支持大小写不敏感的 `query`（含 `a|b` 或匹配，保留原编号与祖先路径）；后续重读传入 `since: "latest"` 时对 Markdown 行计算 `+`/`~`/`-` Diff（缓存 TTL 15 分钟、每窗 8 份、`DIFF_CELL_LIMIT = 6_000_000`、当 Diff 超过全文 `60%` 时自动回退完整输出）。

3. **后台非抢焦输入与跨 Space 截图**（`libs/cua-driver/rust/crates/platform-macos/src/input/mod.rs#L4-L32`；`input/skylight.rs#L4-L133`；`capture.rs#L8-L55`）：
   - 动作优先走 `AXUIElementPerformAction` 纯 RPC（可操作遮挡或后台窗口，零鼠标移动与焦点抢占）。需要坐标/键盘事件时，通过 `dlopen`/`dlsym` 解析私有 SkyLight SPI `SLEventPostToPid`（触发活动监控唤醒以触达 Chromium/Catalyst）并在 macOS 14+ 构造附加 `SLSEventAuthenticationMessage`；多文档窗口打字前经 `prime_exact_window_key` 校验 `AXFocusedWindow` 后通过 `WindowKeyScope` 借用并在 `Drop` 时归还，从不调用激活前台。
   - 截图主路径采用 `SCScreenshotManager::capture_image` + 2 秒 TTL/32 容量的 `SCContentFilter` 热缓存，避免反复枚举 `SCShareableContent`；若目标窗口位于未激活的另一个 macOS Space，则通过 `SLSHWCaptureWindowList` 直接读取窗口后备缓冲（backing store），同样不切换 Space 或前置窗口；`/usr/sbin/screencapture` 仅作兼容回退且可用 `CUA_DRIVER_DISABLE_SCREENCAPTURE=1` 禁用。

4. **双层复合执行引擎：`run_steps` 与 QuickJS 沙箱 `run_script`**（`libs/cua-driver/rust/crates/cua-driver-core/src/batch_tools.rs#L36-L146,#L623-L680`；`script_tool.rs#L14-L78`；`script_tool/engine.rs#L4-L44`）：
   - `run_steps` 允许单次调用最多编排 `MAX_STEPS = 64` 步动作工具（含模型常写别名纠偏如 `press`→`press_key`、特殊符号自动转 `type_text`），总墙钟预算 `MAX_BATCH_MS = 60_000` ms，每步 `expect` 上限 4 条且共用 `ToolRegistry` 权限审查，并在末尾可选附带单次 `observe` 增量读取；遇对话框抢焦点失败时自动补读该对话框窗口并返回。
   - `run_script` 内嵌独立线程的 `rquickjs` 引擎，刻意不挂载 QuickJS `std`/`os` 模块与 `import()` 加载器，禁用文件系统、网络与环境变量访问，仅通过 `__host` 转发白名单动作与读工具；硬限制包括：源码 `<= 64 KB`、堆 `32 MB`、JS 栈 `1 MB`、默认超时 `30s`（上限 `120s`）、默认调用 `100` 次（上限 `500` 次）、返回保留最多 2 张图片与 `8,000` 字符文本；可通过 `CUA_DRIVER_DISABLE_RUN_SCRIPT=1` 或 `config.json` 禁用且模型无法通过 `set_config` 篡改开关。

5. **三级权限模式、浏览器显式授权与遥测/扩展边界**（`libs/cua-driver/rust/crates/cua-driver-core/src/authorization.rs#L127-L162,#L431-L448`；`browser/mod.rs#L4-L40`；`cua-driver/src/telemetry.rs#L4-L48`；`docs/perception-extension.md#L1-L45`）：
   - 运行时在启动时固定 `PermissionMode`（`standard`、`bounded` 需已审批 Capability Manifest、`unrestricted` 需 `--dangerously-bypass-approvals`）。
   - `browser_prepare` 绑定原生 `(pid, window_id)` 到 CDP 靶标并支持穿刺 Shadow DOM 与同进程/OOPIF iframe；但连接用户现有已登录浏览器 Profile 被列为 R2 风险适配器 `browser_prepare.existing_profile`，在 `standard` 模式下缺 `--grant existing-profile` 或宿主同意即返回 `browser_consent_required`（TTL 30m idle / 8h abs）。
   - `telemetry.rs` 显示程序默认开启产品遥测向 `https://eu.i.posthog.com/capture/` 上报事件（不过不采集提示词、工具参数、截屏、树、应用名与 URL），可通过环境变量 `CUA_DRIVER_RS_TELEMETRY_ENABLED=0` 或 `~/.cua-driver/config.json` 关闭。
   - `cua-perception` 扩展（`v0.2.2`）仅在用户显式 `cua-driver extension install` 后启用，核心包不下载权重，避免将 AGPL-3.0-only 的 OmniParser 带入 MIT 核心分发。

6. **UniFFI C ABI 与 Python / TypeScript 同源 SDK**（`libs/cua-driver/rust/crates/cua-driver-sdk/src/lib.rs#L4-L10,#L131-L142`；`typescript/src/index.ts#L15-L42`；`typescript/src/daemon.ts#L1-L92`）：
   - `cua-driver-sdk` 基于 `uniffi = "=0.31.0"` 导出单一原生动态库同时供 Python (`cua_driver`) 与 TypeScript (`@trycua/cua-driver`) 加载。在 macOS 上，`CuaDriver.create()` 默认先尝试连接或 `open -n -g -a CuaDriver --args serve` 启动 `/Applications/CuaDriver.app` 守护进程以继承 App TCC 与 Cursor Overlay，失败或传入 `{ embedded: true }` 时才退回进程内嵌运行时。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - `since: "latest"` + 超过 60% 自动退化全量输出的混合 Diff 策略，既减少 70%+ 重复树 Token，又避免剧烈界面重排时 Diff 比原文更长的负优化。
  - `run_steps`（线形原子批处理 + 别名容错 + 末尾自补救快照）与 `run_script`（无 IO QuickJS 沙箱闭环）把 GUI 多步确定性交互从「N 次模型推理」压缩为「1 次工具调用」。
  - macOS 下通过独立签名 `.app`（`CuaDriver.app`）+ LaunchServices 自动重拉起分离 TCC 归因，避免终端/IDE 宿主反复索权。
- **局限、隐含假设与潜在坑点**：
  - **私有 SkyLight SPI 依赖风险**：`SLEventPostToPid`、`SLSEventAuthenticationMessage` 与 `SLSHWCaptureWindowList` 属 macOS 私有符号（`dlopen`/`dlsym` 容错），随 macOS 大版本升级存在签名变更或失效风险。
  - **系统 Shell 表面与本地 macOS VM 缺口**：对照本机已装的 `vercel-labs/agent-desktop`（v1.3.1），`cua-driver` 主打跨平台（含 Windows UIA / Linux AT-SPI·Wayland）后台应用操控与复合批处理，但没有 `agent-desktop` 专有的 `--surface notification-center` / `menu-bar-extras` / `dock` 等系统 Shell 原语及 `sandbox create --provider macos` 本地 Apple Silicon 虚拟化命令。
  - **默认开启 PostHog 遥测与自动化安装副作用**：安装脚本默认触发 `cua-driver connect` 扫描修改其他已装 Agent 配置，且无显式关闭时会上报匿名事件统计；对已有严格 MCP/浏览器隔离的工程机必须加 `--no-connect --no-test` 并在需要时禁遥测。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - 本地 Antigravity 等多 Agent 宿主配置桌面能力时，采取「懒载 MCP（不设 `eager: true` 避免 50+ 工具 schema 常驻爆上下文）+ 宿主按 OS 过滤的 Skill 目录（仅留 `MACOS.md`）+ 绝不开 `--grant existing-profile`」配置模板。
  - 开发需要操作外部原生软件的 Python/TS 后台工具时，复用 `cua-driver` UniFFI SDK + Gemini Interactions API `previous_interaction_id` + 11–13 精选工具子集架构。
- **关联 Pattern**：[后台原生桌面操控（Cua Driver）与四层本地自动化路由模式](../patterns/background-computer-use-cua-driver-and-agent-desktop-routing.md)
