---
title: "后台原生桌面操控（Cua Driver）与四层本地自动化路由模式"
date: 2026-12-03
tags:
  - pattern
  - computer-use
  - agent
  - mcp
  - routing
sources:
  - "../repos/trycua__cua.md"
summary: "沉淀基于 Cua Driver 的非抢焦后台桌面操控架构（AX/SkyLight + query/since 增量 + run_steps/run_script + 懒载 MCP），以及与 agent-desktop、隔离 Chrome CDP 和真机 Pinky 互补的四层本地自动化路由决策树。"
domain: "agent"
verdict: "后台桌面操控四层路由与懒载MCP规范"
summary_en: "Four-layer macOS desktop automation routing separating background cua-driver, system agent-desktop, dedicated CDP, and mobile pinky."
visibility: "public"
---

# 后台原生桌面操控（Cua Driver）与四层本地自动化路由模式

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要让 Agent 在用户继续前台打字/编码的同时，后台操作原生 macOS/Windows/Linux 桌面应用或 Electron 应用（如 Contacts、Preview、Finder、剪映桌面端、Blender UI 弹窗、LibreOffice 等）。
  - 存在多步填表、列表逐行搬运或条件分支点击，单步 `screenshot → LLM → click` 往返过慢且极易爆 Token 时。
  - 本机同时存在多个自动化渠道（桌面原生、系统状态栏、Chrome 网页工作台、实体手机），需要明确边界防止互踩 TCC、浏览器隔离与日常焦点。
- **什么时候不该用（过度设计信号）**：
  - 网页任务或已开放明确 CLI / REST API / 本地文件的任务：优先直接用脚本、官方 CLI 或隔离浏览器 CDP，不要退化为 GUI 模拟点击。
  - 纯通知中心弹窗、菜单栏状态图标（`menu-bar-extras`）、Dock 或需要拉起隔离 macOS Apple Virtualization 虚拟机：直接用 `agent-desktop` 专有能力。

## 问题本质

- **传统桌面 Agent 的三类失效根因**：
  1. **前台焦点互斥**：普通鼠标键盘注入（`CGEventPost` / `osascript`）会强行置前目标窗口并劫持全局焦点，人与 Agent 无法并发共享主机。
  2. **上下文与轮次爆炸**：全量无障碍树一次 40–100 KB，50+ MCP 工具全量 `eager` 注入会污染每次对话常驻前缀，每点一个框往返一次 LLM 则让 10 步任务耗时翻 5 倍。
  3. **跨界面权限混线**：若让桌面工具直接 `--grant existing-profile` 接管用户日常 Chrome，或把自动配置脚本全量注入所有终端/IDE，极易污染日常账号态或覆盖既有计费认证（如 Gemini CLI `modelProvider`）。

## 标准解法与最小实现骨架

1. **四层本地自动化路由矩阵**：
   - **L1 · 原生 / Electron 后台桌面应用 → `cua-driver`（优先）**：通过 `cua-driver mcp`（懒载）或 `cua-driver call` 执行后台非抢焦交互。观察强制三步瘦身：`get_window_state(query: "...")` 窄读 → `since: "latest"` 行级增量 Diff → 纯刷新句柄传 `include_screenshot: false`。批处理：线性多步用 `run_steps`（≤64 步 + 末尾 `observe:{}`），含循环/条件分支用内嵌 QuickJS 沙箱 `run_script`。
   - **L2 · macOS 系统 Shell 表面与本地隔离 VM → `agent-desktop`**：仅在操作 Notification Center、`--surface menu-bar-extras`、`--surface dock` 或 `sandbox create --provider macos` 虚拟桌面时选用。
   - **L3 · 网页工作台与登录态站点 → 隔离 Profile `Google Chrome Beta` + CDP (`127.0.0.1:9224`)**：经 `agent-chrome ensure` 驱动隔离 Profile；严禁触碰桌面 1 日常 Chrome，严禁对 `cua-driver` 传入 `--grant existing-profile`。
   - **L4 · 实体 iPhone / Android 真机 → `pinky`**：涉及真机 App、微信文章广告实测或真机 UI 验收时走 `pinky`。

2. **Antigravity 安全武装标准步骤（Mac）**：
   - **纯净安装核心**：使用 `CUA_DRIVER_NO_CONNECT=1 CUA_DRIVER_NO_TEST=1 CUA_DRIVER_NO_MODIFY_PATH=1` 配合 `--no-connect --no-test --no-modify-path` 安装纯 MIT 核心与 `/Applications/CuaDriver.app`，不装 AGPL `cua-perception`。
   - **OS 过滤技能包**：将仅含当前系统手册（如 `MACOS.md`）的 Skill 包安装至 `~/.agents/skills/<skill-name>`（与 `agent-desktop` 同层渐进披露）。
   - **懒载 MCP 注册**：执行 `agy mcp add cua-driver /path/to/home mcp` 写入 `~/.gemini/config/mcp_config.json`，不加 `eager: true`，让 50+ 工具按需加载。
   - **保留账号鉴权体系**：在 Google AI Ultra 宿主绝不覆盖 `~/.gemini/antigravity-cli/settings.json` 中的 `modelProvider`，防止强行切走 Ultra 额度。

3. **自定义后台 Agent 最小循环骨架（Interactions API + UniFFI SDK）**：
   ```python
   # 仅暴露 ~11-13 个精选工具，避免 50+ 工具 Schema 干扰决策
   TOOLS = [
       "list_apps", "list_windows", "get_window_state",
       "click", "type_text", "set_value", "press_key", "hotkey",
       "scroll", "invoke_menu", "verify_state", "run_steps", "run_script",
   ]
   # 循环内通过 previous_interaction_id 延续服务端状态，仅回传最新 function_result
   # 关键参数：timeout=20*60，常规操作 thinking_level="low"，跨文档规划升 "high"
   ```

## 反模式与常见踩坑

- **把 50+ 工具设为 `eager` 或全量塞入自定义 SDK**：提示词暴涨且增加同义工具误选；必须依赖 MCP 懒加载或代码侧工具白名单裁剪。
- **匿名 CLI 跨步复用 `element_token`**：`cua-driver call` 不传一致 `session` 参数时快照会在单次调用后销毁，报 `stale_element_token`；多步 CLI 必须显式传相同 `"session"`，或直接合并为单次 `run_steps` / `run_script`。
- **误装 `cua-perception` 或误用 `--grant existing-profile`**：前者引入 AGPL-3.0-only OmniParser 传染边界（且 Gemini 原生视觉已足够直接读单窗截图），后者破坏双桌面浏览器隔离。
- **忽略 macOS TCC 的独立归因主体**：在 macOS 27+ 上，`CuaDriver.app` 需在「设备控制与数据访问（辅助功能）」和「录屏与系统录音」单独勾选；若采用进程内 `embedded` 模式，权限则归因到终端/IDE 本身且丢失 Cursor Overlay。

## 源码锚点与参考

- 源码实例：[`trycua/cua@3ba6c9d`](../repos/trycua__cua.md)（`libs/cua-driver/rust/crates/{cua-driver,cua-driver-core,platform-macos,cua-driver-sdk}`）
