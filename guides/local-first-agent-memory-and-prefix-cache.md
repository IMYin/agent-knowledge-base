---
title: "本地优先 Agent 记忆系统与前缀缓存架构：无损原话、双向图谱与 CJK/AGPL 护栏"
date: 2026-12-03
domain: "agent"
tags:
  - agent-memory
  - prefix-caching
  - mcp
  - knowledge-graph
  - sqlite-fts5
  - cjk
summary: "对比三类本地优先 Agent 记忆实现（无损原话 SQLite 宫殿、Obsidian 双向图谱 MCP、纯 Markdown 多宿主技能库），厘清静态前缀缓存与动态检索的数学边界，并沉淀中文分词、AGPL 合规与低延迟唤醒配置护栏。"
summary_en: "Compares three local-first agent memory architectures (verbatim SQLite palace, Obsidian wikilink graph MCP, pure-Markdown vault), formalizes static prefix-cache vs dynamic MCP trade-offs, and defines CJK/AGPL guardrails."
visibility: "public"
---

# 本地优先 Agent 记忆系统与前缀缓存架构：无损原话、双向图谱与 CJK/AGPL 护栏

> [Overview (EN)](../README.md) · [总览 (中文)](../README.zh-CN.md) · [Engineering Playbook](../PLAYBOOK.md) · [本地记忆与缓存模式](../patterns/local-agent-memory-second-brain-and-prefix-caching.md)

为编程 Agent 构建跨会话长期记忆时，常见两类极端失误：一是把数十万字的笔记与规则一股脑塞进系统提示词以期蹭到模型厂商的隐式前缀缓存，结果跨越 `>150K` 首字延迟悬崖且在任意写入后击穿整段缓存；二是不读源码盲目安装“第二大脑”仓库，导致将纯 Markdown 技能包错配为 MCP Server、中文检索静默失效、或是误引入传染性开源协议与隐蔽遥测出网。

---

## 核心选型与工程边界

1. **瘦静态前缀 + 按需检索（混合黄金架构）**
   - **静态前缀层（`<= 10K` 字符，严禁动态时间戳）**：仅保留高信噪比全局约束与预编译稳定快照（`L0` 核心身份 + 精选 `L1` 指针 + 活跃图谱），确保在任意付费 API 上稳吃高达 `95%` 的隐式前缀缓存折扣，同时用纯 Node.js 启动钩子在 `<10ms` 内完成注入（避免每次开窗冷启动 Python + 向量库超时）。
   - **动态检索层（轻量 MCP / CLI 追加到上下文尾部）**：海量历史原话与跨笔记关联绝不前置硬塞，而是按需通过 3 工具 PQL 窗口（如 `mempalace-light-mcp` 将 `47` 个工具折叠为 `3` 个）或按需懒加载图谱接口拉取局部片段，并与主体会话共享 `<stored-memory-{sha256[:16]}>` 防注入边界。
2. **无损原话优先于写入期摘要**
   - 实践与基准测试表明，写入期强行做 LLM 有损压缩（如 AAAK 压缩在 LongMemEval 掉 `12.4pp`）既损失关键参数又可能拉高短文本 Token；更稳健的模式是**保留对话原话与实体双层档案（顶部可变 `Compiled Truth` + 底部只追加 `Append-Only Timeline`）**，辅以 `supersede()` 时间线作废标记与 `last_verified` 定期探活。
3. **中文（CJK）检索、许可证与出网防坑四条硬护栏**
   - **中文检索防失明**：默认英文向量模型（如 `minilm`、`bge-small-en-v1.5`）及英文正则分词会导致中文语义与 BM25 近乎失效；必须换用多语向量（如 CPU `embeddinggemma` 或 `multilingual-e5-small`，macOS Apple Silicon 禁用 `CoreMLExecutionProvider` 防 `NaN`），并在 FTS5 中引入 **Unigram + Bigram (`1+2` N-gram) 辅列与布尔子句拆解**。
   - **开源许可证与本地静默行为核查**：`basic-memory` 采用强传染性 **`GNU AGPL-3.0-or-later`** 且默认开启 CLI Umami 埋点、PyPI `auto_update` 以及同步时原地改写用户 Markdown Frontmatter（需显式配置 `BASIC_MEMORY_NO_PROMOS=1`、`auto_update=false`、`ensure_frontmatter_on_sync=false` 并锁定 `BASIC_MEMORY_PROJECT_ROOT`）。
   - **区分“真 MCP 服务端”与“纯 Markdown 技能仓”**：`COG-second-brain` 源码含 43 个技能与大量 `.md` 规则（约 533 KB）但 **`0` 个 MCP Server 实现**，切勿直接写入 `mcp_config.json` 或全仓导入；单拆其 `slop-gate` 扫描器、`memory-hygiene` 与双层 People CRM 即可。
   - **防数据误提交**：借用 Markdown Vault 骨架时，第一步即将个人笔记目录写入 `.gitignore` 并用环境变量把状态目录重定向至受控工作区。

---

## 相关开源项目与架构对比

| 开源仓库 | 架构范式与工具面 | 许可证 | 源码级核心发现 | 源码剖析 |
|---|---|---|---|---|
| `MemPalace/mempalace` | 无损原话 SQLite/Chroma 宫殿 + 3 工具 PQL 轻窗口 + 时态 KG（完全离线零遥测） | MIT | L0–L3 渐进加载与防注入哈希封条设计扎实；需按宿主补对话日志解析器与 CJK 2-gram FTS5 / 多语嵌入补丁 | [MemPalace__mempalace.md](../repos/MemPalace__mempalace.md) |
| `basicmachines-co/basic-memory` | 纯文本 Obsidian 双向 `[[wikilink]]` 唯一真相源 + SQLite 图谱 + 17 工具 FastMCP | AGPL-3.0 | 内置 `script_ngrams` 免外挂实现 CJK 单/双字 FTS5 索引；需防默认英文向量、静默改写 Frontmatter 与出网升级 | [basicmachines-co__basic-memory.md](../repos/basicmachines-co__basic-memory.md) |
| `huytieu/COG-second-brain` | 纯 Markdown Obsidian+Git Vault + 43 技能/10 子代理多宿主插件包（无 MCP Server） | MIT | `slop-gate` 确定性文风拦截、`Compiled Truth + Timeline` 双层档案与 `cog-update.sh` 升级值得单拆；整仓存在膨胀与配置泄漏 | [huytieu__COG-second-brain.md](../repos/huytieu__COG-second-brain.md) |

---

## 关联工程模式

- [本地优先 Agent 记忆架构、Obsidian 知识图谱与前缀缓存选型模式](../patterns/local-agent-memory-second-brain-and-prefix-caching.md)
