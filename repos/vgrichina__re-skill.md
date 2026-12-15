---
title: "vgrichina/re-skill"
date: 2026-11-30
repo: "vgrichina/re-skill"
commit: "64c3bff"
tags:
  - reverse-engineering
  - agent-skills
  - long-horizon-loop
  - binary-to-web
  - emulator
summary: "面向经典二进制/复古游戏完整逆向并移植到纯 HTML/JS Web 端的轻量 Claude Code 技能与无人值守会话循环脚手架（MIT）：禁用 Ghidra/radare2 等第三方反汇编器，要求 Agent 自建共享 labels.csv 的 Python 工具链与可选脚本化模拟器，以 REVERSE.md 活文档 + 10 步死胡同拆解规则（dead_ends.md）+ re_loop.sh 逐任务自动提交驱动数十轮跨会话收敛。"
domain: "agent"
verdict: "自研脚本+死胡同日志驱动的长程逆向移植循环"
summary_en: "Long-horizon binary-to-web RE skill enforcing self-built Python tools, shared labels.csv, 10-call dead-end splitting, and headless re_loop.sh."
visibility: "public"
---

# vgrichina/re-skill

> 仓库地址：https://github.com/vgrichina/re-skill · 审计版本：`vgrichina/re-skill@64c3bff` · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：面向需要将老旧闭源二进制程序（DOS MZ/平面可执行文件、NES/Game Boy 分页 ROM、Amiga Hunk 可执行体等）彻底逆向并 1:1 移植为纯 HTML Canvas 网页版的开发者，提供一套 Claude Code `/re` Skill 与长程无人值守会话驱动脚本（MIT 许可，`install.sh#L1-L23`）。
- **相比常规做法解决的关键痛点**：
  1. **多会话长程逆向的“记忆断层 + 重复撞墙”**：完整逆向一个游戏通常需要数十个独立 Agent 会话；普通做法在跨会话后容易重复分析已看过的地址、反复踩同一个死胡同或攒满上下文却没把发现写回磁盘。本项目用 `REVERSE.md` + `labels.csv` + `dead_ends.md` + `re_loop_sessions/` 组成文件态外部大脑，并强制“每 2–3 次工具调用立即写回发现”。
  2. **第三方巨型逆向套件的交互摩擦与不可脚本化**：刻意禁止 `radare2` / `Ghidra` / `ndisasm` 等外部反汇编器（`SKILL.md#L83`），转而让 Agent 为目标 CPU/平台量身编写极简、可复用、自动加载 `labels.csv` 的纯 Python `tools/` 工具集，使所有探测、解表、提图与对比都可确定性复现。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Claude Code Skill Markdown + Bash + `jq` + `git` + Python 3（由 Agent 在目标项目内按需生成 `tools/*.py`）。本仓库自身仅 8 个文件，零外部依赖。
- **关键目录树与职责划分**：
  - `SKILL.md`（195 行）：技能入口、动态命令注入（`!` 实时读取未完成任务/死胡同/最近会话）、三类任务规程、10 次调用卡死拆解规则、8 条历史踩坑清单与完整 `tools/` CLI 契约。
  - `phases.md`（217 行）：`Ph1`（识别）→ `Ph2`（解压）→ `Ph3`（自建反汇编/交叉引用）→ `Ph4`（资产提取 + `web/catalog.html` 可视校验）→ `Ph5`（数据结构测绘）→ `Ph5.5`（可选 8 模块脚本化模拟器）→ `Ph6`（活体模拟器对比）→ `Ph7`（零构建工具 Web 移植）八阶段蓝图。
  - `re_loop_template.sh`（163 行）：用户手动运行的无人值守 Ralph-style 循环驱动脚本，按 `REVERSE.md` 未勾选任务逐轮调用 `claude -p`、流式日志记录并自动 `git commit`。
  - `reverse_template.md`（82 行）与 `dead_ends_template.md`（13 行）：活知识文档与死胡同生命周期模板。
  - `install.sh`（23 行）：将本仓库复制到 `~/.claude/skills/re`。

## 核心实现源码级剖析（附文件路径与行号）

1. **Skill 启动时的实时上下文注入与双分支调度**（`SKILL.md#L7-L29`）：
   - Frontmatter 通过 `allowed-tools` 严格把执行权限收敛到 `Read/Edit/Write/Glob/Grep` 与只读/受限 `Bash(python3 tools/*)`、`git` 命令（`#L7`）。
   - 利用 Claude Code Skill 的 `!` 实时命令展开，在每次唤醒时自动把 `REVERSE.md` 前 10 条未完成 `- [ ]` 任务、`dead_ends.md` 前 50 行与 `re_loop_sessions/` 最近 5 个会话名注入上下文（`#L11-L14`）。
   - 根据 `$ARGUMENTS` 自动分流：传二进制路径时执行脚手架初始化（生成 `REVERSE.md` / `labels.csv` / `dead_ends.md` / `tools/` / `re_loop.sh` 并做 Ph1 识别）；无参时直接接续上轮状态（读 `CLAUDE.md`、扫最近 3 份会话日志、读 `dead_ends.md`、挑顶部未完成任务，`#L18-L29`）。

2. **“即查即写”纪律、10 步卡死熔断与 8 条实战陷阱表**（`SKILL.md#L30-L85`、`dead_ends_template.md#L1-L13`）：
   - **增量落盘防上下文丢失**：在 RE Investigation 任务中强规定“每执行 2–3 次工具调用就必须立刻把结论写入 `REVERSE.md` 并把新地址追加到 `labels.csv`，绝不攒到最后统一写”（`SKILL.md#L32-L37`）。
   - **Stuck Rule 熔断机制**（`SKILL.md#L59-L66`）：单个任务连续 **10 次工具调用无进展** 时强制止损——向 `dead_ends.md` 按固定结构（`Tried / Failed because / Better approach / Session`）登记失败经验（`dead_ends_template.md#L9-L13`），把原任务拆为 2–3 个更小 `[ ]` 子任务并把父任务标 `[x] "Split into sub-tasks"`；若同一任务跨 **3 个以上会话** 仍无进展则强制升级为重新思考任务拆解。`dead_ends.md` 自身还定义了 `Active → Resolved → 20+ 会话后删除` 的防膨胀生命周期（`dead_ends_template.md#L5`）。
   - **自研工具与共享符号表**：禁用 `python3 -c` 内联脚本与第三方反汇编器，要求所有分析脚本落在 `tools/` 且自动读取统一 `labels.csv`（支持 Flat `0x25DE9`、Banked `0,C070`、DOS `DS:0xCEAC` 三种寻址规范，`SKILL.md#L52-L56,81-L84`），并沉淀 8 条真实踩坑教训（如 MZ 重定位表破坏字节搜索、必须先解压再反汇编、Tile 索引不等于 VRAM 地址、Game Boy WRAM 20 列步幅陷阱等，`#L68-L78`）。

3. **八阶段工程路线与可选脚本化微型模拟器（Ph5.5）**（`phases.md#L7-L217`）：
   - 在传统静态逆向（Ph1–Ph5）与 Web 移植（Ph7）之间，插入两个极具工程含金量的验证支点：① **Ph4 `web/catalog.html`**——用纯 HTML+JS 零构建资产浏览器将解出的精灵/瓦片/调色板/字体/音效以 4x 像素可视化渲染，既当模拟器肉眼核验基准，又当 Web 移植活参考（`phases.md#L77-L103`）；② **Ph5.5 `tools/emu/` 脚本化模拟器**——当静态分析无法解决物理公式/AI 逻辑/运行时计算歧义时，直接复用 Ph3 的 `instruction_set.py` 搭建 8 模块微型模拟器（`memory/cpu/loader/execute/interrupts/ports/state/__main__`），支持地址 Hook、状态快照存取、按键序列注入 `--keys STEP:SCANCODE:ASCII`、截屏与 `--compare` 导出 CSV 与 Web 端逐帧轨迹比对（`phases.md#L131-L167`）。
   - Ph7 完成门槛强制要求存在 `docs/architecture_exe.md` 与 `docs/architecture_web.md` 两份架构对照文档，并经过 5 项跨阶段验证 Checkpoints（含 3+ 函数跟踪对照、5+ 精灵肉眼比对与 3+ 游戏状态像素比对，`SKILL.md#L45-L48,180-L188`、`phases.md#L196-L217`）。

4. **无人值守外环驱动脚本 `re_loop_template.sh`**（`re_loop_template.sh#L6-L163`）：
   - 仅将项目差异隔离在顶部配置块（`GAME`/`BINARY`/`MAX_TURNS=150`/`ALLOWED_TOOLS` 含 `analyze_*`/`audit_*`/`check_*`/`dump_*` 通配白名单，`#L6-L34`）。
   - 主循环每次检查 `REVERSE.md` 中 `^- \[ \]` 剩余数量，以 `claude -p --output-format stream-json --max-turns "$MAX_TURNS" --allowedTools "$ALLOWED_TOOLS"` 启动全新隔离会话，用 `jq --unbuffered` 实时渲染精简工具调用日志并 `tee` 保存到 `re_loop_sessions/<ts>_session_NNN.txt`（`#L55-L147`）。
   - 每轮结束后通过 `git diff REVERSE.md | grep '^+- \[x\]'` 自动提取刚勾掉的任务标题作为 commit message 提交代码；若工作树无改动则自动跳过提交并重试同一任务（`#L149-L159`），同时带 `INT`/`TERM` 信号清理防止僵尸子进程（`#L36-L41`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **把“防卡死”与“防失忆”制度化**：10 步无进展即写入 `dead_ends.md` 并强制拆子任务、每 2–3 次工具调用即落盘 `REVERSE.md`，再加上 `dead_ends.md` 20 会话老化清理机制，极其适配长程多会话自主代理。
  - **自建轻量工具 + 共享 `labels.csv` 产生复利**：每次会话标注的新函数名会自动增强后续所有会话的反汇编可读性，且因为脚本全是 `tools/*.py`，后续搭 Ph5.5 微型模拟器可直接复用 `instruction_set.py`。
  - **人类在环的优雅边界**：`re_loop.sh` 明确设计为“由用户从终端启动、绝不由 Agent 递归调用”（`SKILL.md#L174-L176`），配合 `git commit` 形成可回滚、可审计的逐任务快照链。
- **局限、隐含假设与潜在坑点**：
  - **禁用 Ghidra/radare2 的适用边界很窄**：让 LLM 手写 `instruction_set.py` 与反汇编器对 6502/Z80/8086/68000 等复古 ISA 十分优雅，但面对现代巨型 x86-64/ARM64 C++/Swift/Rust 优化二进制（复杂 ABI、SIMD、几十万函数）时手写反汇编器完全不现实。
  - **高度绑定 Claude Code 运行时**：依赖 Claude Code 特有的 `!` 动态前处理指令、`--allowedTools` 细粒度模式匹配与 `claude -p --output-format stream-json` 事件流结构（`SKILL.md#L12-L14`、`re_loop_template.sh#L118-L146`）。
  - **依赖模型自觉遵守验证门禁**：不像 `morluto/rea` 或 `2akouwu/reverify` 有硬 Schema 与程序化证据验真，`REVERSE.md` 中的 `(VERIFIED)` 标记与 `[x]` 勾选仍依赖 Agent 自律与人工抽查 `git log` / `catalog.html`。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - **`dead_ends.md`（10 步熔断 + 生命周期老化）+ 增量落盘活文档 + `re_loop.sh` 逐任务自动提交** 三件套与具体逆向领域完全正交，可直接迁移到任何跨会话长程自主工程任务（如大型遗留系统迁移、编译器移植、跨模块重构）。
  - **Ph4 `catalog.html` 可视化资产核验台 + Ph5.5 轨迹导出 `--compare`** 是“重建类工程”极佳的中间验收范式——先做只读可视检查器锁定数据源正确性，再写业务逻辑实现。
