---
title: "morluto/rea"
date: 2026-11-30
repo: "morluto/rea"
commit: "cb7627e"
tags:
  - reverse-engineering
  - evidence-ledger
  - mcp-server
  - progressive-disclosure
  - agent-skills
  - tool-routing
summary: "REA（Reverse Engineer Anything，v6.10.1，MIT）的 TypeScript/MCP 逆向工程基础设施底座：以 SHA-256 内容寻址证据账本（区分 observed/derived/inferred 与 5 级 authority）、修订链追踪残余未知项（ResidualUnknown）、parent_evidence_id 摘要优先分页协议及 hot-cold 275 工具渐进发现机制为核心，直接启发了 rea-video 的取证理念与 VIDEO.md 分层设计。"
domain: "multimodal"
verdict: "SHA-256账本严分观测与推断，热冷工具按需加载"
summary_en: "REA v6.10.1 TypeScript/MCP reverse-engineering core with SHA-256 Evidence ledgers, ResidualUnknown tracking, and 275-tool hot-cold discovery."
visibility: "public"
---

# morluto/rea

> 仓库地址：https://github.com/morluto/rea · 审计版本：`morluto/rea@cb7627e`（基线 `7025845`） · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：面向编码 Agent（Claude Code、Codex、Cursor 等）的通用软件与运行时逆向工程 MCP Server 与 CLI 工具集（npm 包 `rea-agents` v`6.10.1`，MIT 许可，`package.json#L2-L6`、`LICENSE#L1-L21`），覆盖原生二进制（Ghidra / Hopper / IDA / Cutter / LLDB / GDB）、Electron / JavaScript 包、.NET、Android、固件、浏览器/网络抓包与重建验证。
- **相比常规做法解决的关键痛点**：
  1. **逆向结论幻觉与来源混淆**：普通 Agent 常把反编译推测、历史知识与直接观测的字节/执行结果混为一谈，且不记录“尚未查明的部分”。REA 用强 Schema 把每条工具输出固化为不可变 `Evidence`（区分 `confidence` 与 `authority`），并用 `ResidualUnknown` 状态机强制挂起未验证假设。
  2. **200+ 工具目录与百万级分析结果挤爆上下文**：直接向 MCP 客户端暴露 275 个复杂 Schema 或内联返回巨型反编译/清单 JSON 会瞬间耗尽上下文窗口并触发传输缓冲溢出。REA 用 `hot-cold` 按需工具加载、`tools/list` 字节游标分页，以及 **`detail: "summary"` + `parent_evidence_id` 摘要优先滞留分页**彻底控住 Token 与内存预算。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Node.js（`^22.23.4 || ^24.22.1 || >=26.12.1`）、TypeScript、Zod（强运行时 Schema 与 JSON Schema 投影）、`@modelcontextprotocol/server`、Turborepo、Vitest、Stryker（变异测试）；跨语言桥接脚本涵盖 Python / Java / Swift（`package.json#L46-L122`）。
- **关键目录树与职责划分**：
  - `src/domain/`：`evidence.ts`（918 行核心证据结构）、`residualUnknown.ts`（402 行未知项状态机）、`evidenceBundle.ts`（749 行可导出证据包）、`evidenceCompletionLedger.ts`（证明义务闭环账本）、`evidenceReference.ts`、`evidenceRecordSummary.ts`、`analysisView/evidenceJsonView.ts`。
  - `src/application/investigation/`：`EvidenceLedger.ts`（801 行有界内存账本）、`UnknownEvidence.ts`、`WorkflowUnknown.ts`、`InspectEvidenceBundle.ts`。
  - `src/contracts/`：`toolContracts.ts`（汇总 **275 个**公开工具契约，`scripts/verify/advertised-schemas/tools/*.json`）、`toolFamilies.ts`（19 个工具族定义）、`catalog/catalogDiscovery.ts`。
  - `src/server/`：`createServer.ts`、`ProgressiveToolCatalog.ts`、`toolCatalogSearch.ts`、`toolListPagination.ts`、`retainedSummaryDelivery.ts`、`retainedEvidenceResource.ts`、`ToolResultDelivery.ts`（905 行传输与自动摘要裁剪层）。
  - `src/cli/`：`routedContractCommand.ts`（基于 Zod 分支自动路由 CLI 命令与参数）。
  - `.agents/skills/reverse-engineer-anything/`：`SKILL.md` 与 `references/evidence-workflows.md` 等多端分发 Skill。

## 核心实现源码级剖析（附文件路径与行号）

1. **内容寻址证据账本与“观测 vs 推断 vs 权威等级”分离**（`src/domain/evidence.ts#L149-L309`、`#L533-L622`）：
   - `evidenceBaseSchema`（`evidence.ts#L226-L261`）强制要求每条工具输出包含：`raw_result`（上游原始报告或 `null`）与 `normalized_result`（规范化结论）分离、`confidence`（**`"observed" | "derived" | "inferred"`** 三分）、`authority`（**`"shipped-artifact" | "controlled-replay" | "historical-reference" | "external-service" | "analyst-inference"`** 五级来源权威度，`#L149-L155`）、`limitations`、`relationship_coverage`、`locations` 与 `evidence_links`。
   - `computeEvidenceId`（`#L533-L555`）仅对规范化语义载荷计算 SHA-256 生成 `ev_<hex>`，刻意排除本地路径、展示文件名与 `provider_selection` 元数据（`adoptEvidenceDisplayMetadata` `#L588-L622` 允许不同机器复用同语义记录而不破坏哈希）；`parseEvidence`（`#L558-L566`）每次入账重新验算哈希，拒绝任何篡改记录。
   - **目标内容防注入标记**：工具契约带 `returnsTargetContent` 标志，传输层据此附加 `_meta: TARGET_CONTENT_RESULT_META`（`ToolResultDelivery.ts#L592,652-654`），提醒宿主将来自被分析制品的文本视为不可信数据。

2. **修订链保护的残余未知项（`ResidualUnknown`）与闭环证明账本**（`src/domain/residualUnknown.ts#L22-L199`、`src/application/investigation/UnknownEvidence.ts#L25-L52`、`src/domain/evidenceCompletionLedger.ts#L15-L146`、`docs/reference/reconstruction-obligation-ledgers.md#L10-L28`）：
   - `stableUnknownId` 以规范化 `(domain, question, scope_digest)` 计算 `unk_<sha256>`，支持 `open / investigating / blocked / contradicted / resolved` 五态流转，显式分离 **`supporting_evidence_ids`** 与 **`contradicting_evidence_ids`**（标 `contradicted` 必须至少有一条反证，`#L155-L163`），并记录 `required_authority`、`required_confidence` 与 `recommended_probes`。
   - 每次修改必须携带当前 `revision` 防止并发盲覆盖（`evidence-workflows.md#L84-L90`），当标为 `resolved` 且 `disposition === "verified"` 时强约束至少绑定 1 条合格观测 `evidence_ids`（`#L65-L76,149-154`）；每次调用 `record_unknown` / `update_unknown` 本身也会生成一条 `confidence: "derived", authority: "analyst-inference"` 的 `rea.residual-unknown-mutation` 审计证据入账（`UnknownEvidence.ts#L25-L52`）。
   - `EvidenceCompletionLedger` 与 `build_reconstruction_obligation_ledger` 将静态分析发现转为候选重建义务，要求每个必选义务同时具备唯一实现、测试用例与同等权威度（如 `controlled-replay`）验证通过才允许关闭。

3. **`parent_evidence_id` 摘要优先滞留与分预算分页协议**（`src/server/retainedSummaryDelivery.ts#L20-L41`、`src/server/ToolResultDelivery.ts#L696-L792`、`src/server/retainedEvidenceResource.ts#L48-L155`、`src/domain/analysisView/evidenceJsonView.ts#L20-L196`）：
   - 面对大体积分析（如函数反编译、二进制清单元数据、HAR 抓包），请求传 `detail: "summary"` 或结果超出 `REA_AGENT_RESULT_BUDGET_BYTES` 时，服务端先将**完整 `Evidence`** 写入会话 `EvidenceLedger`（受 `InvestigationRetentionPolicy` 字节预算上限保护），然后返回轻量摘要 `Evidence`，在 **`normalized_result.parent_evidence_id`** 中锚定完整父记录 ID（`evidence-workflows.md#L24-L29`）。
   - 若完整记录单次读取不超传输预算（`retainedEvidenceReadFits`），响应附带 `rea://evidence/{evidence_id}` `resource_link`（固定短名 `"complete-evidence"` 以省 ~40 token）；若超限或需局部查询，则附带 `rea/agent-budget-delivery` 提示调用 **`inspect_analysis_view`**，通过 `source: { kind: "retained-evidence", evidence_id }` 配合专用集合视图（`native` / `inventory` / `native-inventory` / `batch-decompile` / `api-surface`）或 **`evidence-json`** UTF-16 流式精确 JSON 分页游标（内部用 `WeakMap` + `FinalizationRegistry` + `Budget` LRU 缓存分块）按需拉取，下游比较工具（如 `compare_artifacts`、`compare_functions`）直接消费引用 ID 而无需重传全量 JSON（`src/domain/evidenceReference.ts#L11-L27`）。

4. **275 工具渐进发现与 MCP/CLI 双态路由**（`src/contracts/toolContracts.ts#L64-L169`、`src/contracts/toolFamilies.ts#L16-L182`、`src/server/ProgressiveToolCatalog.ts#L38-L200`、`src/contracts/catalog/catalogDiscovery.ts#L7-L90`、`src/server/toolListPagination.ts#L20-L197`、`src/cli/routedContractCommand.ts#L36-L127`）：
   - 全仓 `TOOL_CONTRACTS` 共注册 **275 个**工具契约，按 `TOOL_FAMILY_DEFINITIONS` 划归 19 个工具族（`direct`, `native`, `artifact`, `managed`, `browser`, `electron`, `application` 等），支持启动时按族裁剪。
   - **MCP `hot-cold` 渐进目录**（`REA_MCP_TOOL_CATALOG_PROFILE=hot-cold`）：会话初始仅激活 **4 个热工具**（`binary_session`, `open_binary`, `close_binary`, `get_evidence_bundle`）+ `discover_tools`（每页默认 3 条、上限 20 条）；Agent 通过关键词或精确名称按需加载其余冷工具的完整 JSON Schema，服务端批量 `enable()` 并提示 `notifications/tools/list_changed`。
   - **双端工程细节**：针对 FastMCP 客户端 1 MiB SSE 事件上限，`toolListPagination.ts` 以目录 SHA-256 摘要校验不透明 `base64url` 游标动态缩容分页；CLI 侧通过 `routedContractCommand` 把带多分支 `ZodUnion` 的契约按参数字段与内容自动分流为子命令路由。

## 与 `JuneYaooo/rea-video` 的谱系对照（借鉴 vs 简化）

> `JuneYaooo/rea-video` 在致谢中明确声明灵感源于 `morluto/rea`（`README.md#L290`：“work back from what you see to how it was made, back every claim with evidence, and verify by measuring”）。源码级对照二者取舍如下：

| 工程维度 | `morluto/rea`（原版底座） | `JuneYaooo/rea-video`（视频迁移与简化） |
|---|---|---|
| **方法论主线** | 逆向闭环：`Observe -> Record Evidence & Unknowns -> Correlate/Compare -> Verify Reconstruction` | 迁移为：`probe/survey`（先看后拆）→ `stems` + `decompose`（测证据）→ 二段融合 + Agent 看图复核 → `compare` 测量验收 |
| **事实 vs 推断隔离** | 强类型字段级隔离：`confidence`（`observed/derived/inferred`）× `authority`（5 级）+ `limitations` + 独立 `ResidualUnknown` 修订链账本 | **文本契约简化**：在 `VIDEO.md` 规范中通过字段尾缀 **`~`**（如 `made~`, `material~`）、`inferred.{made, p, alternatives, decided_by}` 键、“画面可见 vs 推断”分段及 `open_questions` / `flag` 体现；无哈希验真或 `ResidualUnknown` 修订状态机 |
| **上下文压缩与按需下钻** | **MCP 运行时滞留分页**：`detail: "summary"` 返回带 `parent_evidence_id` 的摘要，全量 `Evidence` 滞留内存账本，经 `inspect_analysis_view` / `rea://evidence/...` 分页按需取回 | **文件系统静态四层包（`VIDEO.md` L0–L4）**：把 `~190k` token 的 `breakdown.json` 预切片为 Card（L0）→ Overview+Map（L1）→ `video/timeline.md`（L2）→ `video/shots/<n>.md`（L3），带自报 `tokens` 估算（`rea_video/videomd.py#L4-L68`），无需常驻 MCP 服务端进程即可给任意 Coding Agent 消费 |
| **证据防篡改与反注入** | `ev_<sha256>` 内容寻址哈希校验、`TARGET_CONTENT_RESULT_META` 污染隔离标记 | `videomd check` 仅校验格式/正则，不校验数值/哈希一致性；反注入隔离由下游 `JuneYaooo/capsule-cinema` 的 `DATA_NOTICE` 补齐 |
| **工具规模与发现** | 275 个 MCP 工具 + `hot-cold` `discover_tools` + 19 工具族 + SSE 分页 | 约十余个直曝 CLI 子命令（`stems`, `survey`, `decompose`, `frames`, `compare`, `drive`, `assemble` 等），配合 `SKILL.md` 手册编排 |

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **可验证的 `confidence × authority` 认识论护栏**：明确规定“静态分析事实永远无法升格为运行时因果证明（`controlled-replay`）”，且“缺页/部分遍历不等于不存在（`completeness` vs `page exhaustion`）”。
  - **传输预算感知的“摘要先行 + 游标兜底”设计**：`ToolResultDelivery` 自动测算 UTF-8 字节与单字符串 code-unit 上限，超限时无缝降级为滞留摘要并给出确定性 `next` 恢复动作。
  - **`hot-cold` 渐进 MCP 工具目录**：给拥有 200+ 工具的复杂 Agent Server 提供了极佳的上下文减负范式（初始仅加载 4+1 个工具）。
- **局限、隐含假设与潜在坑点**：
  - **客户端能力强依赖**：`hot-cold` 模式要求 MCP 客户端支持 `notifications/tools/list_changed` 并主动刷新工具列表，否则默认仍退回全量暴露（`mcpToolCatalogProfile.ts#L4-L12`）。
  - **重工程复杂度门槛**：`src/` 超过 5,150 个 TypeScript 文件且依赖严格构建/变异门禁，对于垂直单域任务（如 `rea-video` 的本地单视频 CLI）直接照搬全套账本过重。
  - **保留证据属会话内存态**：MCP 会话断开或重置即清空滞留记录，跨会话必须显式 `export_evidence_bundle` 持久化。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - 构建多阶段 AI 分析或代码审查流水线时，可直接复用 `morluto/rea` 的 **“摘要优先 + `parent_evidence_id` 滞留 + 显式 `ResidualUnknown` 反证追踪”** 三件套，阻止 LLM 用模糊推断覆盖缺失的实测证据。
  - 当我方自研 MCP Server 工具数突破 30–50 个时，可直接照搬 `ProgressiveToolCatalog`（`hot-cold` 4+1 启动 + `discover_tools` 按关键词加载）与 `toolListPagination` 思路。
- **关联 Pattern**：[video-reverse-engineering-and-videomd-layered-context](../patterns/video-reverse-engineering-and-videomd-layered-context.md)

## 增量更新（2026-11-30 · 7025845 → cb7627e）

本增量审计对应 ArchiveExplorer REA 逆向全书 引用的接入与隐私细节，共覆盖 `7025845..cb7627e` 区间内的 **28 个提交**（`package.json#L2-L6` 仍为 `rea-agents` v`6.10.1`）。

1. **`npx rea-agents setup --client antigravity` 事务化注册与工作区覆盖**（`src/cli/setupCommands.ts#L59-L150`、`src/application/Setup.ts#L96-L191`、`src/application/SetupClientConfiguration.ts#L114-L200`、`src/application/SetupClients.ts#L11-L58`、`src/application/SupportedClients.ts#L770-L789`、`src/application/SupportedClientLocations.ts#L136-L161,261-270`、`docs/getting-started/client-configuration.md#L557-L569`）：
   - `setup` 命令通过 Zod 校验 `--client`、`--tool-families`、`--tool-catalog-profile`（`full` / `hot-cold`）、`--dry-run` 与 `--yes` 等参数（`setupCommands.ts#L65-L133`），走「发现 → 计划展示与审批 → 事务写回 → 回读校验（readback）与失败回滚」幂等状态机（`Setup.ts#L96-L191`）。写入客户端配置前用 `readRegularFileTextSnapshot(..., { symlinks: "reject" })` 拒绝符号链接并锁定文件快照，再经 `withClientConfigurationTransaction` 执行带私密恢复备份的原子更新，若发生并发修改（`conflict`）、同名键遮蔽（`shadowed_member`）或回读失败（`readback`）则自动回滚并保留备份路径（`SetupClientConfiguration.ts#L132-L200`、`SetupClients.ts#L19-L57`）。
   - `SupportedClients.ts` 当前内置 **43 个** `defineClient(...)` 宿主定义。其中 `antigravity`（`SupportedClients.ts#L770-L789`）将用户级 MCP 注册项 `mcpServers.rea` 写入 `~/.gemini/config/mcp_config.json`（Windows 为 `%USERPROFILE%\.gemini\config\mcp_config.json`），将配套 Skill 复制到 `~/.gemini/config/skills`，并以 `serverUrl`/`url` 存在性判定是否被远端传输配置接管（`registrationConnection` `#L776-L783`）。
   - 区间提交 `43f7680`（PR #15125）新增 **Antigravity 工作区级 `.agents/mcp_config.json` 支持**：`antigravityProjectDirectories`（`SupportedClientLocations.ts#L136-L161`）从当前工作目录向上回溯至最近 `.git` 根目录（非 Git 目录则仅限 cwd）按加载序收集 `.agents/mcp_config.json`（`#L261-L270`），`ClientConfigurationFiles.ts#L636-L678` 将 `antigravity` 纳入项目层覆盖链并限制写作用域，使 `rea mcp add --no-global --agent antigravity` 与 `rea doctor` 能准确反映同名 workspace 项对用户配置的覆盖。

2. **本地执行与云端 LLM 数据暴露边界（FAQ 与 `SECURITY.md`）**（`README.md#L262-L268`、`SECURITY.md#L7-L38,89-L95`）：
   - `README.md#L262-L268`（`#faq`「Does REA upload my app?」）明确区分两层边界：REA 本身**完全在本地分析目标制品**，不会把二进制或包文件上传至 REA 服务端；但工具返回的反编译伪代码、符号、字符串与提取证据会进入用户所连 Agent 的上下文，**受上游模型提供商的数据策略约束**。
   - `SECURITY.md#L89-L95` 进一步披露三类外泄面：① 本地落盘的 Evidence、缓存、Ghidra checkpoint、导出包与抓包可能持久保留目标敏感路径、URL 与内存片段（"Local execution does not make these outputs safe to publish"）；② 外部提供方特性（例如 IDA Free 的云端反编译器）会主动外联；③ 可选的 HTTP MCP 传输无 TLS 且无客户端认证，且跨会话共享活跃目标状态（`SECURITY.md#L34-L38`），仅限可信本地或隔离环境使用。

3. **28 次提交（`7025845..cb7627e`）的其余实质演化**：
   - **多宿主配置保真加固**：同步修复 Windsurf Cascade 共享 Devin 配置（`cbdcea1`）、Qwen Code 设置优先级（`6537e35`）、Claude Code 本地托管策略（`4170a4c`）、Codex 原生字段保留（`3928b39`）、Devin/Amp 项目配置读取（`7e71400`、`993c693`）与 Kiro `KIRO_HOME` 路径识别（`2ce4471`、`23666ff`）。
   - **目标格式与解析器防御上限**：Kuna 后端接入 PE/COFF 并转发引擎 spec 变量（`2dea2c2`）；Ghidra 原生无头裸镜像新增 `8051` 架构（`6f36de3`，`src/domain/rawBinary.ts#L24-L32`）；安全解析层新增 ZIP 成员数上限（`996ab6e`）、XML 语法层嵌套深度硬顶 `XML_ELEMENT_DEPTH_LIMIT = 1024`（`06761f2`，`src/domain/xmlDocument.ts#L109-L120`）、`KeyedArchiveReader` XML 解码预算预检（`2430ff7`）及协议/视图固定上限统一分类（`df09322`）。
