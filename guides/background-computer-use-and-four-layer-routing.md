---
title: "Background Computer-Use Without Focus Stealing & Four-Layer Local Automation Routing"
date: 2026-12-12
tags:
  - guide
  - computer-use
  - agent
  - mcp
  - routing
summary: "Replace focus-stealing foreground HID injection with non-stealing AX RPC + SkyLight SPI, 250-node since:latest line diffs (-70%+ tokens), 64-step run_steps + zero-IO QuickJS sandboxes, lazy MCP, and four-layer local automation isolation."
---

# Background Computer-Use Without Focus Stealing & Four-Layer Local Automation Routing

> **Core Takeaway**: Traditional desktop automation fails on three structural fronts: foreground `CGEventPost` / AppleScript calls steal user focus and mouse control, full accessibility trees dump `40–100 KB` (`2,000–5,000` nodes) on every step, and single-action `screenshot -> LLM -> click` loops multiply latency by `5×`. Switching to a non-stealing dual-rail driver (`AXUIElementPerformAction` + `SkyLight SPI`), `query` + `since: "latest"` line-level diffs (`-70%+` tokens), batched `run_steps` (`<= 64` steps) + zero-IO QuickJS `run_script`, and lazy-loaded MCP across four strictly isolated automation layers lets humans and agents share one machine concurrently.

## 1. Why Naive Desktop Agents Feel Broken

1. **Foreground Focus Mutex**: Posting HID events through `CGEventPost` or AppleScript forces the target application to the front and moves the real cursor, making human-agent concurrency impossible. Meanwhile, naive `CGEventPostToPid` skips WindowServer's activity-monitor tickle, so Chromium and Catalyst apps silently drop background events.
2. **Accessibility Tree & Schema Bloat**: Dumping an unfiltered UI tree sends `2,000–5,000` nodes (`40–100 KB`) per turn, while registering `50+` computer-use MCP tools eagerly bloats every prompt prefix.
3. **Serial Round-Trip Latency**: Running a 10-step form fill as 10 separate `screenshot -> model -> click` turns multiplies wall-clock time and token cost by `~5×`.
4. **Cross-Surface Credential Leakage**: Attaching desktop automation directly to a user's daily browser profile (`--grant existing-profile`) exposes personal cookies and authenticated sessions.

## 2. Four Engineering Fixes (Source-Verified in `trycua/cua`)

### 2.1 Non-Stealing Dual-Rail Input & Cross-Space Capture

- **Semantic RPC First**: Execute clicks and actions via `AXUIElementPerformAction` whenever possible—it operates on occluded or background windows with zero cursor movement and zero focus change.
- **Private SkyLight SPI + Backing-Store Capture**: When coordinate or keyboard input is required (e.g., Chromium/Electron/Catalyst), dispatch via `SLEventPostToPid` (with `SLSEventAuthenticationMessage` on macOS 14+) and borrow/restore window focus via `WindowKeyScope` without foreground activation. Capture inactive macOS Spaces directly from the WindowServer backing store (`SLSHWCaptureWindowList`) alongside `SCScreenshotManager` with a 2-second `SCContentFilter` cache.

### 2.2 Accessibility Tree Pruning & `since: "latest"` Line-Level Diff

- Tighten tree output to compact Markdown and cap traversal at `DEFAULT_MAX_ELEMENTS = 250` combined with case-insensitive `query` filtering (`a|b` OR matching while preserving ancestor paths and element indices).
- Bind every interactive handle as a session-scoped `<snapshot_id>:<element_index>` token (e.g., `s0000002a:11`) so stale clicks fail cleanly with `current_snapshots` for self-recovery.
- On subsequent reads, pass `since: "latest"` to emit only `+` / `~` / `-` line diffs—cutting repeated UI tree tokens by **`70%+`**—with an automatic fallback to full output when diffs exceed **`60%`** of the tree to prevent negative optimization during major layout changes.

### 2.3 `run_steps` (<= 64 Steps) & Zero-IO QuickJS `run_script`

- **Linear Multi-Step Workflows (`run_steps`)**: Pack up to `MAX_STEPS = 64` actions (with a `60,000 ms` batch budget, per-step `expect` assertions, alias normalization, and an optional trailing `observe: {}` diff) into **1 tool call**.
- **Conditional / Looping Workflows (`run_script`)**: Run deterministic loops inside an embedded single-threaded `rquickjs` sandbox with `std`/`os`/`import()` completely stripped (no filesystem, network, or env access), hard-capped at `64 KB` source, `32 MB` heap, `1 MB` stack, `30s` default timeout (`120s` max), and `100` default host calls (`500` max).

### 2.4 Lazy MCP & Four-Layer Local Automation Routing

Keep the `50+` desktop tools **lazy-loaded** (never `eager: true`) and route every local automation surface to its dedicated isolated lane:

| Layer | Target Surface | Recommended Tool | Isolation Rule |
| :--- | :--- | :--- | :--- |
| **L1** | Native macOS/Windows/Linux & Electron desktop apps | `cua-driver` (MIT Rust core) | Non-stealing background RPC; skip optional AGPL `cua-perception` |
| **L2** | OS shell surfaces (Notification Center, Menu Bar, Dock, local macOS VM) | `agent-desktop` | Dedicated system-shell & Apple Virtualization lane |
| **L3** | Web dashboards & authenticated sites | Isolated Chrome Beta CDP profile | Never touch the user's daily browser; ban `--grant existing-profile` |
| **L4** | Physical iOS / Android devices | Dedicated mobile device bridge | Real-device inspection & touch automation |

## 3. Minimal Safe Configuration Checklist

- **Clean Install**: Install with `--no-connect --no-test --no-modify-path` so setup scripts do not overwrite existing agent configs or provider auth; disable optional telemetry (`CUA_DRIVER_RS_TELEMETRY_ENABLED=0`) if desired.
- **Session Hygiene**: Always pass an explicit `session` ID across multi-step CLI calls (or batch via `run_steps` / `run_script`) to avoid `stale_element_token`.
- **Custom SDK Agents**: Expose only a curated `11–13` tool subset (`list_apps`, `list_windows`, `get_window_state`, `click`, `type_text`, `set_value`, `press_key`, `hotkey`, `scroll`, `invoke_menu`, `verify_state`, `run_steps`, `run_script`) instead of dumping all `50+` schemas.

## References

- Pattern: [Background Computer-Use (`cua-driver`) & Four-Layer Routing](../patterns/background-computer-use-cua-driver-and-agent-desktop-routing.md)
- Source Audit: [`trycua/cua` (`libs/cua-driver@3ba6c9d`)](../repos/trycua__cua.md)
