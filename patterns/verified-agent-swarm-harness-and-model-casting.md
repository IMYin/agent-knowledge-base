---
title: "可核验多智能体 Swarm 编制、异模型 Verifier 与选角成本纪律模式（Verified Agent-Swarm Harness & Model Casting）"
date: 2026-11-27
tags:
  - pattern
  - agent-orchestration
  - multi-agent-swarm
  - verifier-pattern
  - agents-md
  - model-casting
  - cost-control
  - adk-workflow
  - stateless-tool-cli
  - supply-chain
sources:
  - "../repos/google__adk-python.md"
  - "../repos/google-gemini__gemini-api-cli.md"
summary: "把「提示词工程」升级为「编制工程」：planner/executor/verifier 三席选角与受阻回交、AGENTS.md 写成 owns / must-not-touch / done 三段式 brief、先只读审计 swarm 再下放写权、异模型全新上下文 verifier 以路径+行号+重跑命令二值签收、thinking level 与稳定前缀缓存控成本、媒体能力走无状态 CLI（只回路径 / interaction ID）；生产形态落到 ADK Workflow 图（元组扇出、JoinNode、条件回边、single_turn worker）并自补最大迭代守卫与安装链完整性校验。"
domain: "agent"
verdict: "三席选角、三段式委托与异模型全新上下文路径行号签收"
summary_en: "Replaces prompt tweaking with agent staffing: planner/executor/verifier roles, owns/done briefs, fresh cross-model sign-off, and ADK loop guards."
visibility: "public"
---

# 可核验多智能体 Swarm 编制、异模型 Verifier 与选角成本纪律模式（Verified Agent-Swarm Harness & Model Casting）

## 触发场景（When to Use）

- 什么时候应当采用本模式：
  - 任务可拆为 2–4 条互不写同一文件的轨道（审计、多 handler 功能、视频分镜/配音/渲染流水线、知识库入库），且结论需要可追溯到 `path#Lxx` 或可重跑的命令。
  - 单 Agent 开最高思考档仍反复“自信出错”，或单会话上下文被多轨细节撑爆。
  - 需要把同一套编制在 Antigravity `/swarm`、T3 Code 多实验室选角、ADK Workflow 生产管线之间迁移。
- 什么时候不该用（过度设计信号）：
  - 单文件小改、无法定义“done”的探索性对话；所有轨道都要改同一共享文件（只能串行）。
  - 订阅额度紧张：swarm 约消耗单会话 4–5 倍额度（作者转述，未核实），中途断供比单 Agent 更糟。

## 问题本质

- **能力瓶颈在编制而非提示词**：同一权重单跑 vs 进团队 harness 的差距（作者转述 12.8% → 39.0%，未核实）来自“规划 / 执行 / 核验”分权与独立上下文，而不是更长的 prompt。
- **自评偏差**：worker 默认与会话同模型、同上下文，自查会继承同样的盲点；Flavio 实录中只有 verifier 拦下 2 条错误结论（作者转述）。
- **成本错觉**：单 token 价低 ≠ 单答案价低；高思考档输出更长（low→xhigh 约 1x/2.5x/5x/8.6x，作者转述），全程贵模型是最大浪费。
- **工具与媒体污染上下文**：把视频/音频 base64 回贴为新 user turn、或让 Agent 自己集成 SDK，会同时破坏调用链与缓存前缀。

## 标准解法与最小实现骨架

1. **三席选角（Casting）**：planner（贵、判断力）只在开局规划、受阻回交（escalation-on-friction）与签收时出场；executor（便宜）量产；verifier **显式指定不同模型 + 全新上下文**。T3 Code 的 Antigravity ACP 驱动从 ACP `configOptions` 动态枚举 `model` / `thought_level` 并逐模型 `setModel` 采集可用思考档，不硬编码（t3code 增量，`apps/server/src/provider/AntigravityProvider.ts#L61`）。
2. **AGENTS.md = 编制表**：分节 `Project` / `Commands`（免询问可跑）/ `Ownership`（如 `lib/billing/ → 无 @verifier 签字不得改`）/ `Done means`（测试+类型检查过、每条论断带仓库相对路径 + 1-based 行号、`@verifier [done]` 摘要 < 15 行）/ `Never`（不 push/deploy、不碰 `.env*`、不改所有权外文件、**未测量写 “not measured”**）。每份 brief 三段式 *owns / must not touch / done*，worker 连续受阻 2 次即 @coordinator。
3. **先只读、后写权**：首个 swarm 只做审计（编号轨道 + 点名脚本目录 + verifier 交叉核对路径行号 + 一份排序摘要），人工抽查 2 条后再下放写权；信任前 worker 一律 `commandExecutionPolicy: sandbox`。
4. **Verifier 二值门禁**：① 打开每个被引路径，行号不符即退回精确差异；② 重跑 worker 声称通过的命令并贴尾部 20 行；③ 标记无命令/文件支撑的数字。只输出 `[accepted]` 或 `[rejected] + 编号修复清单`，禁写 “looks good”。媒体产物改用数值门（时长 ±0.2s、剪辑点落拍、色板白名单、峰值 < −1 dBFS），拒绝必须给场景号——与 [deterministic-code-film-contract](deterministic-code-film-contract.md) 的 `window.seek(t)` 确定性寻帧、automated-motion-and-loudness-qa 的响度/动效 QA 直接拼接。
5. **成本纪律**：High 用于规划与评审、量产交便宜 executor、xhigh 只留给卡住的那一晚；迁移旧代码删掉 `thinking_budget` / `MINIMAL`（HTTP 400），在 ADK 中 `thinking_level` 是 genai `ThinkingConfig` 字段（经 `generate_content_config` / `BuiltInPlanner`），**不是** Agent 字段（`BaseAgent` `extra='forbid'`，`agents/base_agent.py#L81`）。稳定的 AGENTS.md / brief 放 prompt 顶部吃隐式前缀缓存（作者称 ≥ 4,096 token 生效）。
6. **无状态媒体工具契约**：外部能力以 CLI 暴露，stdout 只回一行绝对路径或 `{path, kind, mime_type, size_bytes, response_id, status}` 信封（`internal/output/artifact.go#L198-L228`），`--background` 只回 interaction ID 供轮询，退出码 0/1/2/3，`--dry-run` 零网络零钥匙串；计划与上下文留在调用方 Agent。多模态结果放在 function/tool result 内，不回贴成新 user turn。
7. **生产形态 = ADK Workflow 图**（`google/adk-python@03725e8`）：`Workflow(edges=[...])` 链式元组，内层元组即扇出；dict 为条件路由（`Event(route=...)`，`DEFAULT_ROUTE` 兜底）；`JoinNode` 等全部静态前驱 COMPLETED 后输出 `{pred_name: output}`，环内仅清除环内前驱标记（`_join_node.py#L39-L43`）；图校验只拒绝无条件环，循环须经 ≥1 条路由回边；`LlmAgent` 作为节点默认 `single_turn` 且 `include_contents='none'`（天然上下文隔离），`output_schema` 校验后写入 `event.output` 并比对上下游 schema（`_llm_agent_wrapper.py#L407-L422`、`_graph_validation.py#L177-L189`）。**运行期无最大迭代守卫**（`_workflow.py#L449-L551` 的 `while True`），必须自补计数。

最小骨架（伪代码，以 repo 笔记签名为准）：

```python
plan   = LlmAgent(name="planner", model=PRO, output_schema=Plan,
                  generate_content_config=GenCfg(thinking_config=ThinkingConfig(thinking_level="HIGH")))
worker_a = LlmAgent(name="a", model=FLASH, output_schema=Report)  # single_turn by default
worker_b = LlmAgent(name="b", model=FLASH, output_schema=Report)
join   = JoinNode(name="join")
verify = LlmAgent(name="verifier", model=OTHER_VENDOR_OR_TIER, output_schema=Verdict)
gate   = FunctionNode(name="gate", fn=lambda v, ctx: (
            "accept" if v.accepted else
            "giveup" if ctx.state.setdefault("rounds", 0) >= 3 else  # 自补最大迭代守卫
            (ctx.state.__setitem__("rounds", ctx.state["rounds"] + 1) or "revise")))
wf = Workflow(edges=[(START, plan, (worker_a, worker_b), join, verify, gate),
                     (gate, {"accept": END, "revise": plan, "giveup": escalate_to_human})])
```

## 反模式与常见踩坑

- **默认同模型 verifier**：swarm 默认 worker 与会话同模型，不显式要求就得到“自己审自己”。
- **verifier 输出形容词**：“looks good / 做得更好点”无法执行；必须是路径行号差异、命令尾部输出或场景号。
- **无出口回边**：ADK 只保证结构上有出口，不保证终止；未匹配路由只告警（不报错），永远走 `revise` 会无限烧钱。
- **把 `thinking_level` 塞进 Agent 构造参数**：`extra='forbid'` 直接校验失败；把作者草图类名当真同理，一律以源码为准。
- **共享文件并行写**：违反单写者所有权；共享文件改动须先问 coordinator。
- **供应链盲信一键安装**：`gemini-api-cli` 的 `install.sh` / `install.ps1` 只下载解压、**不校验** `checksums.txt`，goreleaser 未配签名/SBOM/attestation（`scripts/install.sh#L75-L90`、`.goreleaser.yaml#L53-L54`）——应手动比对 checksum 或从源码构建；对照组 T3 Code 安装 Antigravity runtime 时限定 `storage.googleapis.com` URL 形态并校验 **SHA-512** + 大小、解压到不可变 `versions/` 树（`apps/server/src/provider/antigravityCliRelease.ts#L1-L4`）。
- **文档≠实现**：README 宣称的 `GEMINI_CLI_AGENT_MODE` 环境变量无非测试代码读取，只有 `--agent-mode` 生效；`environments serve` 让托管 Agent 在本机跑 shell，仅 env 白名单 + 根目录限定，无 OS 级沙箱。
- **基准与价格**：文中 12.8%→39.0%、成本曲线、定价、Theo/Flavio 实测均为作者转述，未核实；选型前自测。

## 源码锚点与参考

- 源码实例：[`google/adk-python@03725e8`](../repos/google__adk-python.md) · [`google-gemini/gemini-api-cli@3dcbb6e`](../repos/google-gemini__gemini-api-cli.md) · `pingdotgg/t3code@7d13649`（增量 2026-11-27：Antigravity ACP 驱动）
- 相关模式：google-agent-stack-protocols-and-runtimes（5 层能力补给栈、先装 3 件套与跨仓源码边界）· self-hosted-coding-agent-orchestration-and-telemetry-audit（控制面选型与遥测审计）· [deterministic-code-film-contract](deterministic-code-film-contract.md) · automated-motion-and-loudness-qa

## 补充演进：能力补给与认知/协议分层（2026-11-28 增量）

- **避免裸跑 `/swarm`，先装 3 件套再按需挂载**：组织编制就位后，优先配合 `google-gemini/gemini-cli` + [`google/adk-python`](../repos/google__adk-python.md) + [`addyosmani/agent-skills`](../repos/addyosmani__agent-skills.md)（含 `doubt-driven-development` 的 `EXTRACT(ARTIFACT+CONTRACT)` 去偏置协议与三层 TF-IDF/轨迹评测），再按项目缺口引入第 4/5 层工具，严禁一次性全量灌入破坏缓存前缀（详见 google-agent-stack-protocols-and-runtimes）。
- **大象/金鱼盲审隔离的真实宿主边界**：[`google/elephant-goldfish-model`](../repos/google__elephant-goldfish-model.md)（`@4693375`）将“独立上下文 Verifier”系统化为 Stage 6 `egm-comprehension` 盲审（刻意剥离 `GoldfishContext` 与评审标准、强制先复述再挑错）；但真隔离依赖 Claude Code `>=2.1.271` 的 `omitClaudeMd: true`，Codex/`agy` CLI 仍会注入项目 `AGENTS.md`（Issue `#237`）。高严谨度安全验证可进一步借鉴 `google/mantis`（`@f21cd11`）的 `INV-1`/`INV-2` 随机 Nonce 侧信道哨兵与 `audit_stem` `prefix_group` KV-Cache 共享（注意其仅限演示用途）。
- **区分本地 Swarm、单任务沙箱执行器与跨 Agent 协议**：本地 `/swarm` 与 `ADK Workflow` 图负责多步骤 DAG/循环编排；`google/ax`（`@6173dad`）当前仅为单任务容器沙箱控制面（**尚无 A2A 或 DAG 实现**）；跨组织/跨框架对等协商采用 `a2aproject/A2A`（`@a506d01` v1.0），跨 NAT 私有 P2P 工具与服务发布采用 `google/agentmesh`（`@e83bc4d` PeerID + 24h Biscuit/Datalog 凭证）。
