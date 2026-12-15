---
title: "aicodeking/leanrea"
date: 2026-11-30
repo: "aicodeking/leanrea"
commit: "09ba4aa"
tags:
  - reverse-engineering
  - agent-skills
  - cli-routing
  - context-budget
  - benchmark
summary: "用单文件 66 行本地 CLI 路由 Skill（leanrea/SKILL.md）替代 207+ 工具的重型 REA MCP Server，并附带 36 次对照基准 harness（Electron/Mach-O/Go/深度反汇编），在保持同等准确率下实现耗时 -38%、轮次 -56%、Token -60%、费用 -35%，同时实测暴露全量加载 MCP Schema 的 369k Token 上下文税。"
domain: "tooling"
verdict: "单文件CLI路由技能，反击重型MCP上下文税"
summary_en: "Single-file 66-line local CLI reverse-engineering skill + 36-run REA benchmark cutting wall time 38%, turns 56%, and tokens 60% with zero MCP."
visibility: "public"
---

# aicodeking/leanrea

> 仓库地址：https://github.com/aicodeking/leanrea · 审计版本：`aicodeking/leanrea@09ba4aa` · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：面向使用 Claude Code 等具备 Shell 执行能力的 Coding Agent 开发者，提供一个 **零 MCP、纯原生命令行工具路由** 的轻量逆向工程 Skill（`leanrea/SKILL.md`）以及可复现的 REA 对比评测套件（`bench/`）。
- **相比常规做法解决的关键痛点**：
  1. **巨型 MCP 工具目录的上下文税与高轮次开销**：`bench/mcp_list.py` 实测 `rea-agents@6.5.0` 的 `tools/list` 暴露 207 个工具、高达 **3.35 MB JSON**（含 745 KB 输入 Schema 与 2.46 MB 输出 Schema，`bench/BENCHMARK.md#L65`）。关闭延迟工具搜索时，单次“回复 OK”的上下文开销暴涨 **+369k tokens（$1.60）**，即便开启延迟搜索并调用 Skill 仍多消耗 +11.3k tokens（`bench/BENCHMARK.md#L57-L63`）。
  2. **把大模型已熟悉的 CLI 包进 MCP 反而变慢变贵**：Electron/Mach-O/Go 常规逆向中，`otool`/`nm`/`rg`/`go version -m`/`@electron/asar` 组合往往 2–4 次 Shell 批处理即可出结论，无需多层 MCP 往返与 JSON 序列化。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 Markdown 技能指令（`leanrea/SKILL.md`，66 行 / ~8 KB）+ Python 3 标准库评测脚本 + Bash 环境脚本，零外部 Python 依赖；依赖系统已有逆向 CLI（`file`, `otool`, `nm`, `strings`, `rg`, `jq`, `go`, `npx @electron/asar` 等）。
- **关键目录树与职责划分**：
  - `leanrea/SKILL.md`：全部逆向方法论、8 条硬规则、3 条一键首轮探针命令、17 类目标格式 CLI 路由表与 6 条提速模式。
  - `bench/setup.sh`：固定评测基线（安装 `rea-agents@6.5.0`，拷贝本机 Notion 7.35.1 `app.asar` + `mac_utils.node` 与 Homebrew `gh`）。
  - `bench/tasks.json`：4 类任务（`electron` / `native` / `go` / `deep`）及正则答案核验键。
  - `bench/run.py`、`bench/run_all.sh`：三臂（`none` / `leanrea` / `rea`）× 4 任务 × 3 重复 = 36 次 headless `claude -p` 评测执行器与正则打分器。
  - `bench/mcp_list.py`、`bench/ctx.sh`：MCP `tools/list` 体积探针与“Reply with exactly OK.”上下文空载开销探针。
  - `bench/BENCHMARK.md`、`bench/results/final.jsonl`：2026-10-16 实测报告与原始逐次运行 JSONL 记录。

## 核心实现源码级剖析（附文件路径与行号）

1. **8 条上下文/轮次压缩铁律与“观测 vs 推断”轻量化约定**（`leanrea/SKILL.md#L10-L18`）：
   - **APFS 零拷贝工作副本**：`cp -c` 瞬间复制目标到 `$TMPDIR/re/<name>` 并跨轮复用解压目录，避免破坏原件与重复解包（`#L11`）。
   - **先魔数与低成本清单，最后才反编译**：先 `file -b` 与 magic bytes 分流，再用 `rg -uu`（绕过 `.webpack/` / `.vite/` 等隐藏或被 ignore 目录）和正则窗口切片 `rg -o '.{0,200}NEEDLE.{0,200}'`，严禁 `cat` 大型压缩 JS 文件（`#L12-L14`）。
   - **单次 Shell 批处理抗轮次税**：“Turns cost more than bytes”——把多个独立探针合并进**单次** Shell 调用，用 `;` 与带引号的 `echo '--- name'` 分隔（防 zsh 展开裸 `==x`），所有输出必须 `head` 或 `-m` 截断，目标 **2–4 轮**内收敛（`#L15,L18`）。
   - **轻量级证据标注**：不引入数据库或哈希账本，仅通过 Prompt 约束每条结论标明 **seen**（带 `file:offset`/符号/字符串）或 **inferred**，未查到标 **unknown** 而非“不存在”，并区分静态阅读与运行观测（`#L16`）。

2. **一键首轮探针与 17 类制品 CLI 路由表**（`leanrea/SKILL.md#L20-L64`）：
   - 预置 Mach-O（`file` + `lipo` + `otool -L` + `nm -gU`/`nm -u` + `strings` + `otool -tV > dis.txt`）与 Electron（`@electron/asar extract` + `jq` + `.node` 列表 + `exposeInMainWorld` 扫描）的一键复合命令，直接把常规 5–6 轮侦察压成 **1 轮**（`#L21-L33`）。
   - 路由表（`#L35-L55`）完整覆盖 Electron、Web/SourceMap、Hermes（魔数 `c6 1f bc 03`）/bytenode、Mach-O、ELF/PE、Go（`go version -m`）、Rust（`.dep-v0` 依赖段）、.NET（`ilspycmd`）、APK（`jadx`/`apktool`/Flutter `libapp.so` 魔数 `f5 f5 dc dc`）、WASM、SQLite（含 `-wal` 只读打开）、plist/`Assets.car`、pcap/HAR、固件、网站与运行时动态观测（`lldb`/`dtrace`/`frida`）。
   - 提速套路明确指出 `otool -tV` 的 `literal pool for` 注释可直接反查字符串所属函数，读 `bl` C++ 调用链往往比逐条读指令更快（`#L57-L63`）。

3. **可复现三臂基准 Harness 与 MCP Schema 体积审计**（`bench/run.py#L10-L51`、`bench/mcp_list.py#L5-L25`、`bench/ctx.sh#L8-L15`、`bench/tasks.json#L1-L51`）：
   - `run.py` 为每次评测创建干净隔离目录并 `cp -c` 拷贝目标，通过 `claude -p --model sonnet --output-format stream-json --strict-mcp-config --no-session-persistence --max-budget-usd 4` 严格隔离会话与工具配置；按 `arm` 注入不同 Skill/MCP 配置，解析流式 JSON 提取 `num_turns`、`total_cost_usd`、缓存读写 Token 及工具调用序列，并用 `tasks.json` 中的确定性正则字典逐项判分（`run.py#L15-L50`）。
   - `mcp_list.py` 直接以 JSON-RPC 2.0 stdio 与 MCP 服务端握手，循环沿 `nextCursor` 翻页拉全 `tools/list`，分别统计 `inputSchema`、`outputSchema`、`description` 与 `instructions` 字节数及启动/列表耗时（`mcp_list.py#L13-L25`）。
   - `ctx.sh` 用极简提示 `"Reply with exactly OK."` 配合 `ENABLE_TOOL_SEARCH=false` 精确分离空载基线（31.4k）、`leanrea` 技能（+3.1k）、REA 延迟搜索（+3.5k/+11.3k）与 REA 全量加载（+369k）的上下文成本（`ctx.sh#L11-L15`、`bench/BENCHMARK.md#L55-L65`）。

4. **实测结论与微基准差异**（`bench/BENCHMARK.md#L16-L74`）：
   - 12 次总计：`leanrea` 耗时 **388 s / $2.17 / 55 轮 / 2.40 M tokens（74/75 分）**，对比 `rea` 的 **627 s / $3.36 / 124 轮 / 5.93 M tokens（75/75 分）** 与裸跑 `none` 的 **479 s / $2.21 / 81 轮 / 3.11 M tokens（67/75 分，在 `deep` 任务出现 1 次拒答）**。
   - 单操作微基准揭示关键性能鸿沟：Notion Electron 分析时 REA CLI 默认因 `artifact_integrity_mismatch` 失败，加 `--integrity-policy record-and-continue` 后耗时 **47.9 s 并吐出 140 MB**，而 `asar extract + rg -uu` 仅需 **4.8 s / 24 KB**（`#L73`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **用实证基准检验“重 MCP vs 轻 Skill”架构边界**：不空谈理念，而是用 `mcp_list.py` + `ctx.sh` + 36 次 `run.py` 对照实验量化证明，当宿主模型已精通 POSIX/平台原生 CLI 时，把薄封装放进 200+ 工具的 MCP 会引入显著的轮次税与 Schema 税。
  - **单轮批处理探测范式**：将多条只读侦察命令合为一次带分隔符与截断上限的 Shell 执行，极大幅度压缩 Agent 多轮缓存重读费用。
  - **反拒答副作用**：在 `deep` 二进制反汇编任务上，`leanrea` 相比裸跑 `none` 消除了模型误触发安全拒答的情况（`bench/BENCHMARK.md#L30,L53`）。
- **局限、隐含假设与潜在坑点**：
  - **强依赖宿主机本地工具链与 Bash 权限**：无法像 REA 那样提供跨会话 SHA-256 证据账本、Ghidra/Hopper/IDA 受管桥接会话或防提示注入 `_meta` 边界；深度反编译复杂混淆二进制时仍需外接 Ghidra/r2（`bench/BENCHMARK.md#L77`）。
  - **评测样本面偏窄且偏 macOS**：仅 n=3 重复、单一模型（Sonnet 5.5）、3 个 macOS 目标且未启用 Ghidra/Hopper/IDA 深度分析提供方（`bench/BENCHMARK.md#L76-L77`），正则评分也曾对 `Go 1.27.1` vs `go1.27.1` 产生假阴性（`#L41`）。
  - **针对的是 `rea-agents@6.5.0` 全量默认配置**：未覆盖 REA 后续 v6.10.1 引入的 `hot-cold` 4+1 工具渐进目录与 `compact` 输出 Schema 配置。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - 设计新的 Agent 工具集成前，优先用 `bench/mcp_list.py` + `bench/ctx.sh` 思路做一次 **Schema 字节与首轮 Token 审计**：若目标领域已有成熟标准 CLI（如 `git`、`ffmpeg`、`otool`、`sqlite3`），应优先编写 **≤ 100 行的 CLI 路由与批处理 Skill**，仅在需要长驻有状态会话、强审计账本或跨语言桥接时才建设 MCP Server。
  - `leanrea/SKILL.md#L10-L18` 的 **“APFS `cp -c` 隔离 + `rg -uu` 窗口切片 + 单次 Shell 批处理 + `head` 硬截断”** 规则可直接复用进任何本地文件取证或代码考古类 Skill。
