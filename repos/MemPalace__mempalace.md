---
title: "MemPalace/mempalace"
date: 2026-11-30
repo: "MemPalace/mempalace"
commit: "87ae502"
tags:
  - agent-memory
  - mcp
  - sqlite
  - knowledge-graph
  - embeddings
  - antigravity
  - cjk
summary: "本地优先无损原话 AI 记忆引擎（v3.12.0，MIT）：以四层渐进加载、3 工具轻量 MCP（PQL）、可插拔 sqlite_exact/Chroma 后端、防注入哈希围栏与 SQLite 时态知识图谱在 LongMemEval 零 LLM 达到 96.6% R@5；源码审计揭示其 Antigravity 官方插件缺失自家 transcript.jsonl 解析器及四处中文劣化坑。"
domain: "agent"
verdict: "原话检索与3工具轻MCP出色，Agy与中文需补丁"
summary_en: "Local-first verbatim AI memory (sqlite_exact, 3-tool light MCP, temporal KG); audited for Antigravity JSONL & CJK tokenization gaps."
visibility: "public"
---

# MemPalace/mempalace

> 仓库地址：https://github.com/MemPalace/mempalace · 审计版本：`MemPalace/mempalace@87ae502`（`v3.12.0`） · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Claude Code、Codex CLI、Cursor、Antigravity 等多宿主编码 Agent 的纯本地无损记忆宫殿（`README.md#L28-L40`, `pyproject.toml#L1-L65`）。提出核心命题「**原话即真相（Verbatim > LLM 摘要抽取）**」：放弃 Mem0/Mastra 在写入期用 LLM 提炼事实并丢弃原话的做法，将用户与 Agent 的原始对话按 `Wing（项目/人物）→ Room（主题）→ Drawer（原话切片）` 结构化落盘（`benchmarks/BENCHMARKS.md#L7-L21`, `mempalace/layers.py#L8-L19`）。
- **相比常规做法解决的关键痛点**：
  1. **消除写入期摘要失真与 API 成本**：LongMemEval 500 题纯原话检索零 LLM / \$0 成本达 **96.6% R@5**，450 题未见过 held-out 集 Hybrid v4 达 **98.4% R@5**（`benchmarks/BENCHMARKS.md#L28-L33,L603-L624`）。
  2. **解决多工具 MCP Schema 上下文膨胀**：`mempalace-light-mcp` 将完整目录的 **47 个 MCP 工具**（`mempalace/mcp_server/schemas.py#L8-L60`）折叠为 **3 个高密度 PQL 工具**（`palace_query`、`palace_exec`、`palace_coordinate`），压缩 80%–90% 工具定义开销（`website/guide/lightweight-mcp.md#L1-L49`, `mempalace/mcp_light_server.py#L436-L655`）。
  3. **用单机 SQLite 承载时态事实与防注入上下文拼接**：内置 `valid_from` / `valid_to` / `supersede` 时态知识图谱（`mempalace/knowledge_graph.py#L474-L505,L816-L900`）与内容哈希防闭合围栏 `fence_stored_memory()`（`mempalace/layers.py#L295-L308`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python 3.10+（核心打包 `chromadb>=1.5.4,<2`、`huggingface_hub`、`tokenizers`、`numpy`、`pyyaml`、`python-dateutil`；可选 `crates/` Rust 精确向量引擎 `rust_exact`；跨平台插件钩子用零依赖 Node.js ESM，`pyproject.toml#L6-L65`, `plugins/mempalace/`）。
- **开源协议**：**MIT**（`LICENSE`, `pyproject.toml#L8`）。
- **关键目录树与职责划分**：
  - `mempalace/layers.py`：4 层渐进加载栈（L0 身份 ~100 tok、L1 关键故事 `<= 3,200` 字符、L2 按 Wing/Room 过滤、L3 全库深搜）与防提示注入围栏。
  - `mempalace/backends/{base,chroma,sqlite_exact,rust_exact,milvus,qdrant,pgvector}.py`：可插拔向量与词法后端契约（`chroma.py#L108-L114` 强制关闭遥测）。
  - `mempalace/mcp_light_server.py` & `mempalace/mcp_server/`：3 工具轻量 MCP（含 `/mcp/light` HTTP Hub）vs 47 工具全量 MCP。
  - `mempalace/knowledge_graph.py` & `mempalace/fact_checker.py`：本地 SQLite WAL 时态三元组图谱与离线矛盾检测器。
  - `mempalace/{normalize,convo_miner,miner,lexical,embedding}.py`：多格式对话清洗、交换对切片、BM25 分词与本地 ONNX Embedding 工厂。
  - `plugins/mempalace/` & `hooks/antigravity/INVESTIGATION.md`：官方 Antigravity 2.0 插件、钩子与架构调研记录。

## 核心实现源码级剖析（附文件路径与行号）

1. **4 层记忆栈与防注入围栏**（`mempalace/layers.py#L8-L19,L165-L227,L295-L353,L654-L740`）：`MemoryStack.wake_up()` 始终拼接 L0（`state_str("identity.txt")`）与 L1（拉取最近 2,000 条非 bookkeeping 抽屉按重要性/时间取 Top-15 并截断至 3,200 字符），且在 300ms 读预算内用守护线程防 SQLite 锁死。凡将挖掘文本注入 Prompt 均经 `fence_stored_memory()` 包裹 `<stored-memory-{sha256[:16]}>`，确保历史原话不能伪造闭合标签劫持指令同时保留 KV 前缀缓存确定性。
2. **3 工具轻量 MCP 折叠与混合检索路由**（`mempalace/mcp_light_server.py#L436-L655`, `mempalace/searcher/__init__.py#L1-L99`, `mempalace/searcher/query.py#L119-L275`）：`LIGHT_TOOLS` 仅暴露 `palace_query`（支持 `FIND`/`KG`/`STATUS` PQL 字符串或结构化 dict）、`palace_exec`（`ADD`/`KG SUPERSEDE`/`MINE`）与 `palace_coordinate`（多 Agent Logstream/Task/Patch）；内部按 `backend` 能力位路由 `sqlite_exact` 的精确 NumPy 余弦向量 + `docs_fts` FTS5 词法打分及 Closet 秩提升（`closets` 只作排序加权不做硬过滤门槛）。
3. **单文件 SQLite 向量+FTS5 与原子事务时态图谱**（`mempalace/backends/sqlite_exact.py#L655-L693,L2013-L2096`, `mempalace/knowledge_graph.py#L474-L553,L666-L900`）：`sqlite_exact` 将 `float32` 向量 BLOB 与 `VIRTUAL` 生成列（`wing/room/hall`）存入单文件 `sqlite_exact.sqlite3` 并用 `docs_fts.rowid = documents.rowid` 实现 $O(\log N)$ 删除更新。`KnowledgeGraph` 在 `BEGIN IMMEDIATE` 事务中执行 `supersede()`，将旧事实 `valid_to` 与新事实 `valid_from` 钉死在同一半开边界 `[valid_from, valid_to)` 瞬时点，彻底消除按天切分导致的同一天双真冲突；`entity_id_for_name()`（`#L338-L345`）用 `%5F`/`%25` 转义保留 Unicode 字符，天然不丢中文实体名。
4. **硬件加速 Embedding 与 Apple Silicon CoreML 陷阱规避**（`mempalace/embedding.py#L11-L57,L153-L170,L644-L690`）：`minilm` 仅训练英文（跨语余弦 `~0.35`）；多语首选 `embeddinggemma`（`onnx-community/embeddinggemma-300m-ONNX` q8，384 维 Matryoshka，跨语余弦 `~0.88`），支持 `HF_HOME` 离线缓存与 `openai-compat` HTTP 端点。源码明确将 `CoreMLExecutionProvider` 列入 `embeddinggemma` 自动禁用名单（`#L167-L169`）：CoreML 仅能接管 1,647 个节点中的 ~280 个并静默输出全 `NaN`/全 `0` 向量，且加载期配有健康探针兜底回退 CPU。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - 原话保留 + `L0/L1` 预算隔离 + `mempalace-light-mcp` 3 工具 PQL 折叠，兼顾高召回与低上下文占用。
  - `sqlite_exact` 单文件 + `knowledge_graph.sqlite3` 零外网依赖（`anonymized_telemetry=False`，`chroma.py#L114`）与基准测试坦诚披露机制（`docs/HISTORY.md#L8-L144` 主动撤回虚高宣发口径）。
- **局限、隐含假设与潜在坑点（源码实测 5 大坑）**：
  1. **【P0】官方 Antigravity 插件解析不了 Antigravity 对话**：`plugins/mempalace/scripts/save-hook.mjs#L52-L60` 对 `transcript_dir` 整目录调用 `mempalace mine --mode convos`，但 `mempalace/normalize.py#L275-L333` 仅内置 Claude/Codex/Gemini CLI/Pi/ChatGPT/Continue/Slack 解析器，**完全没有 Antigravity `transcript.jsonl`（`source="USER_EXPLICIT"/"MODEL"`、`type="USER_INPUT"/"PLANNER_RESPONSE"`）分支**；实测 3 份本机真实对话全部返回 `None` 并回退为纯文本切片，把 `transcript.jsonl` 连同同目录 `transcript_full.jsonl`（4× 体积原始 JSON 与工具输出）全部灌入向量库。
  2. **【P0】4 处中文静默劣化**：① 默认 `minilm` 仅英文；② `mempalace/lexical.py#L9-L23` 用 `re.compile(r"\w{2,}", re.UNICODE)` 且 `sqlite_exact.py#L2015,L1636-L1639` 直接往 FTS5 默认分词器塞原文，连续汉字被当成整句单 Token 且未引号转义，导致中文 BM25 与 FTS5 近乎失效；③ `general_extractor.py#L32-L170` 五类抽取；④ `fact_checker.py#L47-L53` 矛盾检测及 `entities.py#L1-L34` 结构化实体抽取全部基于英文正则/ASCII 边界。
  3. **【P1】官方插件默认 47 工具 + 500ms 唤醒超时**：`plugins/mempalace/mcp_config.json#L1-L7` 默认挂 `mempalace-mcp`（47 工具），`wake-hook.mjs#L81-L95` 每次冷启 Python + ChromaDB 设 500ms 硬上限且用已弃用的 `ephemeralMessage`，极易超时静默跳过。
  4. **【P1】AAAK 压缩与高噪场景退化**：`docs/HISTORY.md#L85-L100` 证实 AAAK 在 LongMemEval 掉 **12.4pp**（`96.6%→84.2%`）且短文 Token 不减反增（`66→73`）；`benchmarks/BENCHMARKS.md#L705` 显示 `MemBench noisy`（干扰项）仅 `43.4%`，不能替代高信噪比人工精选规则。
  5. **【P2】默认硬编码 `~/.mempalace/` 落盘（`mempalace/paths.py#L32-L54`）**：`state_home()` 与 `state_str()` 无独立 env 覆盖，会把状态、缓存和实体注册表写进主目录而非外置工作盘。

## 可复用的模块或设计模式

- **如何迁移到未来项目（本机落地最佳实践）**：
  - 放弃官方插件裸装与 AAAK，选用 **`sqlite_exact` + `embeddinggemma`（CPU）+ `mempalace-light-mcp`（3 工具）**；
  - 打 3 个最小补丁：① `lexical.py` + `sqlite_exact.py` 加 **CJK 2-gram 预分词写入 `docs_fts`**（保 `documents` 原文不变）并给 FTS5 查询词加双引号；② `normalize.py` + `convo_miner.py` 补 `_try_antigravity_jsonl()`（剥 `<USER_REQUEST>`/`<ADDITIONAL_METADATA>` 只留用户原话与 `PLANNER_RESPONSE.content`）且拒绝原始 JSON 回退；③ `paths.py` 支持 `MEMPALACE_STATE_HOME` 全量重定向至外置盘；
  - 用 **Node.js `SessionStart` 钩子读预编译 `L0+L1+KG` Markdown 缓存（`<10ms` 零 Python）**替代 500ms 冷启唤醒。
- **关联 Pattern**：详见 [PLAYBOOK.md](../PLAYBOOK.md)（待同类记忆架构笔记累积后提炼独立 Pattern）。
