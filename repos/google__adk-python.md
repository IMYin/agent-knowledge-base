---
title: "google/adk-python"
date: 2026-11-27
repo: "google/adk-python"
commit: "03725e8"
tags:
  - agent-framework
  - graph-workflow
  - multi-agent-orchestration
  - fan-out-fan-in
  - conditional-routing
  - structured-output
  - gemini
  - antigravity
summary: "Google 官方 Python Agent 开发套件（google-adk 2.15.1）。2.x 的 Workflow 是一个 asyncio 图编排器：节点以 edges 链式元组声明，元组即扇出、dict 即按 route 值条件路由、JoinNode 以“全部前驱完成”屏障汇合并输出 {前驱名: 输出}；图校验只禁止无条件环，循环必须经路由边；LlmAgent 作为图节点默认 single_turn 且 include_contents='none'。种子文章关于 Workflow/JoinNode/路由/single_turn/output_schema/AntigravityAgent 的说法在源码中基本成立，但 thinking_level 不是 Agent 字段、而是 genai ThinkingConfig 的字段。"
domain: "agent"
verdict: "异步图编排以元组扇出并屏障汇合，注意思考配置归属坑"
summary_en: "Google ADK 2.15 asyncio graph orchestrator with tuple fan-out, dict routing, and JoinNode barriers; thinking_level lives in ThinkingConfig."
visibility: "public"
---

# google/adk-python

> 仓库地址：https://github.com/google/adk-python · 审计版本：`google/adk-python@03725e8`（`src/google/adk/version.py` = `2.15.1`，提交日期 2026-11-25） · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：Google 官方的代码优先（code-first）Agent 框架，面向用 Python 构建 Gemini（亦可经 LiteLLM/Anthropic 适配其他模型）多 Agent 系统的开发者。2.x 在传统 `LlmAgent` + `Sequential/Parallel/LoopAgent` 之上新增 `google.adk.workflow` 图编排层，把“Agent / 函数 / 工具”统一为图节点（`src/google/adk/workflow/__init__.py#L34-L59` 公开 `Workflow`、`JoinNode`、`Edge`、`START`、`DEFAULT_ROUTE`、`FunctionNode`、`RetryConfig`、`node` 等）。
- **相比常规做法解决的关键痛点**：
  1. **声明式扇出/汇合/条件分支而无需手写 asyncio**：一行 `edges=[(START, (a, b), join, c)]` 即编译为带校验的 DAG（可含路由环），调度器负责并发、汇合屏障、确定性顺序与取消（`workflow/_workflow.py#L168-L193`, `#L439-L560`）。
  2. **可恢复（resumable）执行**：每次节点状态变化都可写入 `agent_state={"nodes": ...}` 检查点事件，重启后通过事件回放快进已完成节点（`workflow/_workflow.py#L382-L401`, `#L887-L925`）。
  3. **LLM 节点上下文隔离**：图中的 LLM 节点默认只看本节点输入，不继承整段会话，避免多分支互相污染（见下文 single_turn 剖析）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Python ≥ 3.11（`pyproject.toml` `requires-python = ">=3.11"`）、Pydantic v2（所有节点/图/边都是 `BaseModel`，`workflow/_graph.py#L59-L121`）、`asyncio`（任务调度）、`google-genai`（`types.GenerateContentConfig/ThinkingConfig`）；可选 extra `google-adk[antigravity]` 引入 `google-antigravity` SDK（`labs/antigravity/__init__.py#L19-L26`）。
- **关键目录树与职责划分**（`google/adk-python@03725e8`，稀疏检出 `workflow/ agents/ labs/ events/ utils/ models/ flows/`）：
  - `src/google/adk/workflow/`：图模型（`_graph.py`）、边解析（`utils/_graph_parser.py`）、图校验（`utils/_graph_validation.py`）、编排循环（`_workflow.py`，1222 行）、汇合节点（`_join_node.py`）、节点运行器与重试（`_node_runner.py`、`_retry_config.py`）、LLM 节点包装（`_llm_agent_wrapper.py`）、动态节点（`_dynamic_node_scheduler.py`）、回放/恢复（`utils/_replay_manager.py`、`utils/_rehydration_utils.py`）。
  - `src/google/adk/agents/`：`LlmAgent`（`Agent` 为其类型别名，`agents/llm_agent.py#L1462`）、`Context`（节点上下文，含 `route`/`output`/`run_node`）、`InvocationContext`、旧式 `Sequential/Parallel/LoopAgent`。
  - `src/google/adk/labs/`：实验特性——`antigravity/`（`AntigravityAgent`）、`classifiers/`（LLM / Gemini Decisions 分类节点）、`openai/`。
  - `src/google/adk/models/` + `flows/llm_flows/context/_interactions.py`：Gemini Interactions API（`previous_interaction_id` 链式会话）。

## 核心实现源码级剖析（附文件路径与行号）

1. **边 DSL：元组 = 链，内层元组 = 扇出，dict = 条件路由**（`workflow/_graph.py#L38-L91`、`workflow/utils/_graph_parser.py#L35-L210`）：
   - `RouteValue = bool | int | str`；`RoutingMap = dict[RouteValue, NodeLike | tuple[NodeLike, ...]]`，路由值本身也可映射到扇出元组（`_graph.py#L38-L56`）。`EdgeItem = Edge | tuple[ChainElement, ...]`（`#L80-L90`）。
   - `parse_edge_items` 对每个链元组相邻两项做笛卡尔积展开：普通项/元组 → `route=None` 的无条件边（`_graph_parser.py#L161-L177`）；下一项是 dict → 每个 key 生成 `route=key` 的边（`#L135-L158`），并禁止“连续两个 routing map”（`#L141-L145`）、空 map 和非 `str/int/bool` 键（`#L40-L56`）。
   - `NodeLike` 可以是 `BaseNode`、`BaseTool`、任意 callable 或字面量 `"START"`，由 `build_node` 包装（`_graph_parser.py#L103-L123`）；节点按对象 `id()` 去重，**同名不同对象直接报错**（`utils/_graph_validation.py#L66-L81`）。
   - **种子文章核对**：“`Workflow(edges=[...])` 中 tuple 扇出、dict 使边条件化” ✅ 成立（`Workflow.edges: list[EdgeItem]`，`_workflow.py#L182-L185`，构造时 `model_post_init → _build_graph → validate_graph`，`#L230-L235`, `#L317-L321`）。

2. **路由发射：`Event(route=...)` / `ctx.route`**（`events/event.py#L180-L245`、`events/event_actions.py#L238-L239`、`agents/context.py#L376-L391`）：
   - `Event` 的 `model_validator(mode='before')` 把便捷 kwarg `route=` 搬到 `actions.route`（同理 `message→content`、`state→actions.state_delta`，`event.py#L186-L240`）；节点也可直接设 `ctx.route = ...`（`context.py#L379-L391`）。值可以是单值或列表（多路同时触发）。
   - 匹配逻辑 `Graph.get_next_pending_nodes`（`_graph.py#L138-L191`）：`route=None` 的边**总是**触发；带路由边与发射值求交；**仅当无任何具体路由命中时**才走 `DEFAULT_ROUTE="__DEFAULT__"` 边；有路由边但无命中 → `logger.warning` 后该分支静默结束（`#L180-L186`）——这是一个容易踩的坑（不是异常）。
   - **核对**：“dict of routes + `Event(route=...)`” ✅ 成立。

3. **图校验：只禁“无条件环”，循环必须含路由边**（`workflow/utils/_graph_validation.py#L234-L246`）：
   - 校验链依次为：节点重名 → 必须有 `START` → `START` 出边不得带路由 → 从 `START` 全部可达且 `START` 无入边 → 重复边（同端点路由集必须不相交）→ `DEFAULT_ROUTE` 不得混入路由列表 → **无条件环检测** → 静态 schema 对齐（上游 `output_schema` 与下游 `input_schema` 必须相等）→ chat 模式 Agent 只能直接挂在 `START` 后 → 每节点自检出边 → 计算终端节点（`#L234-L246`）。
   - `_detect_unconditional_cycles` 只在 `route is None` 的边子图上 DFS，发现环即抛 `GraphValidationError("... Cycles must include at least one conditional (routed) edge ...")`（`#L30-L63`）。
   - **核对**：“循环只能经条件回边” ✅ 成立；注意它只保证“结构上有出口”，**不保证终止**——运行期没有最大迭代次数守卫，路由永远走回边就会无限循环（`_workflow.py#L449-L551` 的 `while True` 只在无待执行任务、abort 或错误时退出）。

4. **调度器：asyncio.create_task + FIRST_COMPLETED 事件循环**（`workflow/_workflow.py#L439-L560`, `#L646-L716`, `#L810-L869`）：
   - `_seed_start_triggers` 为 `START` 直接后继放入触发器；`START` 有多条出边时 `use_sub_branch=True`，为每个分支开子 branch（`#L611-L633`）。
   - 主循环：`_schedule_ready_nodes` 按 `trigger_buffer`（dict 保序）逐个启动节点为 `asyncio.Task`，`asyncio.wait(..., FIRST_COMPLETED)` 等任意一个完成，并把 abort 信号也作为等待对象（`#L449-L486`）。同一节点同一时刻只跑一个实例（RUNNING / 有未决中断时跳过，`#L657-L671`）；`max_concurrency` 只限制图边触发的节点，`ctx.run_node()` 动态节点不计入以免死锁（`#L187-L193`, `#L701-L715`）。
   - **确定性**：同批完成的任务先按 `pending_tasks` 插入序、再按回放序列排序后处理（`#L488-L521`），保证恢复时与历史一致。
   - 完成处理 `_handle_completion` → `_buffer_downstream_triggers`：扇出 >1 个目标时同样开子 branch，下游拿到的 `node_input` 就是上游 `child_ctx.output`（`#L966-L1007`, `#L1067-L1097`）。**节点间数据传递 = 上游 output 直接作为下游输入**，共享状态则通过 `actions.state_delta`/`output_key` 写 session state。
   - **核对**：种子文章未详述调度，此处补充：并行分支是真正的并发 asyncio Task（非线程），受 `max_concurrency` 节流。

5. **JoinNode：等待全部前驱，输出 `{前驱名: 最新输出}`**（`workflow/_join_node.py#L32-L72`、`workflow/_workflow.py#L1009-L1065`）：
   - `JoinNode._requires_all_predecessors = True`，其 `_run_impl` 只是把编排器聚合好的输入原样作为 `Event(output=...)` 发出（`_join_node.py#L46-L72`）；`input_schema` 会逐值校验（`#L51-L59`）。
   - 屏障逻辑在编排器：前驱集合 = 所有指向它的边的源节点；需每个前驱都在 `join_arrivals` 且状态 `COMPLETED`（`START` 视为天然满足）才触发；输出 `outputs = {p: static_runs[p].output}`，`START` 前驱取工作流初始输入；branch 取各前驱 branch 的公共前缀（`_workflow.py#L1018-L1065`）。
   - **循环内语义**：若 Join 在环上，只清除“环内可达”前驱的到达标记，环外一次性前驱（如 setup 步骤）保留，避免第二轮永远等不到（`#L1034-L1043`、docstring `_join_node.py#L39-L43`）。
   - **坑**：前驱集合按**静态边**计算，与路由无关——如果某前驱因条件路由没被执行（或失败），Join 永远不会触发，工作流最终以“无待执行任务”自然结束而非报错。**核对**：“JoinNode waits for all branches and passes a dict keyed by node name” ✅ 成立。

6. **错误处理、取消与重试**（`workflow/_workflow.py#L404-L434`, `#L523-L551`, `#L966-L985`, `#L1107-L1135`, `#L1189-L1222`；`workflow/_retry_config.py`；`workflow/_errors.py#L22-L82`）：
   - 任一节点 `FAILED` → 首个错误写入 `ctx._error`（first-error-wins，`#L980-L985`）；随后**排空已完成的兄弟任务**以保留其输出和 state 变更，再置 `error_shut_down`，`finally` 中取消剩余任务并标记 `CANCELLED`（`#L523-L551`, `#L1189-L1222`）。出错或 abort 的工作流**不进入 FINALIZE、不写 end_of_agent**，避免可恢复会话把半途运行记为完成（`#L413-L417`）。
   - 未 await 的“发射后不管”动态节点出错/中断也会被上浮为工作流错误（`#L553-L607`）。
   - 终端节点（无出边）若**多于一个**产生输出，`_finalize` 抛 `WorkflowConfigurationError`——扇出后不汇合的图需要保证只有一个终端有输出（`#L1118-L1135`）。
   - `RetryConfig`（`max_attempts` 默认 5、`initial_delay` 1s、`max_delay` 60s、`backoff_factor` 2、`jitter` 1，`exceptions=None` 时重试除 `WorkflowConfigurationError/WorkflowInvariantError` 外的所有异常，`_retry_config.py#L28-L62`）；设在 `Workflow` 上会被未自带策略的静态子节点继承（Agent 会被 clone，`_workflow.py#L267-L315`）。

7. **LLM 节点默认 `single_turn` + `include_contents='none'`**（`utils/_agent_mode.py#L23-L69`、`workflow/utils/_workflow_graph_utils.py#L45-L75`, `#L154-L171`、`workflow/_llm_agent_wrapper.py#L312-L422`、`agents/llm_agent.py#L415-L424`, `#L448-L455`）：
   - `AgentMode` 三态：`chat`（可被 `transfer_to_agent`）、`task`（多轮，用 `finish_task` 收尾）、`single_turn`（一次性完成，不与用户往返）（`_agent_mode.py#L23-L37`）。`LlmAgent.mode` 字段默认 `None`，文档注明“作为子 Agent 默认 chat，作为工作流节点默认 single_turn”（`llm_agent.py#L415-L424`）。
   - `build_node(default_llm_mode=AgentMode.SINGLE_TURN)`：克隆 Agent，`mode is None` 且无 `parent_agent` 时置 `single_turn`；**若用户未显式设置 `include_contents`，强制 `include_contents='none'`**（模型不收任何历史，只看指令 + 本节点输入）；`task/chat` 节点则 `wait_for_output=True`（`_workflow_graph_utils.py#L154-L171`）。
   - `prepare_llm_agent_input` 把上游输出 `to_user_content()` 后作为一条 user 事件（带 branch / isolation_scope / node_path 戳）追加到 session，恢复执行时跳过以免覆盖用户的 FunctionResponse（`_llm_agent_wrapper.py#L340-L389`）。chat 模式 Agent 只能挂在 `START` 后，否则图校验报错（`_graph_validation.py#L192-L210`）。
   - **核对**：“Agent nodes default to `mode="single_turn"` (no prior conversation)” ✅ 成立；更精确地说“无历史”来自 `include_contents='none'` 的自动设置，显式传 `include_contents='default'` 可恢复历史可见。

8. **`output_schema` 作为结构化裁决**（`agents/llm_agent.py#L460-L474`、`workflow/_llm_agent_wrapper.py#L391-L422`）：
   - 支持 `type[BaseModel]`、`list[...]`、dict 或 genai `Schema`；可与 tools 同用（工具只在思考循环暴露，结构只约束最终输出，`llm_agent.py#L460-L474`）。
   - 作为节点时，最终 model 文本（剔除 `thought` 部分）经 `validate_schema` 解析成对象写入 `event.output`，并可经 `output_key` 写入 state（`_llm_agent_wrapper.py#L407-L422`）；该对象即下游节点/JoinNode 收到的值。图校验还会比对上下游 schema 是否一致（`_graph_validation.py#L177-L189`）。
   - **核对**：✅ 成立。但注意：LLM 节点**不会自动把 output_schema 里的字段变成 route**——要“按裁决分支”，需要在后面接一个函数节点读取 verdict 并 `yield Event(route=...)`/设 `ctx.route`，或使用 `labs/classifiers` 的分类节点。

9. **`thinking_level`：不是 Agent 字段**（`utils/model_name_utils.py#L207-L234`；全仓 `grep thinking_level` 仅命中 `model_name_utils.py`、`models/lite_llm.py#L4242-L4246`、`models/anthropic_llm.py#L354-L355`）：
   - `LlmAgent` 上**没有** `thinking_level` 参数；它是 `google.genai.types.ThinkingConfig.thinking_level`，通过 `generate_content_config=types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level=...))` 或 `BuiltInPlanner(thinking_config=...)` 传入（`llm_agent.py#L485-L491` docstring 指向 planner）。
   - `_with_gemini_4_thinking_level` 在模型为 Gemini 4+ 且用户未改默认 thinking_config 时，用 `thinking_level` 替换默认 thinking budget（`model_name_utils.py#L207-L234`）；LiteLLM 适配器把 `thinking_level` 映射为 `reasoning_effort`（`lite_llm.py#L4242-L4246`），Anthropic 配置显式拒绝 `thinking_level`（`anthropic_llm.py#L354-L355`）。
   - **核对**：⚠️ 部分成立——配置项存在，但挂载位置是 genai `ThinkingConfig`，不是 Agent 构造参数。默认模型为 `gemini-3.5-flash`（`llm_agent.py#L285-L301`）。

10. **`google.adk.labs.antigravity.AntigravityAgent`**（`labs/antigravity/__init__.py#L15-L32`、`labs/antigravity/_antigravity_agent.py#L149-L456`）：
    - ✅ 存在。需 `pip install "google-adk[antigravity]"`，否则 import 即抛 `ImportError`（`__init__.py#L19-L26`）。它是 `BaseAgent` 子类，包装一个 `google.antigravity.AgentConfig`（通常 `LocalAgentConfig`，即把 Antigravity harness 作为**本地子进程**运行，`_antigravity_agent.py#L171-L176`, `#L276-L282`）。
    - 会话语义：每个 ADK 轮次新建 SDK `Agent` 并按 session state 中 `_antigravity_conversation_id_<name>` 续接上一轮会话（`#L73`, `#L403-L456`）；续接失败（id 失效）时清空 id 并抛 `RuntimeError`；中途异常前也先持久化 conversation id 再 re-raise，防止孤儿会话（`#L419-L456`）。
    - `mode` 只能是 `single_turn` 或 `None`（frozen）：`single_turn` 时可作为 `LlmAgent` 的子 Agent，被父 Agent 暴露成接受 `request` 字符串的内联工具，**不转发会话历史、每次调用独立会话、不存 id**；否则必须是根 Agent（`#L178-L189`, `#L159-L162`）。其 ADK `sub_agents` 会被桥接为 SDK 端同名客户端工具，要求每个子 Agent 有非空 `description`（`#L157-L159`, `#L214-L248`、`_sub_agent_tools.py`）。

11. **Interactions API / `previous_interaction_id`**（`models/google_llm.py#L173-L186`, `#L425-L429`、`models/llm_request.py#L122`、`flows/llm_flows/context/_interactions.py#L89-L140`、`models/interactions_utils.py#L1954-L2006`）：
    - ✅ 存在，但默认关闭：`Gemini(use_interactions_api=True)` 开启后改走 Interactions API，以 `previous_interaction_id` 链式续接而非每次重发全量历史（`google_llm.py#L173-L186`）；开启时禁用上下文缓存（`#L268`）。
    - 请求处理器从**当前 branch** 的会话事件中回溯最近的 interaction id 写入 `LlmRequest.previous_interaction_id`（`_interactions.py#L89-L140`、分支过滤 `#L36-L40`）；有该 id 时只发送最近一段连续内容（`interactions_utils.py#L1983-L1998`）。分支隔离意味着并行分支各自维护自己的 interaction 链。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **“元组扇出 / dict 路由 / Join 屏障”三原语**覆盖 90% 编排需求，且全部在构造期编译+校验（可达性、重名、重复边、无条件环、schema 对齐），错误前移到定义时。
  - **环合法性的最小规则**：只要求环上至少一条路由边——比“禁止一切环”灵活，比“任意环”安全，适合“生成→评审→不通过则回边”的 self-refine 循环。
  - **Join 在环中的到达标记清理**按“从 Join 可达性”区分环内/环外前驱，解决了循环 + 汇合的经典死等问题（`_workflow.py#L1034-L1043`）。
  - **错误时先排空已完成兄弟任务再关停**，保住并行分支已付出的 LLM 成本与 state 变更；abort/error 不写完成标记，保证可恢复会话语义正确。
  - **LLM 节点默认无历史**（single_turn + `include_contents='none'`），天然实现多分支上下文隔离，节点间只靠显式输出传值。
- **局限、隐含假设与潜在坑点**：
  - 路由未命中只打 warning、分支静默结束；Join 前驱未执行则永不触发，工作流“成功”结束但无输出——需自行检测终端输出缺失。
  - 无运行期最大迭代/最大步数守卫，路由回边逻辑写错即无限循环（只能靠外部 abort）。
  - 多个终端节点同时产生输出直接抛错，扇出后必须汇合或确保只有一个终端出值。
  - `thinking_level` 需通过 genai `ThinkingConfig` 设置；网传 `Agent(thinking_level=...)` 写法在 `03725e8` 不存在（`BaseAgent` 为 `extra='forbid'`，传入会直接抛 Pydantic `ValidationError`，`agents/base_agent.py#L81`）。
  - `AntigravityAgent` 位于 `labs/`（实验 API），依赖外部 `google-antigravity` 包与本地 harness 子进程；非 `single_turn` 时只能当根 Agent。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - 设计自研编排器时复用其**边 DSL**：`(START, (a, b), join, {"pass": done, "fail": a})`——内层元组扇出、dict 条件路由、Join 屏障输出 `{name: output}`；构造期做“可达性 + 无条件环 + schema 对齐”校验。
  - Swarm“生成-评审-修订”循环：生成节点 → 评审 LLM 节点（`output_schema=Verdict`）→ 函数节点读 `verdict.ok` 发 `Event(route=...)` → 回边至生成节点 / 前进；在函数节点里自带迭代计数器作为终止守卫（补 ADK 缺失的步数上限）。
  - 并行分支一律用“无历史 + 显式输入”的 single_turn 节点，配合 `max_concurrency` 节流 LLM 并发与配额。
  - 第一错误胜出 + 排空已完成兄弟 + 取消剩余 + 不写完成标记，可直接照搬为任意 asyncio DAG 执行器的错误语义。
