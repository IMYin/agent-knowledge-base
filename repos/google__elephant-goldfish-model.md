---
title: "google/elephant-goldfish-model"
date: 2026-11-28
repo: "google/elephant-goldfish-model"
commit: "4693375"
tags:
  - elephant-goldfish-model
  - context-isolation
  - spec-driven-development
  - multi-agent-review
  - cross-harness-plugin
  - drift-detection
summary: "Google 官方 Apache-2.0 规范驱动开发与对抗审查插件（EGM）：将“长记忆大象（Elephant：主会话探索、写设计、修缺陷）+ 失忆金鱼（Goldfish：隔离新上下文、零会话历史的只读子代理审查）”工程化落地为 8 个技能、10 个 Persona、5 套文档标准与跨 7+ 宿主的适配器（含 OpenCode 细粒度权限与 SHA-256 安装器、Claude omitClaudeMd: true、Codex fork_context: false/fork_turns: none 及原生 Trace 隔离探针）。"
domain: "agent"
verdict: "长记忆开发配失忆金鱼只读盲审，跨 7 宿主落定上下文隔离"
summary_en: "Google's Elephant-Goldfish plugin separating stateful builder context from zero-history read-only reviewers across 7+ hosts via trace probes."
visibility: "public"
---

# google/elephant-goldfish-model

> 仓库地址：https://github.com/google/elephant-goldfish-model · 审计版本：`google/elephant-goldfish-model@4693375` · 审计日期：2026-11-28

## 定位与解决的真问题

- **核心定位与目标用户**：Google 开源的多宿主 AI 编程工作流插件（[egm.dev](https://egm.dev)，Apache-2.0 许可，源自 Dave Rensin《Elephants, Goldfish, and the New Golden Age of Software Engineering》，`README.md#L1-L19`, `#L147`, `#L160`），面向希望先沉淀经多维盲审的软件设计文档（`docs/designs/`）再由 Agent 写代码的工程师与团队。
- **相比常规做法解决的关键痛点**：
  1. **消除单线程“幻觉级联与自我验证偏见”**：同一个 LLM 会话里“访谈需求 → 写设计 → 自己审自己 → 直接写代码”会积累未经验证的假设并互相背书（`docs/designs/architecture.md#L25-L31`）。EGM 强制将**持有全部上下文的 Elephant（主会话）**与**完全不接收对话历史的 Goldfish（隔离只读子代理）**分离，且无子代理工具时直接中止审查，拒绝降级为同上下文自审（`resources/execution_instructions.md#L30-L46`）。
  2. **治理“直接扑向代码（Weeds Syndrome）”、“聊天窗刷屏疲劳”与“文档腐烂”**：通过强制把草案/报告写入工作区或侧边栏 Artifact、明确划分 `FeatureRange` vs `DetailedRange` 语义边界、`egm-bootstrap` 递归补齐代码库 `Interface/Invariants/Side Effects` 契约，以及 `egm-drift-report` 周期核对文档与源码差异，建立可入库演进的“活规范（Living Specifications）”（`docs/designs/architecture.md#L32-L57`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 Markdown 技能与 Persona 提示词为主体 + **Python 3**（`scripts/pack_plugin.py`、`scripts/prepare_release.py`、`adapters/opencode/install.py` 与完整 `pytest` 单元/集成探针测试套件）+ **Node.js `node:test`**（`.cjs` 测试 GitHub Actions PR 作用域与分诊脚本）+ **Astro** 官网（`site/`）。
- **关键目录树与职责划分**（`google/elephant-goldfish-model@4693375`）：
  - `skills/`（**8 个顶层技能**，全部声明 `disable-model-invocation: true` 防止模型误自动触发）：`egm-brainstorm`、`egm-draft`、`egm-review`、`egm-review-loop`、`egm-resolve`、`egm-bootstrap`、`egm-lite`、`egm-drift-report`；每个技能配 `TEST.md`、`test_scenarios.yaml`、`agents/openai.yaml`、`assets/icon.svg`。
  - `agents/`（**10 个共享 Persona**）：`design_critic.md`（`egm-design`）、`comprehension.md`（`egm-comprehension`）、`structural.md`、`style.md`、`implementation_readiness.md`、`codebase_details.md`、`zoom_out.md`、`inventive_catalyst.md`、`synthesizer.md`（中层并行扇出汇总器）、`bootstrap_orchestrator.md`。
  - `resources/`：`execution_instructions.md`（跨技能共享规则、插件根路径解析、只写草稿禁令）+ `document_standards/`（5 份评分标准：`feature-spec`、`implementation-readiness`、`zoom-out`、`heilmeier`、`re-implementation`）。
  - 跨宿主适配与打包层：`plugin.json`（Antigravity/便携标准，刻意省略 `$schema` 以兼容 `omp`，`docs/harnesses.md#L54-L57`）、`.claude-plugin/`（含 10 个设 `omitClaudeMd: true` 与 `tools: [Read, Grep, Glob]` 的只读子代理适配壳）、`.codex-plugin/` + `.agents/plugins/`、`.cursor-plugin/`、`.windsurf/`、`com.github.copilot/`、`adapters/opencode/install.py`、`scripts/pack_plugin.py`。
  - `tests/`：`tests/unit/`（18 个测试模块覆盖 Frontmatter、链接、加载预算、Claude/Codex/Cursor/Copilot/OpenCode/Windsurf 适配器与打包一致性）+ `tests/integration/`（真实 CLI Trace 隔离验证探针）。

## 核心实现源码级剖析（附文件路径与行号）

1. **“大象设计 × 金鱼审查”的核心隔离与编排机制**（`docs/designs/architecture.md#L86-L186`、`skills/egm-review/SKILL.md#L33-L101`、`skills/egm-review-loop/SKILL.md#L103-L188`）：
   - **五阶段串行流水线 × 阶段内并发金鱼（`egm-review`）**：
     - **Step 1–3 前置解析**：自动收集 `TargetFile` 内链且经 `realpath` 校验仍在工作区内的局部文件为 `GoldfishContext`（外链/URL 需人工确认并先落盘 HTML 副本，因部分子代理不能联网 `#L37-L42`）；随后扫描 `## Detailed Implementation Plan`（及同义词）将文档在行号 `L` 切分为 **`FeatureRange = 1..(L-1)`**（架构与方案）与 **`DetailedRange = L..End`**（逐文件改动清单，`#L55-L61`）。
     - **Stage 5（初轮 Zoom Out）**：并发运行 `egm-zoom-out` + `egm-inventive-catalyst` 审视 YAGNI 与是否可复用现有代码。
     - **Stage 6（Comprehension 盲审，关键隔离机制）**：**直接**派发 `egm-comprehension`（故意绕过 `egm-synthesizer` 以防丢弃逐字复述段落），且**故意不传 `GoldfishContext`、不传任何文档标准**——迫使零上下文“新同事”先用自己的话复述 *What this proposes* 与 *How the existing system works*，再抓未定义术语与隐含前置条件（`egm-review/SKILL.md#L72`、`agents/comprehension.md#L37-L58`）。
     - **Stage 7（Critic 架构审查）**：仅喂 `FeatureRange + GoldfishContext`，通过 `egm-review-loop` 并发调度 `egm-design` + `egm-structural` + `egm-style`（对标 `feature-spec-standard`），若非 `uninterrupted` 模式则触发 `egm-resolve`。
     - **Stage 8（中间 Zoom Out）**：携带 `zoom_out_report.md` 重审前两轮新增设计是否过度膨胀（`#L74`）。
     - **Stage 9（Implementation Readiness 实装就绪校验）**：仅喂 `DetailedRange + GoldfishContext`，核对真实文件路径、函数签名与单测计划（`#L75`）。
   - **金鱼去重收敛状态机（`egm-review-loop`）**：每轮重新读取目标文件动态定位起止行（防前序修改导致行号漂移 `#L107-L113`）；区分 **Settled findings**（被 `CONTEST` 驳回或用户接受风险的条目标记保留，后续新金鱼再提同问题不重开）与 **Fixed findings**（已修条目若下轮复发则重新打开）；定义 **Converged = 连续 2 轮无新 Blocker/Major**（单轮零缺陷不够，因每次新采样可能抓到不同盲点）、**上限 5 轮**与 **Churn 震荡检测**（`#L157-L181`）。
   - **大象裁决四分法（`egm-resolve`）**：主会话在收到平铺缺陷列表后，禁止仅凭记忆口头反驳，必须分为 `CONTEST`（需引用 Goldfish 可读的文件/符号证据）、`ESCALATE`（依赖文档之外的团队口头规范/习惯，**必须交人裁决而非擅自写进文档**）、`PROPOSE FIX`、`DECLINE`（Nit）；并严禁在未确认前将只为取悦零上下文子代理而冗余的解释强加给人类读者（`skills/egm-resolve/SKILL.md#L54-L82`）。

2. **多宿主上下文隔离的真实工程实现与“泄漏”边界**（`docs/harnesses.md#L88-L170`、`docs/claude.md#L8-L78`、`docs/codex.md#L47-L79`、`adapters/opencode/install.py#L62-L110`）：
   - **Claude Code**：`.claude-plugin/agents/*.md` 作为薄包装层设置 `tools: [Read, Grep, Glob]`、`model: inherit` 与 **`omitClaudeMd: true`**（要求 Claude Code `>=2.1.271` 才视为验证通过的隔离环境），防止子代理读取项目的 `CLAUDE.md`（`.claude-plugin/agents/design_critic.md#L1-L17`、`docs/claude.md#L8-L9`）。同时通过 `tests/integration/test_claude.py#L28-L93` 解析原生 JSONL Trace，验证父会话加密标记未泄入子代理且子代理只执行受限 `Read`。
   - **Codex / Antigravity CLI（重要局限坦白）**：Codex 传 `fork_context: false` / `fork_turns: "none"`、Antigravity 用 `invoke_subagent`，但 `docs/harnesses.md#L152-L159` 与 `docs/codex.md#L74-L79` 明确披露 **Issue #237 实测**：二者仅隔离了**父会话历史轮次**，Codex 0.166.0 仍会注入 `AGENTS.md`，Antigravity CLI 仍会注入 `AGENTS.md`/`GEMINI.md`；而**独立版 Antigravity IDE 因未暴露 `invoke_subagent` 被明确列为不支持**（`docs/harnesses.md#L16, #L32`）。
   - **OpenCode 实验性安装器**：`adapters/opencode/install.py#L62-L130` 构造专属只读权限策略（允许 `read: *` 但显式拒绝 `*.env` / `*.env.*` / `grep` / `mcp:*` 防 `.env` 泄漏，仅放行 bundle 目录 `external_directory`），为主 Agent 设置 `task` 白名单并在安装盘生成 `installation.json` 全量 SHA-256 清单。
   - **防幻觉失败处理（Fail-Closed）**：任何审查者超时、权限被拒或未读目标/标准文件，**严禁当作“零问题通过”**，必须重跑一次后仍失败则记为 `not run` 并使本轮判为非干净轮（`egm-review-loop/SKILL.md#L140-L145, #L170`、`docs/claude.md#L67-L68`）。

3. **长上下文草拟与代码库自举协议（`egm-brainstorm` / `egm-draft` / `egm-bootstrap`）**：
   - **“去奉承 + 一次一问 + Artifact 优先”铁律**：`resources/execution_instructions.md#L48-L128` 禁止向聊天窗倾倒长草稿/报告，禁用 `"great"/"brilliant"/"seamless"/"I apologize"` 等词；在 `egm-draft` 中当架构方案存在多种合理选择时强制抛出无 `(Recommended)`、不排名、最多 3 项的单选门禁让人类架构师拍板（`skills/egm-draft/SKILL.md#L63-L71`），且发现需求与前文矛盾时**禁止同回合写文件**（`execution_instructions.md#L123-L128`）。
   - **Peanuts & Hay 自底向上代码库建档（`egm-bootstrap`）**：用队列 BFS 发现目录，超 15 个子目录弹安全确认门禁；自适应深度分区给最多 5 个并发 Sub-Orchestrator；每个源码目录按 ~1,500 行顶层定义切片派发只读 `goldfish-explorer` 抽取 `{"interface", "invariants", "side_effects"}`，严格自底向上合并为叶子包契约（Peanuts）与父目录蓝图（Hay），并可联动 `egm-drift-report` 做双向幻觉审计（`skills/egm-bootstrap/SKILL.md#L47-L96`）。

4. **确定性打包与多语言测试体系**（`scripts/pack_plugin.py#L12-L133`、`tests/scope_advisory.cjs`）：
   - `scripts/pack_plugin.py` 为 Claude 与 OpenAI（Codex）生成可复现 ZIP（固定时间戳 `1980-01-01`、拒绝符号链接、禁止包含 `hooks`/`mcpServers`、校验全部 manifest 引用文件完备，并用 `hardlink_to` 原子落盘防 Windows 悬空符号链接漏洞 `#L125-L133`）。
   - 配套完善的离线单元测试（Frontmatter、`SKILL.md` 字符/行数加载限额、链接完整性）及 GitHub Actions PR 作用域门禁（超过 100 行且非 Stage 1/2 特征变更自动加 `design-needed` 标签，`tests/scope_advisory.cjs#L13-L221`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **把“上下文分离”从口号做成可验证工程契约**：`FeatureRange`/`DetailedRange` 语义切分、Stage 6 剥离标准与基准上下文并强制“先复述再挑错”、`omitClaudeMd: true` 与原生 Trace 隔离断言（`test_claude.py` / `test_codex.py`），形成一套极其严谨的盲审方法论。
  - **“人类归属权”与“对抗真实性”护栏**：禁止 `(Recommended)` 诱导人类选型、`CONTEST` 必须指明可读证据而非“本来就这么设计”、`not run` 永不伪装成零缺陷。
  - **Artifact-First + 矛盾熔断**：避免多页设计稿淹没主会话上下文，同时强制“发现冲突就停笔先问人”。
- **局限、隐含假设与潜在坑点**：
  - **极重的 Token 成本与交互摩擦**：完整 `/egm-review` 含 5 阶段、每阶段多个并发审查者且 `egm-review-loop` 最多 5 轮（需连续 2 轮无 Blocker/Major 才收敛），小型改动应改用 `egm-lite`；且在未配好只读路径规则的 Claude Code 上，并发子代理会频繁触发资源读取权限弹窗（`docs/claude.md#L57-L103`）。
  - **不能脱离插件目录单拷技能**：因为技能运行时动态读取上两级目录的 `agents/` 与 `resources/document_standards/`，任何只装 `skills/` 的轻量技能管理器都会直接断链（`docs/harnesses.md#L24-L26`）。
  - **指令文件泄漏尚未跨平台完全闭环**：除 Claude Code 2.1.271+ 支持 `omitClaudeMd: true` 外，Codex / Antigravity CLI 仍会把项目 `AGENTS.md` / `GEMINI.md` 注入金鱼上下文（`docs/harnesses.md#L151-L159`），且独立 Antigravity IDE 因无 `invoke_subagent` 暂不可用。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **Goldfish 盲审 + 复述先行（Paraphrase-First）机制**：在任何架构文档/Plan 审查流程中引入“剥离对话历史 + 先让新上下文 Agent 复述方案，再按标准打分”的独立 Gate，可立竿见影抓出主会话的隐含假设。
  2. **Settled / Fixed / Churn 收敛状态机**：把 `egm-review-loop` 的“已决列表防重复争吵 + 已修条目标记复发重开 + 连续两轮干净才收敛”状态机移植到自动化 Code Review / Spec Review 循环中。
  3. **多宿主打包与原生 Trace 隔离探针**：参考 `scripts/pack_plugin.py` 维护单一 `skills/`/`agents/` 源目录并输出多宿主 ZIP，参考 `test_claude.py` / `test_codex.py` 用父会话唯一哨兵字符串自动检测子代理上下文是否真隔离。
