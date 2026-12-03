---
title: "basicmachines-co/basic-memory"
date: 2026-12-03
repo: "basicmachines-co/basic-memory"
commit: "9a99b36"
tags:
  - agent-memory
  - knowledge-graph
  - markdown
  - obsidian
  - mcp
  - sqlite
  - fts5
  - sqlite-vec
  - cjk
summary: "本地优先 Markdown 双向知识图谱与 MCP 记忆引擎（AGPL-3.0）：以 markdown-it 插件将笔记、观测、双链关系与 @effective 时态断言投影至 SQLite/Postgres 图谱，配 17 工具 FastMCP、应用层 CJK script_ngrams FTS5 与 sqlite-vec 混合检索；默认英文向量模型及 CLI Umami/自动更新出网需按需关闭。"
domain: "agent"
verdict: "双向Markdown图谱扎实，默认英文向量与AGPL需防"
summary_en: "AGPL-3.0 Markdown knowledge graph & 17-tool MCP server with CJK script_ngrams FTS5, sqlite-vec hybrid search, and watchfiles sync."
visibility: "public"
---

# basicmachines-co/basic-memory

> 仓库地址：https://github.com/basicmachines-co/basic-memory · 审计版本：`basicmachines-co/basic-memory@9a99b36` · 审计日期：2026-12-03

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Claude Desktop / Claude Code / Codex / Cursor 等多宿主 AI Agent 与 Obsidian 用户的本地优先语义知识库（`pyproject.toml#L1-L10`, `src/basic_memory/mcp/server.py#L231-L257`）。将人类可直接编辑的纯文本 Markdown 文件夹作为唯一真相源（Source of Truth），通过实时监听双向投影到 SQLite（本地）或 PostgreSQL（云端/多租户）关系图谱与混合检索索引。
- **相比常规做法解决的关键痛点**：
  1. **消除黑盒向量库锁定与人机割裂**：与纯向量记忆库不同，笔记正文、YAML Frontmatter、`- [category] 事实 #tag (context)` 观测与 `- relation_type [[Target]]` 显式关系均以标准 Markdown 落盘，天然可在 Obsidian 中可视化编辑与 Git 版本管理（`src/basic_memory/markdown/plugins.py#L375-L470`）。
  2. **解决多步图谱上下文组装与跨会话延续**：通过 `memory://` 规范化 URI（支持精确 permalink 与 `*` 通配符）与数据库递归 CTE，在单次 `bm_context` 调用中完成 1–5 跳有向/入向关系遍历与观测聚合（`src/basic_memory/services/context_service.py#L175-L401`）。
  3. **兼顾非分词语言（CJK/泰/韩等）词法召回与本地向量检索**：在应用层独立构建 `script_ngrams` 辅索引列绕开 SQLite/Postgres 原生分词器短板，并与 `sqlite-vec` + `FastEmbed` ONNX 向量检索通过 `max(vec, fts) + 0.3 * min(vec, fts)` 融合打分（`src/basic_memory/repository/script_ngrams.py#L111-L155`, `src/basic_memory/repository/search_reader.py#L329-L375`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python 3.12+；核心栈含 `FastMCP==4.2.6` + `mcp>=2,<3`、`FastAPI==0.162.0`（本地 MCP 通过进程内 `ASGITransport` 调用）、`SQLAlchemy>=2.0` + `aiosqlite` / `asyncpg` + `Alembic`、`markdown-it-py` + `python-frontmatter`、`watchfiles>=1.0.4`（Rust 后端文件监听）、`fastembed>=0.9.1` + `sqlite-vec>=0.1.6`、`pathspec`、`filelock`、`logfire`（`pyproject.toml#L6-L84`）。可选 extras 支持 `litellm`、`milvus`、`redis`、`pdf`（`pdf-inspector`）与 `documents`（`markitdown`）。
- **开源协议**：**GNU AGPL-3.0-or-later**（`LICENSE#L1-L40`, `pyproject.toml#L7`）——注意其强网络传染条款，若基于其修改并作为网络服务对外托管，需公开完整修改源码。
- **关键目录树与职责划分**：
  - `src/basic_memory/markdown/`：`entity_parser.py`、`plugins.py`（观测/关系/代码跨度屏蔽）、`temporal_qualifier.py`（`@effective[...]` 时态断言）、`sections.py`（标题字节偏移切片）与 `path_links.py`。
  - `src/basic_memory/models/`：`knowledge.py`（`Entity`、`NoteContent`、`NoteFileVacate`、`NoteSection`、`Observation`、`MemoryTimeIndex`、`Relation`）与 `search.py`（SQLite FTS5 / Postgres `tsvector` / `sqlite-vec` DDL）。
  - `src/basic_memory/index/` & `src/basic_memory/indexing/`：`watch_service.py`、`local_watch.py`、`batch_indexer.py`、`file_indexer.py`、`note_content_reconciler.py`（双向同步、防幽灵移动、增量校验与 Frontmatter 回写）。
  - `src/basic_memory/repository/`：`script_ngrams.py`、`sqlite_search_query.py`、`sqlite_search_repository.py`、`sqlite_vec_index.py`、`fastembed_provider.py`、`search_reader.py`（双通道词法+向量混合检索与可选 Cross-Encoder 重排）。
  - `src/basic_memory/mcp/`：`server.py`、`async_client.py`（本地 ASGI vs 云端代理路由）、`project_context.py` 与 `tools/`（17 个 `bm_*` MCP 工具）。
  - `src/basic_memory/services/`：`context_service.py`（递归 CTE 图遍历）、`link_resolver.py`（多级回退链接解析）、`file_service.py`（原子写与路径边界校验）。
  - `src/basic_memory/cli/` & `src/basic_memory/telemetry.py`：CLI 入口、`analytics.py`（Umami 漏斗埋点）、`auto_update.py` 与 `commands/cloud/`（rclone/WebDAV/OAuth 云同步）。

## 核心实现源码级剖析（附文件路径与行号）

### 1. Markdown-First 双向同步引擎、Obsidian 兼容与图谱模型

- **双插件 AST 解析与反误伤护栏**（`src/basic_memory/markdown/entity_parser.py#L31,L176-L210,L283-L444`, `src/basic_memory/markdown/plugins.py#L16-L140,L167-L373,L375-L470`）：
  - `MarkdownIt().use(observation_plugin).use(relation_plugin)` 解析正文。观测解析 `is_observation()` 显式过滤 GFM/Obsidian 任务框 `[ ]`/`[x]`/`[-]` 及扩展单字符标记 `[/]`/`[>]`/`[?]`/`[X]`（`_is_task_marker_category` `#L31-L41`）、逐字稿时间戳 `[00:00:11]`（`_TIMESTAMP_CATEGORY` `#L16-L17`），并在 `observation_rule()` 追踪 `blockquote_depth` 跳过引用块内文本，避免将 Obsidian Callout `> [!info]` 误建为 `!info` 观测（`#L384-L404`）。
  - 观测支持 `[category] 内容 #tag (context)` 与 SPEC-82 `@effective[start,end)` 有效时间限定符，先剥离时间限定符再剥离末尾 `(context)` 防止右括号冲突（`#L106-L120`），并投影至 `memory_time_index` 表按定宽 ISO 字符串做跨数据库词典序时间区间过滤（`src/basic_memory/models/knowledge.py#L546-L649`）。
  - 关系解析先借用独立 `MarkdownIt` 扫描行内代码跨度 `_inline_code_spans()` 屏蔽反引号内的 `[[...]]`（`#L167-L195`），再区分列表项显式关系（`- type [[Target]] (context)`，拒绝带后续散文尾部的句子以防吞掉同一行其他双链，`#L255-L311`）与任意正文内联双链 `[[Target|Alias]]`（映射为 `links_to`，支持嵌套/反斜杠转义，`#L329-L372`）；普通 Markdown 相对路径链接同样抽取为 `links_to`（`entity_parser.py#L189-L195`）。
  - YAML Frontmatter 用 `frontmatter.parse()` 而非 `loads()` 避免 `content`/`handler` 保留键崩溃，并做 `normalize_frontmatter_metadata()`（日期转 ISO、数值/布尔转字符串），且支持 `bm_parse_semantics: false` 跳过不可信文档（如原始 PDF 抽取）的语义投影（`entity_parser.py#L319-L382`）。
- **SQLite 图谱表结构与双向一致状态机**（`src/basic_memory/models/knowledge.py#L54-L357,L436-L540,L652-L717`）：
  - 核心 7 表：`entity`（含 `external_id` UUID、`permalink`、`file_path_key` / `file_path_permalink` 跨大小写/NFC 冲突键、`checksum` + `sync_checksum` 防同步回写循环、`embedded_checksum` 追踪向量新鲜度）、`note_content`（含 `db_version`/`file_version` 与 `file_write_status` 5 态机）、`note_file_vacate`（DB-first 移动后的源路径墓碑，防止滞后文件被重新索引为幽灵副本）、`note_section`（正文相对行号与 UTF-8 字节偏移，供 `bm_read` 分节/按行读取）、`observation`（含 `duplicate_index` 与超 200 字 SHA-256 截断防 Postgres B-Tree 2704B 溢出）、`memory_time_index`、`relation`（`from_id` `CASCADE` 而 `to_id` `ON DELETE SET NULL`，保留未解析前向引用与断链健康状态）。
- **文件监听与增量索引管线**（`src/basic_memory/index/watch_service.py#L114-L448`, `src/basic_memory/index/local_watch.py#L87-L160`, `src/basic_memory/indexing/batch_indexer.py#L435-L500`）：
  - `WatchService` 使用 `watchfiles.awatch(recursive=True)` 监听多项目目录，通过 `local_watch_path_is_observable()` 自动屏蔽任意隐藏目录/文件（如 `.obsidian/`、`.git/`）和 `.tmp` 文件（`local_watch.py#L87-L104`），并按目录深度由深到浅路由嵌套项目且加载 `.gitignore`（`#L127-L160`）。
  - 批索引受 `index_batch_max_files=32` / `8MB` / `index_parse_max_concurrent=8` 限流（`config_models.py#L560-L583`）。**关键双向写回行为**：`batch_indexer.py#L456-L488` 在发现 Markdown 缺少 Frontmatter 或缺少规范 `permalink` 时，默认会**自动原子改写磁盘原文件**（`ensure_frontmatter_on_sync=True`，注入 `permalink`/`title`/`type`），并将改写前哈希存入 `sync_checksum` 防止触发死循环。
- **`memory://` URI 与多级链接解析**（`src/basic_memory/schemas/memory.py#L25-L134`, `src/basic_memory/services/link_resolver.py#L33-L200`, `src/basic_memory/utils.py#L110-L210`）：
  - `normalize_memory_url()` 统一补全 `memory://` 前缀并校验非法字符（保留 `*` 通配符）。`generate_permalink()` 在 NFC 归一化后显式保留中文/CJK 字符（仅移除全角标点并在中英交界插连字符，`utils.py#L158-L208`）。
  - `LinkResolver` 按 6 级优先级解析：`external_id` UUID → 精确 permalink → 精确标题 → 精确路径 → 补 `.md` / 下划线-连字符别名 → 模糊搜索回退；对破坏性编辑/移动启用 `strict=True`，重名标题直接抛 `AmbiguousIdentifierError` 拒绝猜测（`link_resolver.py#L61-L76,L119-L200`）。

### 2. MCP Server 实现：17 工具清单、图谱遍历、混合检索与多库隔离

- **MCP 工具全量盘点与 MemPalace 3 工具对比**（`src/basic_memory/mcp/tools/__init__.py#L9-L50`, `src/basic_memory/mcp/server.py#L34-L45,L114-L117,L259-L268`）：
  - 1.0 稳定工具面通过 FastMCP 注册共 **17 个工具**（含默认隐藏的 `bm_project_delete`，即默认暴露 **16 个**），外加 **4 个 MCP Prompt** 与 **4 个 MCP Resource**（含 `memory://man` 手册与可选 `serve_skills` 笔记技能）。全部工具清单：
    - 笔记 CRUD（5）：`bm_read`、`bm_write`、`bm_edit`、`bm_move`、`bm_delete`
    - 导航与图谱（4）：`bm_context`、`bm_list`、`bm_find`、`bm_man`
    - 检索（1）：`bm_search`（22 个参数，聚合全文/语义/混合/标题/permalink/单笔记 grep/Frontmatter 过滤/时态过滤/多项目搜索）
    - 项目与近期动态（4）：`bm_project_list`、`bm_project_create`、`bm_project_delete`（默认由 `Visibility(False)` 隐藏）、`bm_recent`
    - Schema 校验（3）：`bm_schema_validate`、`bm_schema_infer`、`bm_schema_diff`
  - **Schema Token 开销实测对比**：统计 17 个工具源码参数定义与描述共 **121 个参数**、`18,726` 字符（仅源码签名与 docstring 约 **~4,680 tokens**，展开 JSON Schema 后约 5.5K–7K tokens，远高于 [MemPalace](./MemPalace__mempalace.md) `mempalace-light-mcp` 的 3 工具 PQL 折叠方案 ~800–1,200 tokens，但显著小于 MemPalace 全量 47 工具目录）。此外 `BASIC_MEMORY_INSTRUCTIONS` 额外注入 ~350 tokens 系统指令，且通过 4 层中间件统一处理客户端标识、结构化错误与缺失项目拒绝（`server.py#L231-L268`）。
- **图谱遍历 `bm_context` 深度与时间窗口**（`src/basic_memory/mcp/tools/context.py#L177-L310`, `src/basic_memory/services/context_service.py#L175-L814`, `src/basic_memory/schemas/memory.py#L12-L22`）：
  - `depth` 范围 `1–5`（默认 `1`，上限 `MAX_CONTEXT_DEPTH=5`），`since` 默认 `"7d"`，`max_related` 上限 `100`，支持 `compact=True` 跳过观测加载与正文输出。
  - SQLite 与 Postgres 均采用 `WITH RECURSIVE entity_graph` 递归 CTE 直接查 `entity` + `relation` 表绕开 FTS 虚表（`context_service.py#L518-L814`）；每 1 跳拆成「关系行 + 实体行」2 步（`max_depth = max_depth * 2`），用逗号分隔的 `entity_path`（SQLite 用 `instr()`、Postgres 用 `position()`）防止环路死循环。
- **检索后端架构与 CJK/FTS5 深度核验**（`src/basic_memory/models/search.py#L136-L169`, `src/basic_memory/repository/script_ngrams.py#L19-L155`, `src/basic_memory/repository/sqlite_search_query.py#L88-L335`, `src/basic_memory/repository/sqlite_vec_index.py#L34-L160`, `src/basic_memory/repository/search_reader.py#L83-L90,L329-L385`）：
  - **三模式混合检索**：支持 `text`（FTS5 BM25，title 权重 `5.0`）、`semantic`/`vector`（`sqlite-vec` `vec0` 虚表，单次上限 `4096` 邻居，L2 转余弦 `1 - d²/2`，默认门槛 `semantic_min_similarity=0.55`）与默认 `hybrid`（非 RRF，而是归一 BM25 后按 `max(vec, fts) + 0.3 * min(vec, fts)` 融合，可选本地 `FastEmbed` Cross-Encoder 重排）。
  - **CJK FTS5 实况（亮点 + 边界陷阱）**：
    1. FTS5 虚表使用 `tokenize='unicode61 tokenchars 0x2F'` + `prefix='1,2,3,4'`，单靠它无法切分连续中文；但 Basic Memory 在写入与查询两侧都内置了应用层 **`script_ngrams` 辅通道**（覆盖 CJK 统一汉字及扩展 A/G-H、日文假名、韩文 Hangul、泰/老/藏/缅/高棉文）：写入期 `build_script_ngrams()` 输出「单字 Unigram + 连续 Bigram」并以 `bm_script_boundary` 隔离；查询期 `analyze_script_query()` 将自然语言查询拆分为 `word_text` 与有序 `gram_phrases`，在 SQLite 中编译为 `search_index MATCH (:text || :script_text)` 的短语精确匹配，**常规中文词法检索开箱即用，远胜裸 FTS5 方案（如未打补丁的 MemPalace）**。
    2. **两个隐蔽中文坑**：① `analyze_script_query()` 遇到包含 `"` 或 `AND`/`OR`/`NOT` 布尔运算符的查询时直接放弃 `gram_phrases` 回落到 `word_text`（`script_ngrams.py#L128-L134`），导致**带引号或布尔运算的中文查询瞬间退化为 `unicode61` 整句匹配失效**；② 默认本地语义模型是 **`BAAI/bge-small-en-v1.5`**（纯英文，384 维，`config_models.py#L292-L295`, `fastembed_provider.py#L40-L58`），默认重排模型是 **`jinaai/jina-reranker-v1-tiny-en`**（纯英文，`config_models.py#L60`），在中文语料下默认 `hybrid` 模式的向量通道近似噪声，必须手动切换多语模型（如 `intfloat/multilingual-e5-small` 或自定义 OpenAI-compat 端点）。
- **多项目 / 多 Vault 隔离机制**（`src/basic_memory/mcp/project_context.py#L138-L180`, `src/basic_memory/cli/commands/mcp.py#L108-L118`, `src/basic_memory/services/context_service.py#L115-L128,L446-L457`）：
  - 单 SQLite 库（默认 `~/.basic-memory/memory.db`，可通过 `BASIC_MEMORY_CONFIG_DIR` 全量重定向至外置盘，`config_models.py#L63-L101`）按 `project_id` 逻辑隔离；`sqlite-vec` 通过 `partition key` 按 `project_id` 分区。
  - MCP 工具要求显式传 `project` 参数（不记忆上一次会话项目），解析优先级 `BASIC_MEMORY_MCP_PROJECT` 环境变量（单库硬锁）→ 显式参数 → `default_project`。注意本地模式 `ContextService` 默认 `cross_project_traversal=True`（允许图遍历顺着显式跨库链接进入其他本地项目），云端多租户模式关闭。

### 3. 本地 vs 云端边界、认证、遥测与安全审计

- **本地 vs 云端路由与凭据**（`src/basic_memory/mcp/async_client.py#L61-L115,L298-L402`, `src/basic_memory/config_models.py#L141-L157,L660-L717`）：
  - 每个项目独立配置 `mode: local | cloud`。`local` 走进程内 `LocalASGIClient(ASGITransport(app=fastapi_app))` 零端口暴露；`cloud` 走 `https://cloud.basicmemory.com/proxy`（Bearer 鉴权优先 `bmc_` API Key，其次 AuthKit OAuth JWT，配置文件强制 `0o600` / 目录 `0o700` 权限，`config_models.py#L26-L42`）。HTTP/SSE MCP 传输强制锁定 `BASIC_MEMORY_FORCE_LOCAL=true`（`cli/commands/mcp.py#L90-L95`）。
- **实测遥测与默认出网行为（非完全离线！）**：
  - **Logfire**：默认关闭（`logfire_enabled=False`, `logfire_send_to_logfire=False`，`config_models.py#L213-L220`, `telemetry.py#L37-L52`）。
  - **CLI Umami 埋点（默认开启）**：`src/basic_memory/cli/analytics.py#L28-L114` 内置 `https://api-gateway.umami.dev` 与写死的站点 ID，触发云推广或登录漏斗事件时用**非守护线程**同步等待最多 3 秒发送请求；需显式设置 `BASIC_MEMORY_NO_PROMOS=1` 关闭。
  - **后台静默自动升级（默认开启）**：`config_models.py#L693-L702` 默认 `auto_update=True`（间隔 86400s）；每次以 `stdio` 启动 MCP Server 时会在后台线程访问 PyPI JSON API 并自动执行 `uv`/`brew` 升级（`cli/commands/mcp.py#L119-L127`, `cli/auto_update.py#L124-L136`）。严格离线/可复现环境需显式关闭 `auto_update=false`。
  - **首次向量模型拉取**：`FastEmbed` 首次加载会从 HuggingFace 下载 ONNX 权重至 `<data_dir>/fastembed_cache`（支持 `FASTEMBED_CACHE_PATH` 离线预置，并禁用 ONNX CPU memory arena 防止长驻进程泄漏数十 GB 内存，`fastembed_provider.py#L89-L102`）。
- **安全边界实况**：
  - **路径穿越与符号链接逃逸**：`utils.py#L958-L1035` 的 `valid_project_path_value()` + `resolve_path_within_root()` 严格拦截 `..`、Windows 尾随空格/点伪装（`.. `）、绝对路径、控制字符与符号链接逃逸（含 Python 3.12 循环链接 `RuntimeError`），并在 MCP 写入/移动、API 路由、物化器与导入器多点强制校验。
  - **SQL 注入**：FTS5、Frontmatter 元数据过滤（`metadata_filters.py#L21,L59-L71` 白名单正则 `^[A-Za-z0-9_-]+(\.[A-Za-z0-9_-]+)*$`）全部参数化绑定；`context_service.py#L417,L481` 对 `entity_id_values` 使用字符串拼接而非 `expanding` bindparam，虽仅来源于数据库整型 ID 暂无外部注入路径，但属于可收紧的防御深度缺口。
  - **两处部署级高风险面**：① `streamable-http` / `sse` 传输**无任何入站认证**（`cli/commands/mcp.py#L57-L63,L156-L176`），绑定非 loopback 时任意网络可达者可直接读写删笔记（loopback 默认开启 FastMCP `host_origin_protection="auto"` 防 DNS rebinding）；② `project_root` 默认为 `None`（`config_models.py#L655-L658`），未配置 `BASIC_MEMORY_PROJECT_ROOT` 时 MCP 工具 `bm_project_create` 可在宿主任意路径建库。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **应用层 `script_ngrams` 辅索引列**：不依赖 SQLite 第三方 ICU/jieba 扩展或 Postgres 分词插件，仅靠纯 Python 生成 Unigram+Bigram 并以哨兵词隔离，在双数据库上实现一致的 CJK/多语子串短语检索。
  - **防误伤的 Obsidian 兼容解析**：显式跳过引用块 Callout、时间戳、扩展任务框、反引号行内代码双链，并用 `NoteFileVacate` 墓碑 + `sync_checksum` 解决移动重索引与回写震荡。
  - **ONNX 损坏缓存精准自愈与内存防漏**：`fastembed_provider.py#L94-L195` 关闭 `enable_cpu_mem_arena` 避免长驻 MCP 内存膨胀，并按 HuggingFace revision 粒度检测残缺快照自动清理重下。
  - **破坏性能力默认收口**：`bm_project_delete` 默认通过 FastMCP `Visibility` 隐藏，`serve_skills` 默认关闭防止 Agent 自写提示注入技能，`bm_write` 默认 `overwrite=False` 且支持乐观锁 `expected_checksum`。
- **局限、隐含假设与潜在坑点**：
  1. **【P0】默认语义与重排模型全英文**：开箱 `bge-small-en-v1.5` + `jina-reranker-v1-tiny-en` 在中文知识库上向量相似度失真，且中文查询一旦包含 `AND`/`OR`/`NOT` 或引号会绕过 `script_ngrams`。
  2. **【P1】同步默认原地改写用户 Markdown**：`ensure_frontmatter_on_sync=True` 与强制写入 `permalink` 会修改未带 Frontmatter 的 Obsidian 笔记或 Git 仓库内 `.md` 文件，制造意外 `git diff` 噪音。
  3. **【P1】AGPL-3.0 强传染协议 + 默认出网静默升级/Umami**：商用 SaaS 二开受 AGPL 约束；本地 `stdio` MCP 默认自动检查升级并触发 CLI Umami 埋点，离线/受控环境需额外配置 `BASIC_MEMORY_NO_PROMOS=1` 与 `auto_update=false`。
  4. **【P2】MCP 16–17 工具 Schema 上下文较重**：相比 3 工具 PQL 折叠架构多占 ~4K–5K tokens 上下文；且 `sqlite-vec` 依赖 Python 编译期启用 `enable_load_extension`（macOS 系统 Python 常见不可用，会静默降级为纯关键词检索，`sqlite_vec_index.py#L87-L106`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - **中文 SQLite FTS5 零扩展方案**：直接复用 `script_ngrams.py`（Unigram + Bigram + `bm_script_boundary` 哨兵 + 短语 MATCH）补齐单机 SQLite/MemPalace 的中文检索短板，同时补上「布尔表达式拆分每个子词各自走 `script_ngrams`」以修复布尔查询退化。
  - **Markdown-Graph 混合存储落地配置**：若本机或 Obsidian Vault 接入 Basic Memory，建议显式锁定 `BASIC_MEMORY_CONFIG_DIR` 到外置盘、设 `BASIC_MEMORY_PROJECT_ROOT` 限制建库范围、关 `auto_update=false` 与 `BASIC_MEMORY_NO_PROMOS=1`，并将 `semantic_embedding_model` 换为多语 ONNX 模型或本地 Ollama/TEI 端点；对 Git 管理的只读文档仓审慎开启（防止自动注入 Frontmatter）。
  - **FastMCP 安全收敛模式**：借鉴 `Visibility` 动态隐藏高危工具、`host_origin_protection="auto"` 防本机 DNS rebinding、`expected_checksum` 乐观并发编辑锁与 `resolve_path_within_root` 防符号链接逃逸。
