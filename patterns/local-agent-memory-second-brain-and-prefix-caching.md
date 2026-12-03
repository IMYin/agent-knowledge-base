---
title: "本地优先 Agent 记忆架构、Obsidian 知识图谱与前缀缓存选型模式（Local Agent Memory, Second Brain & Prefix Caching）"
date: 2026-12-03
tags:
  - pattern
  - agent-memory
  - second-brain
  - prefix-caching
  - mcp
  - sqlite-fts5
  - cjk
  - knowledge-graph
  - obsidian
  - antigravity
sources:
  - "../repos/basicmachines-co__basic-memory.md"
  - "../repos/huytieu__COG-second-brain.md"
  - "../repos/MemPalace__mempalace.md"
summary: "横向解剖三类本地优先 Agent 记忆范式（无损原话 SQLite 宫殿、Obsidian 双向 [[wikilink]] 图谱 MCP、纯 Markdown 多宿主技能库），形式化 Gemini 4 Neon 95% 隐式前缀缓存与动态 MCP 检索的成本/延迟决策矩阵，并沉淀 CJK FTS5、AGPL/遥测及 Antigravity 接入硬护栏。"
domain: "agent"
verdict: "瘦静态前缀配轻MCP检索，三范式本地记忆与缓存边界"
summary_en: "Compares 3 local memory paradigms (MemPalace, basic-memory, COG), Gemini 4 Neon 95% prefix-cache vs dynamic MCP math, and CJK/AGPL guardrails."
visibility: "public"
---

# 本地优先 Agent 记忆架构、Obsidian 知识图谱与前缀缓存选型模式

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要为长期编码 Agent（Antigravity / Claude Code / Codex / Cursor）构建本地优先、跨会话持久化且可离线审计的「第二大脑 / 项目记忆系统」。
  - 面临架构选型分歧：应当用「无损原话向量+时态图谱」（MemPalace）、「Obsidian 双向 Markdown 图谱 MCP」（basic-memory），还是「纯 Markdown Vault + 多宿主 Skill 包」（COG-second-brain）。
  - 评估在 Gemini 4 Neon 等大上下文模型上，是把 100K–200K 笔记索引固化在 Prompt 头部吃 **95% 隐式前缀缓存折扣**，还是通过轻量 MCP/CLI 按需检索。
  - 在中文（CJK）知识库、macOS Apple Silicon + 外置盘工作区及严格隐私/合规环境下落地本地记忆引擎。
- **什么时候不该用（过度设计信号）**：
  - 一次性短任务或单一小仓库：直接维护精简的 `AGENTS.md` / `.ai/STATUS.md`（`< 40` 行共享规则）即可，引入常驻向量库、图谱同步守护进程或 40+ 技能包只会净增维护成本与上下文噪音。
  - 已在单仓内靠代码检索（`rg` / `git log`）即可瞬时定位事实的纯源码问题：严禁用模糊记忆检索替代实时源码核验。

## 问题本质

本地 Agent 记忆与大上下文缓存实践里最常见的四类结构性失真：

1. **静态大前缀缓存与动态 MCP 检索的架构混同**：把 200K token 笔记索引整块塞入 Prompt 头部换取付费 API 95% 缓存折扣，与通过 MCP Server 按需遍历 `[[wikilinks]]` 或抽屉检索，是两条互斥的资源路径；在写多读少、长间隔交互、Antigravity 订阅额度或 `>150K` TTFT/压缩悬崖下，硬塞 200K 静态前缀反而会既击穿缓存又劣化首字延迟与推理质量。
2. **工具定义（MCP Schema）与常驻技能指令的隐形前缀税**：动辄 17–47 个 MCP 工具（`~4.7K–15K+` tokens）或 56.4 KB `AGENTS.md` / 533 KB 技能目录会在每轮对话开局挤占预算；把并无 MCP Server 的纯 Markdown 技能库误当作 MCP 接线更是典型宣发失实。
3. **非英文（CJK）检索的静默失效**：裸 SQLite FTS5 `unicode61` 无法切分无空格中文，而多个开源记忆引擎默认内置纯英文 Embedding/Reranker（`minilm`、`BAAI/bge-small-en-v1.5`、`jina-reranker-v1-tiny-en`），中文语料在混合检索中看似无报错实则召回严重退化。
4. **本地优先宣称下的隐藏合规与破坏面**：「本地运行」不等于零出网、零传染或零破坏——可能隐藏 AGPL-3.0 强网络传染条款、同步期原地改写用户 Markdown Frontmatter、CLI Umami 埋点、`stdio` 后台自动升级出网，以及个人笔记目录默认未进 `.gitignore` 的泄密风险。

## 标准解法与最小实现骨架

### 一、三大本地优先 Agent 记忆范式源码级横评

| 维度 | 范式 A：无损原话向量+FTS5 + SQLite 时态 KG | 范式 B：Obsidian Markdown-First 双向图谱 MCP | 范式 C：纯 Markdown Vault + 多宿主技能/代理包 |
|---|---|---|---|
| **源码锚点与协议** | [`MemPalace/mempalace@87ae502`](../repos/MemPalace__mempalace.md)（v3.12.0，**MIT**） | [`basicmachines-co/basic-memory@9a99b36`](../repos/basicmachines-co__basic-memory.md)（**GNU AGPL-3.0-or-later**，`LICENSE#L1-L40`） | [`huytieu/COG-second-brain@144c7a3`](../repos/huytieu__COG-second-brain.md)（v3.16.0，**MIT**，`LICENSE#L1-L21`） |
| **真相源与存储** | 单文件 `sqlite_exact.sqlite3`（float32 向量 + `VIRTUAL` 列 + `docs_fts`）+ `knowledge_graph.sqlite3`（Wing/Room/Drawer 原话抽屉） | Markdown 文件夹为唯一真相源，`watchfiles` + `markdown-it` 双插件双向投影至 SQLite/Postgres 7 表图谱（含 `NoteFileVacate` 墓碑） | 纯 Markdown 7 层 Obsidian+Git 目录（`00-inbox/`～`06-templates/`），零数据库、零守护进程 |
| **MCP 与上下文开销** | 全量 47 工具过重；**`mempalace-light-mcp` 折叠为 3 个 PQL 工具**（`palace_query`/`palace_exec`/`palace_coordinate`，**~0.8K–1.2K tok**，省 80%–90%） | FastMCP 4.2.6 注册 **17 个 `bm_*` 工具**（`bm_project_delete` 默认隐藏，**16 个可见**，121 参数 / 18,726 字符 ≈ **~4.7K–7K JSON Schema tok**）+ 4 prompts + 4 resources | **零 MCP Server**（无法写入 `~/.gemini/config/mcp_config.json`；推文误称）；实装 **43 技能（非 33）** 与 **10 代理（6+2+1+1）**；`AGENTS.md` **56.4 KB（~14K tok）**、技能全量 **533 KB** |
| **时态与图谱能力** | `BEGIN IMMEDIATE` `supersede()` 钉死 `[valid_from, valid_to)` 半开瞬时边界；`entity_id_for_name()` 保留 Unicode 中文实体 | `[[wikilinks]]` + `- [category]` 观测 + `@effective[start,end)` 投影 `memory_time_index`；`bm_context` 递归 CTE 1–5 跳（`since="7d"` + `entity_path` 防环） | 无图数据库；靠 Brain-First 检索、双层 People CRM（`Compiled Truth` + `Append-Only Timeline`）与 `memory-hygiene` 实境探活维持时效 |
| **CJK 检索实况** | **需打补丁**：`minilm` 纯英文（应换 CPU `embeddinggemma` 禁 CoreML）；`lexical.py` 与裸 FTS5 四处中文劣化，需补 CJK 2-gram + 双引号转义 | **词法开箱佳、向量需替换**：内置应用层 **`script_ngrams`（Unigram+Bigram + 哨兵）** 常规中文可用，但含 `"`/`AND`/`OR`/`NOT` 直接绕过；默认 `FastEmbed`（`bge-small-en-v1.5`）与重排器全英文 | 依赖宿主内置文件检索（`rg`/Glob），无自建中文词法或语义索引 |
| **关键副作用与遥测** | 官方插件缺 Antigravity `transcript.jsonl` 解析器（灌入 4× `transcript_full.jsonl`）；500ms 冷启唤醒超时；AAAK 掉 `-12.4pp`；**完全离线零遥测** | `ensure_frontmatter_on_sync=True` 默认原地改写磁盘 `.md`；Logfire 默认关，但 **CLI Umami**（阻塞 ≤3s）与 **`stdio` `auto_update=True`** 默认出网；HTTP/SSE 无认证且 `project_root=None` | 个人目录默认未入 `.gitignore`；硬编码泄漏作者私有 MCP 别名（`mcp__claude_ai_Linear_2__*`）；只读验证器无工具白名单；`lane-classify.sh` 逻辑 Bug；**零遥测** |
| **最值得单拆复用的部件** | 原话不摘要 + L0/L1 预算 + 3 工具 PQL 折叠 + `<stored-memory-{sha256[:16]}>` 防注入围栏 + 半开时态 `supersede()` | 应用层零扩展 `script_ngrams` CJK 辅通道 + Callout/代码块屏蔽解析 + `Visibility` 隐高危工具 + `expected_checksum` 乐观锁 + `resolve_path_within_root` | `slop-gate/scripts/scan.py` `PreToolUse`/`Stop` Hook + `cog-update.sh` 228 文件 `git show` 无冲突升级 + `.agents/` 薄指针存根 + `memory-hygiene` + 双层 CRM |

### 二、Gemini 4 Neon 95% 隐式前缀缓存 vs 动态 MCP 检索决策矩阵

依据 Google Gemini API 官方文档（2026-12-03 核验），Gemini 4 Neon 在 1M 上下文内实行平价：**输入 `$3.00 / 1M`、隐式缓存命中 `$0.15 / 1M`（95% 折扣）、输出（含 thinking tokens）`$15.00 / 1M`**。`200K` 前缀 `$0.60 → $0.03` 的算式仅在「付费 API + 100% 命中」下成立，工程选型必须同时约束 5 条物理边界：

1. **最小前缀与短 TTL**：隐式缓存要求前缀 `>= 4,096 tokens` 且属尽力而为（best-effort）短 TTL；会话冷启或思考/阅读停顿超过 TTL 即回退 `$3.00 / 1M`。
2. **`>= 2,050 tokens` 多轮增量重计费规则**：Agent 工具循环中，只有本轮相对上轮新增 `>= 2,050 tokens` 时，前一轮完整前缀才并入缓存；大量小步快跑工具调用（单轮 delta `< 2,050`）会让尾部 `2,050 tokens` 持续按 `$3.00 / 1M` 重计费。此外 `$15.00 / 1M` 的输出与思考 token 在长推理 Agent 中常占总账单主体。
3. **单字节击穿（Single-Byte Cache Busting）**：前缀任意 1 字节变动（编辑笔记、注入动态当前时间、重排文件清单或增删工具 Schema）都会从改动偏移处击穿后续全部 KV 缓存，该轮立即按全价重算。
4. **付费 API vs 订阅配额错位 + `>150K` TTFT / 压缩悬崖**：Antigravity Pro（`$19.99/月`）/ Ultra 走订阅额度而非 API token 计费；向会话开头硬塞 `200K` 索引会立刻跨越 `>150K` 首字延迟（TTFT）拐点，并提前触发客户端上下文压缩（compaction）。
5. **MCP Schema 税与工具追加位**：MCP 工具定义位于前缀高位（重型 17–47 工具持续拉高每轮前缀基准），而按需工具返回结果追加在对话尾部，**不会破坏已有稳定前缀缓存**。

| 工作负载特征 | 推荐架构 | 命中 / 成本 / 延迟结论 | 不可触碰的失效红线 |
|---|---|---|---|
| **付费 API + 高频只读批查**（TTL 窗内密集 QPS、语料只读稳定 `4K–100K` tok、单轮 delta `>= 2,050` 或并发共享前缀） | **静态不可变前缀缓存** | 95% 输入折扣真实兑现（`$3.00 → $0.15/1M`），免去多轮工具往返延迟 | 语料 `>150K` 触发 TTFT 劣化；前缀内混入时间戳/随机 ID 造成单字节击穿 |
| **写多 / 边读边改笔记库、跨天稀疏交互、语料 `>150K` 或 Antigravity Pro/Ultra 订阅** | **动态按需检索（Light MCP / CLI）** | 避免高频写击穿与 `>150K` 压缩；按需拉取局部原话或 1–2 跳图谱控制总上下文 | 挂载 16–47 工具 `eager` MCP 吃掉 5K–15K 常驻前缀；单次读入整篇大文件无切片 |
| **日常编码 Agent 与长期第二大脑主力（黄金架构）** | **瘦不可变静态前缀（`4K–12K`）+ 轻量按需 MCP / CLI** | 头部固定不可变规则 + 预编译 `L0+L1+KG` 稳吃缓存；长尾靠 3 工具 PQL MCP（~1K tok）或懒载 MCP 追加在尾部 | 把 56 KB `AGENTS.md` / 533 KB 技能全量常驻，或在热路径冷启重型 Python 唤醒钩子 |

### 三、CJK / FTS5、AGPL / 遥测与 Antigravity 落地护栏（最小配置骨架）

1. **CJK / FTS5 与多语向量最小补丁契约**：
   - **应用层 `script_ngrams` 升级版**：借鉴 `basic-memory` 的 `script_ngrams.py`（写入侧产出 CJK/假名/韩文 Unigram+Bigram + `bm_script_boundary` 哨兵入 FTS5 辅列，保留 `documents` 原文无损），**并补齐布尔查询修复**——先解析 `AND`/`OR`/`NOT` 与引号短语 AST，对每个 CJK 子词元分别编译 `script_ngrams` 短语 `MATCH`，消除 `script_ngrams.py#L128-L134` 遇运算符瞬间退化的坑；若沿用 MemPalace `sqlite_exact.py`，则对 `docs_fts` 补 CJK 2-gram 预分词并强制查询词加双引号转义。
   - **多语模型与 Apple Silicon ONNX 守卫**：禁止在中文库沿用默认英文模型（`minilm`、`bge-small-en-v1.5`、`jina-reranker-v1-tiny-en`），统一替换为 CPU `embeddinggemma-300m-ONNX`（q8，384d）或 `intfloat/multilingual-e5-small` / 本地 TEI·Ollama 端点；在 Apple Silicon 上强制排除 `CoreMLExecutionProvider`（防 `embeddinggemma` 全 `NaN` 输出，`mempalace/embedding.py#L167-L169`），并在长驻 ONNX 进程中关闭 `enable_cpu_mem_arena` 防数十 GB 内存泄漏（`fastembed_provider.py#L89-L102`）；使用 `sqlite-vec` 前须自检 Python `enable_load_extension` 防止静默回退纯关键词检索。
2. **AGPL、磁盘防污染、遥测与安全护栏**：
   - **许可证边界**：商业或对外托管改写仅允许基于 **MIT** 底座（`mempalace`、`COG` 精选模块）；**GNU AGPL-3.0-or-later** 的 `basic-memory` 仅作本机个人 Obsidian 图谱工具使用，不嵌入需闭源托管的网络服务。
   - **零出网与防越界硬配置**（接入 `basic-memory` 时须同步配置进程环境变量与 `config.json`）：
     ```json
     // ~/.gemini/config/mcp_config.json（仅 stdio 走本地 ASGITransport，不设 eager: true）
     {
       "mcpServers": {
         "basic-memory": {
           "command": "basic-memory",
           "args": ["mcp", "--transport", "stdio"],
           "env": {
             "BASIC_MEMORY_CONFIG_DIR": "/path/to/data/basic-memory",
             "BASIC_MEMORY_PROJECT_ROOT": "/path/to/vaults",
             "BASIC_MEMORY_NO_PROMOS": "1",
             "FASTEMBED_CACHE_PATH": "/path/to/data/basic-memory/fastembed_cache"
           }
         }
       }
     }
     ```
     同时在 `$BASIC_MEMORY_CONFIG_DIR/config.json` 中显式关闭后台更新与原地改写，并替换纯英文嵌入模型：`"auto_update": false`、`"ensure_frontmatter_on_sync": false`、`"semantic_embedding_model": "intfloat/multilingual-e5-small"`（或本地 Ollama/TEI 多语端点）。坚持本机 `stdio` 禁开无认证 `streamable-http`/`sse`，保持 `serve_skills=false`，写冲突用 `expected_checksum` 乐观锁。
   - **外置盘重定向与隐私隔离**：MemPalace 补 `MEMPALACE_STATE_HOME=/path/to/mempalace-state`；任何借鉴 `COG` 骨架的个人 Vault 第一步即将 `00-inbox/`～`05-knowledge/` 写入 `.gitignore`，并清除硬编码私有 MCP 别名与共享 `/tmp/*.md` 落盘。
3. **Antigravity 2.0 集成规范（`mcp_config.json` vs `.agents/skills/` + `<10ms` 预编译唤醒）**：
   - **双挂载面严格分流**：
     - `~/.gemini/config/mcp_config.json`：**仅注册真正的 MCP Server**（首选 3 工具 `mempalace-light-mcp`；如需 Obsidian 双向图谱再按需懒载 `basic-memory`，**绝不加 `eager: true`**，**绝不把无 MCP 的 `COG-second-brain` 写入该文件**）。
     - `~/.agents/skills/` 与项目 `.agents/skills/`：存放低体积技能与薄指针存根（借鉴 COG `.agents/` 10 行指针避免物理双写），严格遵守共享规则 `<= 40` 行、单 `SKILL.md <= 19 KB` 红线，拒绝整仓引入 56.4 KB `AGENTS.md` 或 533 KB 杂项技能。
   - **Antigravity `transcript.jsonl` 专用采集与 `<10ms` 唤醒链**：
     ```text
     [SessionEnd / 定时归档]
       transcript.jsonl（仅取 source=USER_EXPLICIT/MODEL, type=USER_INPUT/PLANNER_RESPONSE；
                         剥离 <USER_REQUEST>/<ADDITIONAL_METADATA>；硬拒 transcript_full.jsonl）
         → 写入 sqlite_exact（原话 + CJK 2-gram FTS5 + CPU embeddinggemma）+ temporal KG
         → 离线预编译稳定快照 wakeup-cache.md（L0 ~100 tok + L1 Top-15 <=3,200 字符 + 活跃 KG，
                                              确定性排序、无易变时间戳、包 <stored-memory-{sha256[:16]}>）

     [SessionStart Hook（纯 Node.js，<10ms 零 Python）]
       直读 wakeup-cache.md 注入稳定前缀（替代 500ms Python 冷启 wake-hook.mjs）
       → 对话中按需调用 3 工具 palace_query / 懒载 bm_context 追加到尾部
       → 周期运行 memory-hygiene 探活（last_verified + confidence）与 slop-gate Hook 质检
     ```

## 反模式与常见踩坑

- **盲信「200K 笔记索引 95% 折扣 = `$0.03`」并套进 Antigravity 订阅**：既混淆付费 API 与订阅配额，又忽视 `<2,050` 增量重计费、单字节写失效、`$15/1M` 思考输出占比及 `>150K` TTFT/压缩劣化。
- **把 `COG-second-brain` 当 MCP 写进 `~/.gemini/config/mcp_config.json`**：仓库零 MCP Server 实现，不仅接线必败，整仓导入还会一次性塞入 56.4 KB `AGENTS.md`、43 技能（533 KB）、私有 Linear/Notion 别名及未入 `.gitignore` 的个人目录。
- **在中文库直接裸跑 `mempalace` 或 `basic-memory` 默认配置**：前者缺 Antigravity JSONL 解析器（灌入 4× 原始 JSON 垃圾）、裸 FTS5/英文 `minilm` 失明、CoreML 出 `NaN` 且 500ms 唤醒超时；后者英文 `FastEmbed`/重排器噪声大、中文布尔查询跳过 `script_ngrams`，且默认悄悄改写 `.md` Frontmatter 并出网跑 Umami 与 `auto_update`。
- **开启 AAAK 压缩或用 LLM 写期摘要取代原话**：`mempalace` 自测证实 AAAK 在 LongMemEval 掉 `-12.4pp` 且短文本反而增厚；原话无损落盘 + 预算化 L0/L1 + 实体双层 CRM（`Compiled Truth` + `Append-Only Timeline`）才兼顾可追溯与低噪音。
- **在记忆前缀中拼接当前时间/动态计数器或缺少防注入围栏**：动态时间戳每轮击穿整段前缀缓存，而裸拼历史对话会遭到闭合标签提示注入；必须固定无时间戳预编译快照并包 `<stored-memory-{sha256[:16]}>`。

## 源码锚点与参考

- 源码实例：
  - [`MemPalace/mempalace@87ae502`](../repos/MemPalace__mempalace.md)（`mempalace/layers.py`、`mcp_light_server.py`、`backends/sqlite_exact.py`、`knowledge_graph.py`、`embedding.py`、`normalize.py`、`lexical.py`、`paths.py`）
  - [`basicmachines-co/basic-memory@9a99b36`](../repos/basicmachines-co__basic-memory.md)（`mcp/server.py`、`services/context_service.py`、`repository/script_ngrams.py`、`repository/search_reader.py`、`indexing/batch_indexer.py`、`cli/analytics.py`、`cli/commands/mcp.py`、`config_models.py`）
  - [`huytieu/COG-second-brain@144c7a3`](../repos/huytieu__COG-second-brain.md)（`SETUP.md`、`plugin.json`、`.agents/rules/cog.md`、`cog-update.sh`、`.claude/skills/slop-gate/scripts/scan.py`、`.claude/skills/memory-hygiene/SKILL.md`、`05-knowledge/people/README.md`、`docs/SKILL-DISTILLATION.md`）
