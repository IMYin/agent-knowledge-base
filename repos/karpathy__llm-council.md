---
title: "karpathy/llm-council"
date: 2026-11-29
repo: "karpathy/llm-council"
commit: "92e1fcc"
tags:
  - llm-council
  - multi-model-orchestration
  - peer-review
  - openrouter
  - fastapi
  - sse-streaming
  - eval-bias
summary: "Andrej Karpathy 开源的极简三阶段多模型评议 Web 应用（FastAPI + React + OpenRouter）。核心模式是 Stage 1 并发采集多模型首轮答案 → Stage 2 匿名标签（Response A/B/C...）交叉评审并正则抽取 FINAL RANKING: 计算平均名次 → Stage 3 由 Chairman 汇总定稿。源码审计揭示多处生产化关键细节：Stage 2 未做位置洗牌也未剔除自评、Stage 3 主席其实能看见 Stage 1 模型原名却拿不到 label_to_model、/message/stream 缺少全败早退守卫、SSE 客户端按单次 read 分行易在跨块 JSON 时丢事件，以及 metadata 未落盘导致刷新页面后 Stage 2 匿名反解与榜单消失。"
domain: "agent"
verdict: "三阶段匿名评议藏多处坑：未洗牌未剔自评且主席能见原名"
summary_en: "Karpathy's 3-stage LLM council (FastAPI + React + OpenRouter); audit flags missing Stage 2 shuffling/self-eval filter and Stage 3 name leaks."
visibility: "public"
---

# karpathy/llm-council

> 仓库地址：https://github.com/karpathy/llm-council · 审计版本：`karpathy/llm-council@92e1fcc`（提交日期 2025-11-22） · 审计日期：2026-11-29

## 定位与解决的真问题

- **核心定位与目标用户**：一个本地运行的轻量级多 LLM 并行问答与匿名互评工作台，面向希望把单一模型问答升级为“跨厂商模型委员会（Council）+ 主席综合裁决”的开发者与重度用户。
- **相比常规做法解决的关键痛点**：
  1. **消除盲从单一供应商的视角盲区**：通过 OpenRouter 统一网关并发向多个异构模型发问（`backend/config.py#L12-L23`），在同一界面分 Tab 并排对照原始回答（`frontend/src/components/Stage1.jsx#L12-L35`）。
  2. **去身份标签的交叉互评**：在 Stage 2 将各模型首轮回答脱敏为 `Response A / B / C...`，让模型在不知道作者的前提下先逐条写评语再给出 `FINAL RANKING:`，并用前端客户端反解恢复可读性（`backend/council.py#L49-L93`、`frontend/src/components/Stage2.jsx#L5-L15`）。
  3. **多源信息压缩为单一结论**：Stage 3 由指定的 `CHAIRMAN_MODEL` 同时阅读全部首轮答复与互评意见后产出最终综合答案（`backend/council.py#L115-L174`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：
  - 后端（`pyproject.toml#L1-L13`、`.python-version#L1`）：Python `>=3.10`、`fastapi>=0.115.0`、`uvicorn[standard]>=0.32.0`、`httpx>=0.27.0`、`python-dotenv>=1.0.0`、`pydantic>=2.9.0`，由 `uv` 管理。
  - 前端（`frontend/package.json#L12-L27`）：React `^19.2.0`、`react-dom` `^19.2.0`、`react-markdown` `^10.1.0`、Vite `^7.2.4`。
  - 外部服务与存储：OpenRouter Chat Completions API（`backend/config.py#L23`），本地 JSON 文件目录 `data/conversations/`（`backend/config.py#L26`）。
- **关键目录树与职责划分**（`karpathy/llm-council@92e1fcc` 全仓 39 个文件）：
  - `backend/config.py`（26 行）：加载 `.env` 中的 `OPENROUTER_API_KEY`，硬编码 `COUNCIL_MODELS`（`openai/gpt-5.1`、`google/gemini-3-pro-preview`、`anthropic/claude-sonnet-4.5`、`x-ai/grok-4`）、`CHAIRMAN_MODEL`（默认亦为 `google/gemini-3-pro-preview`）、API URL 与 `DATA_DIR`。
  - `backend/openrouter.py`（79 行）：`query_model`（单模型异步 POST）与 `query_models_parallel`（`asyncio.gather` 并发扇出）。
  - `backend/council.py`（335 行）：三阶段核心编排（`stage1_collect_responses`、`stage2_collect_rankings`、`stage3_synthesize_final`）、正则排名解析（`parse_ranking_from_text`）、聚合均位次（`calculate_aggregate_rankings`）、标题生成与 `run_full_council`。
  - `backend/main.py`（199 行）：FastAPI 应用、CORS 中间件、同步 `/message` 与 SSE `/message/stream` 端点，默认监听 `0.0.0.0:8001`。
  - `backend/storage.py`（172 行）：按 `<conversation_id>.json` 读写会话元数据与消息列表。
  - `frontend/src/`：`api.js`（REST + `fetch` ReadableStream SSE 解析）、`App.jsx`（会话状态与三阶段渐进 UI 状态机）、`components/ChatInterface.jsx`、`Sidebar.jsx`、`Stage1.jsx`、`Stage2.jsx`、`Stage3.jsx`。
  - 辅助文件：`start.sh`（并行拉起 `8001` 后端与 `5173` 前端）、根目录 `main.py`（`uv init` 遗留占位脚本，未接入业务）；此外 `CLAUDE.md#L146` 提及的 `test_openrouter.py` 在 `92e1fcc` 仓库中并不存在。

## 核心实现源码级剖析（附文件路径与行号）

1. **Stage 1：无状态单轮并发扇出与部分失败容错**（`backend/council.py#L8-L32`, `#L296-L315`；`backend/openrouter.py#L56-L79`）：
   - `stage1_collect_responses(user_query)` 仅构造单轮消息 `[{"role": "user", "content": user_query}]`（`council.py#L18`），不携带历史会话消息——即系统按“单次独立提问”而非多轮上下文运行。
   - 调用 `query_models_parallel(COUNCIL_MODELS, messages)`（`council.py#L21`），底层按 `COUNCIL_MODELS` 顺序创建协程任务并通过 `asyncio.gather(*tasks)` 并发执行（`openrouter.py#L73-L79`）。这里未显式传 `return_exceptions=True`，而是依赖 `query_model` 内部 `try ... except Exception` 捕获全部异常并返回 `None`（`openrouter.py#L51-L53`）。
   - 结果聚合仅保留非 `None` 响应（`council.py#L25-L30`），提取 `response.get('content', '')`；虽然 `query_model` 解析了 `reasoning_details`（`openrouter.py#L48`），但 Stage 1 将其直接丢弃。
   - 同步入口 `run_full_council` 在 `not stage1_results` 时短路返回错误对象（`council.py#L310-L314`），避免无意义的 Stage 2/3 调用。

2. **Stage 2：匿名标签映射、评审 Prompt 约束与正则解析**（`backend/council.py#L35-L112`, `#L177-L208`）：
   - **匿名映射生成**（`council.py#L49-L56`）：按 `stage1_results` 的顺序生成 `labels = [chr(65 + i) for i in range(len(stage1_results))]`，构造 `label_to_model = {f"Response {label}": result['model'] ...}`。注意：**映射顺序固定为 `COUNCIL_MODELS` 存活列表顺序，既没有针对不同评审模型做随机洗牌，也没有剔除评审模型自身的回答（无 leave-one-out）**；且标签上限受 `chr(65 + i)` 与后续正则 `[A-Z]` 约束，最多支持 26 个模型。
   - **Prompt 构造**（`council.py#L59-L93`）：将 `user_query` 与所有 `Response {label}:\n{result['response']}` 直接拼接进单一 user prompt，要求模型先逐个点评优缺点，再在末尾严格输出独立成段的 `FINAL RANKING:` 与 `1. Response X` 编号列表，并给出完整示例（`#L82-L91`）。之后再次用 `query_models_parallel(COUNCIL_MODELS, messages)` 并发收集全部成员的评议（即使某成员在 Stage 1 失败也会被邀请参与 Stage 2）。
   - **解析函数 `parse_ranking_from_text`**（`council.py#L177-L208`）：
     1. 若全文包含精确大写的 `"FINAL RANKING:"`（`#L190`），用 `split("FINAL RANKING:")` 取 `parts[1]`（第一个出现位置之后，而非最后一个 `parts[-1]`，`#L192-L194`）。
     2. 先匹配编号格式 `re.findall(r'\d+\.\s*Response [A-Z]', ranking_section)` 并抽取 `Response [A-Z]`（`#L197-L200`）；若未命中，退化为在 `ranking_section` 内直接匹配全部 `Response [A-Z]`（`#L203-L204`）。
     3. 若全文缺失 `"FINAL RANKING:"`，则对整篇正文运行 `re.findall(r'Response [A-Z]', ranking_text)`（`#L207-L208`），把评测正文中提及标签的顺序直接当成排名。

3. **聚合榜单算法：`calculate_aggregate_rankings`**（`backend/council.py#L211-L255`）：
   - 对每份 `stage2_results` 重新调用 `parse_ranking_from_text`（未复用已存字段 `parsed_ranking`，`#L234`），用 `enumerate(parsed_ranking, start=1)` 将列表中出现位置直接映射为名次 `1, 2, 3...`（忽略模型实际写的序号前缀，且未去重，`#L236-L239`）。
   - 仅当 `label in label_to_model` 时计入 `model_positions[model_name]`；随后计算 `avg_rank = sum(positions) / len(positions)` 并以 `round(avg_rank, 2)` 写入 `average_rank`（`#L243-L250`）。
   - 排序 `aggregate.sort(key=lambda x: x['average_rank'])`（`#L253`）：按**四舍五入后**的 `average_rank` 升序排列，**无显式次级平局决胜规则**（同分时依赖 Python 稳定排序及 `model_positions` 键插入顺序，通常即首位评审员输出顺位）。

4. **Stage 3：主席综合与上下文不对称设计**（`backend/council.py#L115-L174`）：
   - `stage3_synthesize_final` 接收 `user_query`、`stage1_results`、`stage2_results`（**未接收 `label_to_model` 与 `aggregate_rankings`**，`#L115-L119`）。
   - 构建给 `CHAIRMAN_MODEL` 的上下文时：`stage1_text` 直接暴露了真实模型 ID（`Model: {result['model']}\nResponse: ...`，`#L132-L135`），`stage2_text` 也暴露了评审者真实 ID（`Model: {result['model']}\nRanking: ...`，`#L137-L140`），但评审正文内部仍保留匿名标签 `Response A/B/C...`。
   - 也就是说：**主席并非盲审 Stage 1（当 `CHAIRMAN_MODEL` 同时在 `COUNCIL_MODELS` 中时能认出自己的回答），却在阅读 Stage 2 互评时缺乏显式的 `Response X -> Model` 对照表**。若主席调用返回 `None`，降级为硬编码报错字符串 `"Error: Unable to generate final synthesis."`（`#L164-L169`）。

5. **OpenRouter 传输层、超时与异步标题生成**（`backend/openrouter.py#L8-L53`；`backend/council.py#L258-L293`；`backend/config.py#L6-L26`）：
   - `query_model` 默认 `timeout = 120.0` 秒，每次调用新建并销毁一个 `httpx.AsyncClient(timeout=timeout)`（`openrouter.py#L35`），无连接池复用、无重试/退避、无 429 限流处理，也不传 `HTTP-Referer` / `X-Title`。
   - 所有接口均为非流式 chat completions（未传 `"stream": true`），故即便后端提供 SSE 端点，也是“阶段级批式推进”而非逐 token 流式输出。
   - `generate_conversation_title` 硬编码调用 `"google/gemini-2.5-flash"` 且设置 `timeout=30.0`，失败时回退 `"New Conversation"` 并截断至 50 字符（`council.py#L278-L293`）。

6. **FastAPI 编排端点、SSE 流与前端状态机**（`backend/main.py#L15-L199`；`frontend/src/api.js#L76-L114`；`frontend/src/App.jsx#L43-L182`；`frontend/src/components/`）：
   - CORS 仅放行 `http://localhost:5173` 与 `http://localhost:3000`（`main.py#L18-L24`），后端绑定 `0.0.0.0:8001`（`#L199`），全程无认证鉴权。
   - 同步端点 `POST /api/conversations/{id}/message` 在首条消息时先顺序 `await generate_conversation_title`（最多阻塞 30s），再调 `run_full_council`（`#L100-L107`）。
   - 流式端点 `POST /api/conversations/{id}/message/stream` 改用 `asyncio.create_task(generate_conversation_title(...))` 与 Stage 1-3 并行，并在 Stage 3 完成后 `await title_task`（`#L146-L170`），依次推送 `stage1_start` / `stage1_complete` / `stage2_start` / `stage2_complete`（附 `metadata`）/ `stage3_start` / `stage3_complete` / `title_complete` / `complete` 或 `error` 事件（`#L151-L185`）。
   - 前端 `Stage2.jsx#L5-L15` 使用 `new RegExp(label, 'g')` 将正文中的 `Response X` 替换为 `**shortName**`，并在每条评审下方渲染 `Extracted Ranking` 供人工核查解析质量，底部展示 `Aggregate Rankings (Street Cred)`（`#L56-L96`）。`ChatInterface.jsx#L123-L142` 通过 `conversation.messages.length === 0` 门控输入框，UI 层禁止在已有对话中追问第二轮。

7. **本地 JSON 存储层**（`backend/storage.py#L11-L172`）：
   - 每个会话存为 `data/conversations/{conversation_id}.json`；`add_assistant_message` 仅写入 `{"role": "assistant", "stage1": ..., "stage2": ..., "stage3": ...}`（`#L149-L154`），**刻意不持久化 `metadata`（`label_to_model` 与 `aggregate_rankings`）**。
   - `list_conversations` 每次遍历目录下全部 `.json` 文件并全量反序列化后再按 `created_at` 倒序返回摘要（`#L81-L107`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **人类可审计的透明 UI**：Stage 1/2/3 分阶段展示所有原始模型输出，尤其在 Stage 2 同时显示“原始评审全文 + 正则抽取出的 `Extracted Ranking` + `Aggregate Rankings`”，让用户能一眼发现模型是否跑偏或解析器是否抽错（`frontend/src/components/Stage2.jsx#L46-L96`、`CLAUDE.md#L106-L110`）。
  - **严格结构化前的“先推理后打分”提示词**：要求模型先逐条分析优缺点再输出固定锚点 `FINAL RANKING:`（`backend/council.py#L72-L91`），避免直接吐出裸排名导致的评估质量下降。
  - **优雅降级语义**：单模型超时或异常返回 `None` 而不拖垮整场评议（`backend/openrouter.py#L51-L53`、`backend/council.py#L25-L30`）。
- **局限、隐含假设与潜在坑点**：
  1. **位置偏差与未脱敏自评（Stage 2）**：`stage1_results` 严格按 `COUNCIL_MODELS` 固定顺序映射 `Response A/B/C...`，既不按评审员维度随机洗牌（Position Bias 全部集中于首位 `Response A`），也不排除评审模型自己写出的答案；同时 `calculate_aggregate_rankings` 对缺失名次不做惩罚，模型少评几份反而可能避开低名次拉低均分。
  2. **排名正则脆弱性与提示词注入风险（`parse_ranking_from_text`）**：`ranking_text.split("FINAL RANKING:")` 取 `parts[1]` 而非 `parts[-1]`（`backend/council.py#L192-L194`），若用户问题或 Stage 1 恶意输出中包含 `"FINAL RANKING:\n1. Response A"` 即可劫持解析结果；`re.findall` 不对标签去重（如在榜单行附带 `"1. Response C (better than Response A)"` 会把 A 也误计为第 2 名）且忽略实际数字编号（倒序写 `"4. Response D"` 会被当成第 1 名）；若模型写成 `"1. **Response A**"` 或小写 `"Final Ranking:"`，则会退化为按正文出现顺序提取全篇标签（`#L197-L208`）。
  3. **主席视野不对称（Stage 3）**：主席能看见 Stage 1/2 的真实 `Model:` 名称，却拿不到 `label_to_model`（`backend/council.py#L131-L157`），无法直接把评审文本里的 `Response X` 精确对应回模型名，且无法消除主席对自家模型（默认同为 `gemini-3-pro-preview`）的偏袒。
  4. **流式端点缺少 Stage 1 全败守卫**：`run_full_council` 在 `not stage1_results` 时早退（`backend/council.py#L310-L314`），但 `/message/stream` 直接调用 `stage1_collect_responses` → `stage2_collect_rankings`（`backend/main.py#L152-L163`），一旦 Stage 1 全部失败，Stage 2 仍会向所有模型发送空列表并白白扣费。
  5. **SSE 跨 Chunk 截断 Bug 与 React 状态原地修改**：`frontend/src/api.js#L99-L112` 直接对单次 `reader.read()` 解码切片后 `chunk.split('\n')`，未维护跨块行缓冲，长回复跨 TCP 包必触发 `JSON.parse` 报错并静默丢弃整段阶段数据；`frontend/src/App.jsx#L96-L150` 在 `setCurrentConversation` 回调里直接修改 `lastMsg` 属性，违反 React 不可变更新原则，且 `handleNewConversation`（`#L46-L49`）漏传 `title` 字段。
  6. **持久化竞态、`metadata` 断层与安全盲区**：
     - `backend/storage.py#L149-L154` 未落盘 `metadata`，导致用户刷新页面或重新点开历史会话时，`Stage2` 的匿名反解和 `Aggregate Rankings` 榜单全部丢失；
     - `save_conversation` 直接 `open(path, 'w')` 覆盖写且无锁（`#L77-L78`），并发写同一会话会损坏 JSON；`/message/stream` 中途报错会在持久化用户消息后留下孤儿记录（`backend/main.py#L143`, `#L183-L185`），配合 UI 的 `messages.length === 0` 限制会锁死该会话；
     - `get_conversation_path` 未校验 `conversation_id` 格式即 `os.path.join`（`backend/storage.py#L18`），存在路径拼接风险；服务绑定 `0.0.0.0:8001` 且无 API Key/会话鉴权（`backend/main.py#L199`），若暴露至局域网可直接被他人消耗 OpenRouter 额度；`Stage1`/`Stage2`/`Stage3` 若遇 OpenRouter 返回 `"content": null`，`response.get('content', '')` 会传出 `None`（`council.py#L29`, `#L104`, `#L173`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **保留骨架**：继续沿用“Stage 1 并发生成 → Stage 2 匿名互评 → Stage 3 主席定稿 + 前端展示原始互评与抽取名次”的三段式可观测架构。
  2. **补齐生产化四件套**：
     - **真盲审 + 去偏**：每个评审员独立随机置换 `stage1_results` 顺序并建立 `per_reviewer_label_map`，可选剔除自评；Stage 3 要么全盲（连 `Model:` 一起隐藏并附 `aggregate_rankings`），要么显式传入完整 `label_to_model` 表。
     - **结构化裁判输出**：用 JSON Schema / Pydantic Structured Outputs（或严格校验标签集合长度与去重）替代正则抽取 `FINAL RANKING:`，并对齐 `/message` 与 `/message/stream` 的空结果早退守卫。
     - **健壮的 SSE 与持久化**：前端按 `"\n\n"` 事件帧维护残余字符串缓冲（或使用 `eventsource-parser`）；后端将 `metadata` 一并落盘或由 `stage1`+`stage2` 确定性重建，改用临时文件 + `os.replace` 原子写入并校验 `UUID` 路径参数。
     - **CLI/沙盒替代方案**：若在本地 coding agent 场景不想走 OpenRouter 计费，可把 `openrouter.py` 的 HTTP 调用替换为本地已登录的跨厂商 CLI 子进程（如 `claude` + `gemini-api` + `codex exec --sandbox read-only`）。
- **关联 Pattern**：[cross-vendor-llm-council-and-sandboxed-cli-review](../patterns/cross-vendor-llm-council-and-sandboxed-cli-review.md)
