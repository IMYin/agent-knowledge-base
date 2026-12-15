---
title: "Agent 逆向工程证据工作区、反自判核验循环与两级反编译工程指南"
date: 2026-12-16
tags:
  - guide
  - reverse-engineering
  - evidence-workspace
  - anti-self-grading
  - reverify
  - mcp-routing
  - decompiler
summary: "破除「1M 上下文无分块直读整包」迷思：用 4+1 热冷工具分层与零 MCP 单轮聚合把目录税直降 60%，用 9 文件磁盘证据区与 10 步 dead_ends 熔断杜绝原地撞墙，用 reverify 外部裁判（CORE 复读权重归 0.0、Unicorn/Z3 铁证、无摘要硬账本换窗）消灭自判假绿，并配检验器变异自测与 ASC→jadx 两级反编译。"
---

# Agent 逆向工程证据工作区、反自判核验循环与两级反编译工程指南

把整个闭源二进制、Electron ASAR 或 300MB Android APK 直接塞给大上下文模型做逆向，通常会同时撞上四重工程失效：

1. **工具目录税先挤爆上下文**：未裁剪的重型逆向 MCP（实测 `207` 个工具 Schema 达 `3.35 MB` / `+369K Token`）在开工前就吞掉大半窗口，并放大目标字符串带来的 Prompt 注入风险。
2. **对话压缩把猜测洗白成“事实”**：长会话满窗时依赖 LLM 总结历史，会丢弃已证伪的死胡同并把早期假设洗成既定事实。
3. **无外部裁判导致 100% 自判假绿**：模型只需断言 `MZ` 魔数或复读上轮工具输出，即可在无确定性裁决的情况下刷出满分假通过。
4. **裸跑重型反编译器冷启动崩溃**：`jadx --single-class` 仍须全包 `load()` 占用数 GB 堆内存，高频初筛极慢。

本指南沉淀 4 招经源码核验的防翻车架构，将逆向流程锁死在可复现、带哈希锚点的铁证上。

---

## 一、工具分层路由：`4+1` 热冷发现 + 零 MCP 单轮聚合（词元直降 60%）

在加载任何逆向 MCP 之前，先按任务复杂度在两条正交路径中二选一：

| 路由 | 代表实现 | 上下文成本 | 适用场景 |
|---|---|---|---|
| **零 MCP CLI 单轮聚合** | [`aicodeking/leanrea`](../repos/aicodeking__leanrea.md) (`09ba4aa`) | 66 行 / `+3.1K` Token（较全量 MCP 词元 `-60%`、轮次 `-56%`、耗时 `-38%`） | 标准 POSIX/本地 CLI 即可覆盖的快速侦察与单轮 Shell 聚合探测（APFS `cp -c` 副本 + `rg -uu` 200 字符窗） |
| **`hot-cold` 4+1 证据账本 MCP** | [`morluto/rea`](../repos/morluto__rea.md) (`cb7627e`) | 仅常驻 **4 个热工具 + `discover_tools`**（271 个冷工具休眠零常驻税） | 长程强审计、接入 Ghidra/IDA 受管会话、需要 `ev_<sha256>` 内容寻址与 `parent_evidence_id` 摘要优先分页 |

---

## 二、9 文件磁盘证据区 + 10 步 `dead_ends.md` 熔断

基于 [`vgrichina/re-skill`](../repos/vgrichina__re-skill.md) (`64c3bff`)，建立独立于对话窗口的磁盘外部大脑：

1. **5 行范围契约 + 9 路径隔离**：先写 `Target / Question / Output / Evidence / Done when`，再建立 `target.md`、`evidence/`（只读副本）、`findings.md`、`unknowns.md`、`dead_ends.md`、`spec.md`、`build/`、`tests/`、`review.md`。目标内容一律视为不可信数据，`Observed` 结论必须附文件偏移或日志锚点。
2. **每 2–3 步即时落盘**：绝不把发现攒到会话末尾；每执行 2–3 次工具调用立即写入 `findings.md` 与符号表。
3. **10 步卡死熔断（Stuck Rule）**：单任务连续 10 次工具调用无实质进展立即止损，按 `Tried / Failed because / Better approach / Session` 写入 `dead_ends.md`，并将父任务拆为 2–3 个窄子任务；跨 3 会话仍无进展则重做架构拆解。

---

## 三、外部确定性裁判（`reverify`）与无摘要硬账本换窗

基于 [`2akouwu/reverify`](../repos/2akouwu__reverify.md) (`f32ea84`)，把所有二进制断言从模型自判剥离至外部确定性引擎：

1. **CORE 反水断言加权**：
   - 可由初始事实推导（`derivable_from_facts`）、自指、重复、复读上轮输出（`echoed`）或账本已知的断言，权重一律归 **`0.0`**。
   - 仅稀有度 × 香农熵达标且零反驳/未决/作废的断言才判 `grounded`。
2. **三层验证阶梯**：
   - `DERIVED(1)`：`angr.CFGFast` 启发式控制流；
   - `TESTED(2)`：Unicorn 沙箱输入采样（强校验 `arch`/`bits` ABI，明确标明 `"tested, not proven"`）；
   - `PROVEN(3)`：Z3 `BitVec`（区分 `z3.LShR` 逻辑右移）求解 `fa != fb` 得 `unsat` 才升格铁证，`sat` 直接回吐反例输入。
3. **无摘要 Rollover（Guard → Receipt → Fresh Session）**：
   - 按目标二进制 SHA-256 落盘 `.reverify/ledger/<sha24>.json`，**只入账工具裁决、丢弃模型自由摘要 `note`**。
   - 满窗或漂移超阈值时，直接开新会话冷启动，将 `PROVEN/TESTED` 永久置顶、将证伪记录作为 **`KNOWN FALSE` 负面记忆**注入，彻底阻止重复撞墙。

---

## 四、检验器变异自测 + Android `ASC → jadx` 两级反编译

1. **检验器变异自测（Test the Checker）**：
   - 保留未参与推导的留出（hold-out）样本；宣布绿灯前，**故意改坏一个临时副本去跑校验脚本**——若校验仍报 `PASS` 则说明测试造假，必须补强断言后再写入 `review.md`。
2. **Android 300MB+ APK 两级反编译**：
   - **百毫秒初筛（[`MG1937/ASC`](../repos/MG1937__ASC.md) `@7f25520`）**：`mmap` 跳扫 ZIP 中央目录 + 前缀截断解压（跳过 `code_item` 字节码区）+ MUTF-8 原始字节二分寻类，在零磁盘缓存、百 MB 内存内全局定位目标类。
   - **定点精修（[`skylot/jadx`](../repos/skylot__jadx.md) `@32290b9`）**：仅对初筛锁定的少量关键/混淆类调用 `jadx -r --single-class <cls>`（跳过资源省内存）；遇 `Region` 失败显式传 `-m simple`。

---

## 关联模式与源码剖析

- **跨仓工程模式**：[Agent 逆向工程证据工作区、反自判核验循环与反编译器/目录治理模式](../patterns/agentic-reverse-engineering-evidence-workspace-and-reverify-loop.md)
- **核心开源仓库剖析**：
  - [`morluto/rea`](../repos/morluto__rea.md)（`cb7627e`）
  - [`aicodeking/leanrea`](../repos/aicodeking__leanrea.md)（`09ba4aa`）
  - [`2akouwu/reverify`](../repos/2akouwu__reverify.md)（`f32ea84`）
  - [`vgrichina/re-skill`](../repos/vgrichina__re-skill.md)（`64c3bff`）
  - [`MG1937/ASC`](../repos/MG1937__ASC.md)（`7f25520`）
  - [`skylot/jadx`](../repos/skylot__jadx.md)（`32290b9`）
