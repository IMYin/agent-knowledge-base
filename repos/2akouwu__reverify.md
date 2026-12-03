---
title: "2akouwu/reverify"
date: 2026-11-30
repo: "2akouwu/reverify"
commit: "f32ea84"
tags:
  - reverse-engineering
  - anti-hallucination
  - claim-verification
  - context-rollover
  - mcp-server
  - z3-smt
summary: "零依赖核心 Python 逆向断言验证引擎与 MCP Server（v0.11.0，MIT）：贯彻“模型提假设、确定性工具当裁判”，以 21 类断言 + CORE/FActScore 反刷分权重 + Unicorn/Z3/angr 分级证据账本 + 跨 Claude/Codex/Gemini/OpenCode 的无摘要上下文轮换（Rollover）彻底消除逆向幻觉与压缩失真。"
domain: "agent"
verdict: "确定性工具裁决断言，账本+无损轮换抗幻觉"
summary_en: "Zero-dep Python MCP/CLI claim verifier with CORE anti-gaming weights, Unicorn/Z3/angr tiers, SHA-256 ledger, and summary-free context rollover."
visibility: "public"
---

# 2akouwu/reverify

> 仓库地址：https://github.com/2akouwu/reverify · 审计版本：`2akouwu/reverify@f32ea84` · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：面向二进制逆向工程与高可靠 Agent 工作流的确定性断言验证器（Claim Verifier）、持久化事实账本与跨 CLI 无损上下文轮换控制器（Python 包 `reverify` v`0.11.0`，MIT 许可，`pyproject.toml#L5-L45`），同时提供 CLI（`reverify`）与零配置标准 stdio MCP Server（`reverify-mcp`）。
- **相比常规做法解决的关键痛点**：
  1. **逆向中的 LLM 自信编造与“刷分式验证”**：大模型极易对偏移量、指令序列或寄存器结果“靠先验脑补”，即使接入工具也常通过断言显而易见的 `MZ` 魔数或复读工具上一轮输出刷出 100% 通过率。Reverify 将所有结论收敛为结构化 `Claim`，由确定性工具裁决五态结果，并用信息量权重（anti-gaming）把琐碎/重复/复读断言权重清零。
  2. **长任务上下文压缩（Compaction）的幻觉滚雪球**：主流编码 Agent 在上下文满时让模型总结对话历史，导致模型早期的错误猜测被当成“既定事实”带入下一轮，且把“已经证伪的死路”丢掉。Reverify 用磁盘账本 + 严格无摘要的 **Rollover 状态机**，让新会话只继承工具裁决过的 `ESTABLISHED` 与 `KNOWN FALSE`。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python `>=3.8`，核心运行时**零第三方依赖**（纯标准库实现 PE/ELF/Mach-O 基础解析、反汇编、MCP stdio、账本、Rollover 与边界审计，`pyproject.toml#L10,26`）；可选渐进增强后端：`capstone`（完整反汇编）、`unicorn`（真实 CPU 模拟）、`lief`（完整二进制解析）、`z3-solver`（SMT 位向量等价证明）、`angr`（CFGFast 语义控制流/交叉引用，`pyproject.toml#L28-L35`）。
- **关键目录树与职责划分**：
  - `reverify/verifier.py`（1,264 行）：21 种断言核验、5 态裁决、`depends_on` 连锁作废、CORE 风格反刷分信息量加权与可复现 `receipt`。
  - `reverify/behavior.py`（361 行）：Unicorn 沙箱输入采样行为等价检验（`behavioral_equiv`）与 Z3 位向量全输入等价形式化证明（`prove_expr_equiv`）。
  - `reverify/semantic.py`（323 行）：基于 `angr.CFGFast` 的引擎无关 `SemanticView`（函数边界、调用图、xrefs、可达性），诚实降级为 `DERIVED` 证据层。
  - `reverify/ledger.py`（627 行）：按二进制 SHA-256 落盘的原子事实账本（`.reverify/ledger/<sha24>.json`），含 5 级强度与证明置顶分页视图。
  - `reverify/rollover.py`（556 行）与 `reverify/rollover_harness.py`（2,247 行）+ `reverify/plugins/opencode/reverify-rollover.js`：跨 `claude` / `codex` / `gemini` / `opencode` 四大宿主的无摘要上下文轮换状态机与钩子适配器。
  - `reverify/mcp_server.py`（444 行）：面向 IDE/CLI Agent 的 JSON-RPC 2.0 stdio MCP 服务。
  - `reverify/boundary_auditor.py`（470 行）：路径穿越/保留设备名/ADS、SSRF/DNS Rebinding/云元数据 IP、状态快照与密钥边界安全审计器。
  - `benchmarks/`：幻觉探针（`hallucination_probes.py`）、重建验证矩阵（`verifier_matrix.py`）与跨平台 CI 基准数据。

## 核心实现源码级剖析（附文件路径与行号）

1. **五态裁决引擎与 CORE 反刷分信息量加权**（`reverify/verifier.py#L69-L188,1065-1236`）：
   - `Verifier.SUPPORTED` 定义 **21 种**结构化断言（`#L165-L188`）：字节/整数读取（`bytes_at`, `u16/u32/u64_at`）、AOB 模式与字符串（`pattern_present`, `string_present`）、反汇编（`instructions`）、模拟与重建等价（`emulate_result`, `behavior_equiv`, `prove_equiv`, `exebench`, `functions_equiv`）、Protobuf 解码（`protobuf_field`）、结构段/导入导出及 `angr` 语义层（`function_at`, `calls`, `references`, `reachable_from_entry`）。偏移量统一支持 `file`/`rva`/`va` 三空间自动换算并在证据中三空间回显（`#L88-L90`）。
   - 每条断言产出 `VERIFIED` / `REFUTED` / `INCONCLUSIVE` / `OBSERVED` / `INVALIDATED`（当 `depends_on` 上游断言被 `REFUTED` 时自动级联作废，`#L69-L73,93-95`）。
   - **反刷分权重（`base_weight` 与 `summarize`）**（`#L1065-L1236`）：借鉴 CORE/FActScore 思路，若断言可从初始 `facts` 表直接推出（`derivable_from_facts`，如前 32 字节、已给出的字符串/段名/导入，`#L1065-L1109`）、属于自指内联数据（`self_referential`）、重复、复读工具上轮输出（`echoed`）或账本已有（`known`），权重强制置 `0.0`（`#L1124-L1125,1201-1202`）。内容类断言按 **稀有度 `(1/occ)^0.5` × 归一化香农熵 `entropy_norm^0.5`** 打分，自动压低零填充与高频序言的分数（`#L1127-L1138`）；最终必须同时满足 `trustworthy`（零反驳/零未决/零作废）与 `informative`（总信息量 `>= min_information`）才判定 `grounded = True`（`#L1214-L1233`）。

2. **行为等价实测（Unicorn）与 Z3 形式化证明分层**（`reverify/behavior.py#L49-L76,114-180,204-271,331-361`、`reverify/semantic.py#L14-L21,78-L165`）：
   - `behavioral_equiv`（`behavior.py#L204-L271`）先通过确定性 LCG + 边界值生成输入集（`gen_inputs`，`#L184-L199`），再在 Unicorn 中分别以对应 ABI 寄存器（支持 `x86_64` SysV/MS、`x86` cdecl/MS，并强校验 `arch` 与 `bits` 位宽一致防止静默丢参，`#L81-L151`）运行原函数与候选代码或受限 AST 算术表达式（`eval_expr`，禁止函数调用/属性访问，`#L49-L76`）。一旦输出不一致即返回带精确反例输入的 `refuted`；全部通过时也诚实标注 `"tested, not proven"`（`#L255-L271`）。
   - `prove_expr_equiv`（`behavior.py#L331-L361`）将受限整数表达式编译为 Z3 `BitVec` 公式（含无符号逻辑右移 `z3.LShR`）求解 `fa != fb`：`unsat` 为全输入 `proven`（适用于 MBA 混淆化简证明），`sat` 则直接从 Z3 model 提取精确反例输入（`#L352-L361`）。
   - 语义控制流层 `SemanticView`（`semantic.py#L78-L165`）明确将 `angr.CFGFast` 启发式恢复的函数/调用边标记为次一级的 `DERIVED` 证据层，无 `angr` 时仅承认入口点与导出符号，其余一律答 `INCONCLUSIVE` 绝不猜测（`#L14-L21`）。

3. **分级置顶的持久化事实账本与负面记忆**（`reverify/ledger.py#L50-L76,227-L242,276-L376,408-L513`）：
   - 按目标二进制 SHA-256 前 24 位落盘至 `.reverify/ledger/<sha24>.json`，采用同目录 `mkstemp` + `os.replace` 原子写入，损坏文件自动改名 `.corrupt.json` 不崩循环（`#L284-L376`）。
   - **只入账工具裁决结果，刻意丢弃模型自由文本 `note`**（`#L30,420-421`）；按 5 级证据强度 `PROVEN(3) > TESTED(2) > VERIFIED(1) = DERIVED(1) > OBSERVED(0)` 分级，`established(max_facts)` 构造上下文投影时将 `rank >= 2`（`PROVEN`/`TESTED`）**永久置顶永不换出**（`#L55-L59,492-L506`）。同时持久化 `refuted` 列表作为 **负面记忆（`KNOWN FALSE`）**，防止新上下文重复提出已被证伪的错误先验（`#L17-L18,466-L483,508-L512`）。

4. **无摘要上下文轮换（Rollover）与四宿主原生钩子**（`reverify/rollover.py#L51-L135,372-L527`、`reverify/rollover_harness.py#L11-L62`、`reverify/plugins/opencode/reverify-rollover.js#L12-L120`）：
   - `RolloverController.run`（`rollover.py#L419-L527`）在三种信号下触发新建干净会话：① 模型主动输出 `{"rollover": true}`；② 估算 Token 触达 `session_tokens`；③ **漂移检测（`drift`）**——最近 `drift_window` 轮内“重复/琐碎/已知”断言占比达到 `drift_ratio` 时强制换新上下文（`#L487-L502`）。新会话开场白由工具组装：事实表 + 账本 `ESTABLISHED` + `KNOWN FALSE` + 显式打标 `UNVERIFIED` 的模型 `Checkpoint` 交接单（`#L119-L135,372-L394`）。
   - `rollover_harness.py` 将这一契约下沉为 **“Guard（停步拦截要求写交接）→ Receipt（fail-closed 校验交接改写并记入 transcript SHA-256 与用户原始首/末消息原文）→ Fresh Session”** 三步协议，适配 `claude`（Stop/SessionStart hooks）、`codex`（hooks.json + rollout JSONL）、`gemini`（AfterAgent deny + `clearContext`）与 `opencode`（`reverify-rollover.js` 监听 `session.idle` 并在 TUI/Headless 下自动创建继任会话并继承原模型 ID，`reverify-rollover.js#L70-L120`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **把“无损抗失真”从摘要工程转成账本工程**：明确切分“工具裁决过的硬状态（Ledger）”与“模型主观交接（Unverified Checkpoint）”，用文件状态替代 LLM 对话摘要，且保留 `KNOWN FALSE` 负记忆，避免长任务越压缩越失忆。
  - **可量化的反刷分与防漂移机制**：用内容稀有度 × 香农熵惩罚“水断言”，并用最近窗口内的重述率自动触发上下文漂移轮换，直击多轮 Agent 陷入原地打转的痛点。
  - **MCP 工具极度克制且聚焦**：`mcp_server.py` 仅暴露约 10 个核心工具（`re_auto_triage`, `re_parse`, `re_disasm`, `re_pattern_scan`, `re_verify_claim`, `re_semantic`, `re_checkpoint`, `re_ledger` 等），兼顾低 Schema 开销与强确定性裁决。
- **局限、隐含假设与潜在坑点**：
  - **执行与证明边界局限于纯计算函数**：`behavioral_equiv` 仅支持无外部调用、无未建模内存依赖的 x86/x86_64 独立函数片段（Unicorn 仅映射固定 3 段内存，遇到系统调用/外部跳转即返回 `INCONCLUSIVE`，`behavior.py#L17-L20,159-L179`）；`prove_expr_equiv` 仅覆盖受限整数位运算子集，不支持浮点、内存与控制流分支。
  - **跨宿主 Rollover 钩子依赖宿主内部事件与文件格式**：如 `reverify-rollover.js` 需针对 OpenCode TUI 与 Headless 差异做 3 秒轮询兜底与两轮 `pass` 重入保护（`reverify-rollover.js#L74-L90,113-L119`），宿主版本升级可能带来适配维护成本。
  - **定位为“底层二进制断言裁判”而非全栈应用逆向套件**：不内置 Electron/ASAR、Android APK、浏览器抓包或 Ghidra/Hopper 交互式反编译桥接，更适合与 REA 或原生 CLI 工具组合使用。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - **“Verifier-as-Judge + 负面记忆账本 + 无摘要 Rollover”** 架构完全不限于逆向工程：在复杂代码重构、长程 Debug 或自动化科研 Agent 中，均可将“测试通过断言（`TESTED`）/ 静态证明（`PROVEN`）/ 已证伪假设（`KNOWN FALSE`）”写入原子账本，在 Token 触顶或重复动作漂移时直接开新会话注入账本，彻底告别易漂移的对话摘要。
  - `reverify/boundary_auditor.py` 的纯标准库路径规范化（拦截 Windows 保留设备名/NT 命名空间/NTFS ADS）与 SSRF 数值 IP（十进制/八进制/十六进制）+ DNS Rebinding 防护可直接抽作通用安全护栏模块。
