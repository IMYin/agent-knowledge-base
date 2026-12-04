---
title: "跨厂商 LLM Council 盲审、沙盒化外部 CLI 评审与多模型升级梯模式（Cross-Vendor LLM Council & Sandboxed CLI Review）"
date: 2026-11-29
tags:
  - pattern
  - cross-vendor
  - llm-council
  - codex-cli
  - sandbox
  - antigravity
  - code-review
sources:
  - "../repos/karpathy__llm-council.md"
  - "../repos/google-gemini__gemini-api-cli.md"
summary: "以 Antigravity 7 阶升级梯约束配额消耗，用「Gemini 4 Neon + Claude Opus 5.5 双池选角」配合 OS 沙盒化的 `openai/codex`（`exec --json` / `app-server`）与无状态 `gemini-api` 填补 `GPT-OSS-120b`（2026-11-30 全计划下线）后的三厂商互审缺口，并按源码级补丁将 `karpathy/llm-council` 改造为抗位置偏置、防注入且全盲的主席裁决流水线。"
domain: "agent"
verdict: "双池选角加沙盒 CLI，重构抗位置偏置的三厂商全盲评议"
summary_en: "Bridges the GPT-OSS-120b sunset using Neon/Opus casting plus OS-sandboxed Codex and gemini-api, patching llm-council for blind, debiased reviews."
visibility: "public"
---

# 跨厂商 LLM Council 盲审、沙盒化外部 CLI 评审与多模型升级梯模式（Cross-Vendor LLM Council & Sandboxed CLI Review）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 面临高风险架构选型、资金/数据丢失/权限/发布等不可逆变更，单一模型家族即使开启多轮思考仍存在训练盲区或上下文锚定，需要引入**跨实验室异构模型**（Gemini × Claude × OpenAI Codex/GPT）做独立作答、匿名互评与只读外部审计。
  - 单一 IDE/订阅平面遭遇模型退场（如 `antigravity.google/docs/models.md` 于 `2026-11-30` 在全计划下线 `GPT-OSS-120b`），需要通过 OS 沙盒 CLI / App-Server 与无状态 API CLI 在本地维持三厂商独立席位。
  - 团队需要从“凡事开 Swarm”收敛为按复杂度分级的调用纪律（Antigravity 7 阶升级梯），并在本地构建可审计的跨模型评审与 Web 端到端浏览器门禁。
- **什么时候不该用（过度设计信号——严守 7 阶升级梯）**：
  - **2 分钟单模型可决定的任务严禁开 `/swarm` 或跑 3 阶段 LLM Council**：Swarm 内每个 worker 都是独立消耗配额的 Agent，Council 至少放大 `2N+1` 次高推理调用。日常编排必须严格执行 **Antigravity 7 阶升级梯（Escalation Ladder）**——从第 1 阶起步，仅当当前阶明确撞墙时才升阶：
    1. **Just Ask**：单聊天框对话（改写、单点 bug），最低消耗。
    2. **Sub-agents**：主线旁派生上下文隔离的只读/调研支线（最多嵌套 10 层）。
    3. **Orchestrator**：高推理规划模型（如 Gemini 4 Neon `High`）+ 低成本执行模型（如 Hydrogen），连续校验失败 2 次才回交规划者。
    4. **Workflows（`/run-workflow`）**：代理编写动态脚本对 20+ 独立文件/清单扇出批处理与汇总。
    5. **Swarm（`/swarm`）**：仅用于可拆解为 **3–4 个互不写同一文件** 的模块并行建造（`@shell` 先行 + `one module per worker` + 每 2–4 人配 1 名 verifier；休眠 worker 零消耗但并发极耗配额）。
    6. **Boost（`/boost`）**：仅付费计划；多路推理（`Orchestrator -> DeepCoder/DeepInvestigator`）对抗定位死锁/竞态等单点硬骨头。
    7. **Teamwork（`/teamwork`，课程原称 `/teamwork-preview`）**：仅付费计划；先结构化访谈定边界，再以 `Sentinel`/`Critic`/`Challenger`/`Auditor` 跑跨小时/天级长程重构。
  - 组织单厂商 `/swarm` 编制（`AGENTS.md` 三段式 brief、先只读后写权、ADK 2.x Workflow 生产图与迭代计数器）已有前置基准，详见 [verified-agent-swarm-harness-and-model-casting](verified-agent-swarm-harness-and-model-casting.md)，本文聚焦**跨厂商席位桥接、匿名评议去偏与沙盒化只读评审协议**。

## 问题本质

- **单一厂商与单一平面均不可靠**：同模型家庭或共享上下文即使拆成多角色也会继承相同盲区；而依赖 IDE 内置选角又面临上游模型下线风险（`GPT-OSS-120b` 与 `Gemini 4 Argon`、`Gemini 3.8 Flash`、`Claude 4.6` 于 `2026-11-30` 在 Free/Pro/Ultra **全计划**移除）。
- **原型级 LLM Council 存在系统性统计与安全漏洞**：`karpathy/llm-council@92e1fcc` 验证了“并发答题 → 匿名互评 → 主席汇总”骨架，但源码存在固定顺位赋标（位置偏置集中在 A）、不剔除自评、`FINAL RANKING:` 易被注入劫持、主席能看原模型名却拿不到标签映射表等缺陷，直接照搬会导致评议失真。
- **外部 CLI 评审员的“协议幻觉”与“假只读/假隔离”**：旧提示词依赖已移除的 `codex mcp-server`、误以为 `codex exec review` 会自动强制只读和校验 `--output-schema`、或忽略子 Shell 默认继承环境变量里的 `*KEY*`/`*SECRET*`/`*TOKEN*`，反而把不可信代码仓库暴露给宿主机凭据。

## 标准解法与最小实现骨架

### 1. 跨厂商席位路由：Antigravity 双池原生 + CLI/App-Server 外部桥接

根据是否需要 GPT/OpenAI 席位以及主控宿主，按以下两条路径选型：

| 方案 | 适用前提与模型席位 | 接入协议与边界 | 关键约束（2026-11-29 实测） |
|---|---|---|---|
| **Option A（双池原生）** | Antigravity Pro/Ultra 付费计划内零安装：`Gemini 4 Neon`（规划/建造）+ `Claude Opus 5.5`（主 Verifier） | `/swarm` 原生 model picker（各自独立配额池）；前置 4 设置：`Permission=Auto`、`Queued=Send immediately`、`Prevent sleep=On`、`Remote control=On` | `2026-11-30` 后 Antigravity 全计划仅保留 Gemini 4 与 Claude 5.5，**无原生 GPT 模型**（Prompt 7 的 `GPT-OSS-120b` 失效）。 |
| **Option B（三厂商 CLI 桥接）** | 任一主控 Agent（Claude Code / Antigravity）+ `ask-gemini` + `ask-gpt` | `ask-gemini` → `google-gemini/gemini-api-cli@3dcbb6e`（只读二审 & 多模态产出）；`ask-gpt` → `openai/codex@dfd76bb`（`exec --json` / `app-server`） | 高危写操作先过**5 类红线门禁**（资金、丢数据、权限、对外发信、破坏发布），最多返工 **2 轮**即升级人工裁决。 |

### 2. 生产化 3 阶段匿名 LLM Council（基于 `karpathy/llm-council@92e1fcc` 源码修复）

原版 [`karpathy/llm-council@92e1fcc`](../repos/karpathy__llm-council.md) 跑通了核心三阶段并保留人工可审计界面，但直接用于工程决策前**必须修补以下 4 处源码级缺陷**：

1. **Stage 1（并发采集与全败早退）**：
   - 并行向异构厂商模型发送**同一份无历史污染的单轮问题**（`backend/council.py#L8-L32`，`backend/openrouter.py#L56-L79`），单模型超时/失败返回 `None` 优雅降级；
   - **补齐流式端点早退守卫**：原版 `run_full_council`（`council.py#L310-L314`）在 `not stage1_results` 时短路退出，但 `/message/stream`（`backend/main.py#L152-L163`）漏检空列表导致继续调 Stage 2 白扣费——生产实现在流式与同步入口均须强校验存活模型数 `>= 2`。
2. **Stage 2（按评审员洗牌 + 剔除自评 + Schema 强约束）**：
   - **破除固定顺位位置偏置与自评**：原版 `council.py#L49-L56` 按 `COUNCIL_MODELS` 存活顺序固定赋 `Response A/B/C...` 且让模型评价自己回答。生产版必须为**每个评审员 `r` 独立随机打乱候选列表**、剔除 `r` 自身的首轮回答（leave-one-out），并记录 `per_reviewer_label_map[r]`。
   - **用 JSON Schema 取代脆弱正则切割**：原版 `parse_ranking_from_text`（`council.py#L177-L208`）按 `"FINAL RANKING:"` 切分后取 **`parts[1]`**（非 `parts[-1]`，会被问题文本或 Stage 1 恶意回答里的 `"FINAL RANKING:"` 注入劫持），且 `re.findall` 不去重、忽略数字序号、降级时把正文提及顺序当排名；`calculate_aggregate_rankings`（`#L211-L255`）对缺项不惩罚且依赖四舍五入后稳定排序破同分。生产版应要求评审员**先逐条分析优缺点，再通过 Structured Outputs / JSON Schema 输出完整无重复的候选标签全排列**，缺失或非法输出直接拒收/末位惩罚。
3. **Stage 3（全盲主席与客观事实核验）**：
   - **消除主席上下文不对称**：原版 `stage3_synthesize_final`（`council.py#L115-L174`）向主席暴露 Stage 1/2 真实 `Model:` 名称，却不传 `label_to_model` 与 `aggregate_rankings`，导致主席既认得出自家模型又无法把匿名评语对应回作者。生产版主席**仅接收匿名标签、互评原文与聚合榜单**（全盲），并在总结前主动用命令行/官方来源核查价格、版本号、CLI 参数等硬事实（对应 Prompt 9）。
4. **持久化和流式传输修复**：
   - 补齐 `backend/storage.py#L149-L154` 缺失的 `metadata` 落盘与原子重命名写入（`#L77-L78`）+ UUID 路径校验（`#L18`），客户端用 `\n\n` 事件帧缓冲区替换单次 `read()` 切片 `split('\n')`（`frontend/src/api.js#L99-L112`），并在后端加鉴权（避免 `0.0.0.0:8001` 裸露）。

### 3. OS 沙盒化外部 CLI 评审与无状态网关契约

- **Codex CLI / App-Server 只读评审（`openai/codex@dfd76bb`）**：
  - **精确接入点**：`dfd76bb` 的 `Subcommand` 枚举**已无 `codex mcp-server`**（`codex-rs/cli/src/main.rs#L146-L247`；`codex mcp` 仅为管理外部 MCP 客户端的工具，`cli/src/mcp_cmd.rs#L74-L82`）。一次性非交互评审统一用 **`codex exec --json`**（嵌入 `InProcessAppServerClient`，`exec/src/lib.rs#L1069-L1075`）；长会话/多轮复用 JSON-RPC 2.0 守护进程 **`codex app-server`**（`cli/src/main.rs#L1291-L1379`）。
  - **无头审批与 `exec review` 陷阱绕开**：`codex exec` 未注册 `-a/--ask-for-approval`（仅 TUI 有），遇到审批请求会直接拒绝并置 `error_seen = true`（`exec/src/lib.rs#L2398-L2530`），无头必传 `-c approval_policy="never"`；非 Git 目录必加 `--skip-git-repo-check`（`#L1050-L1056`）。同时 **`codex exec review` 会静默忽略 `--output-schema`**（`#L958-L962`）且 **`ReviewTask` 继承父级 `permission_profile` 而不强制切换为只读**（`core/src/tasks/review.rs#L105-L126`）。因此强制只读 + 结构化 JSON Schema 裁决应走 **`codex exec --sandbox read-only`**（并用 `-o` 预绑定无符号链接描述符 `BoundOutput::open`，`exec-server/src/no_follow/mod.rs#L34-L80`）；若使用 `codex review --uncommitted` 必须显式加 `--sandbox read-only` 并消费其自带 `ReviewOutputEvent` JSON（`tasks/review.rs#L192-L200`）。
  - **OS 内核防越狱与密钥清洗**：macOS Seatbelt（`/usr/bin/sandbox-exec`，`(deny default)` + `protected_ancestors` `deny file-write-unlink` 堵死 `mv` 父目录逃逸，封禁 XPC/`system-fcntl` 80/110/`TIOCSTI`，`seatbelt.rs#L105, #L815-L985`）与 Linux `bwrap` + `PR_SET_NO_NEW_PRIVS` + Seccomp BPF（拦截 `ptrace`/`io_uring_*`/x32 及非 `AF_UNIX` 网络调用，拒用旧 Landlock，`linux_run_main.rs#L149-L346`, `seccomp.rs#L1-L153`）共同保护 `.git`/`.agents`/`.codex`/`.aws` 与外链 `gitdir`（`permissions.rs#L2394-L2437`）。**关键密钥陷阱**：内置 OpenAI Provider 不读 `OPENAI_API_KEY`（`model-provider-info/src/lib.rs#L574-L620`），`codex exec` 读 `CODEX_API_KEY`（而 `codex app-server` 默认 **`enable_codex_api_key_env = false`** 禁用之，`app-server/src/config_manager.rs#L470`）；且 `ShellEnvironmentPolicy::default()` 默认 `ignore_default_excludes = true`（`protocol/src/config_types.rs#L273-L283`），跑不可信代码评审时必须传 **`-c shell_environment_policy.ignore_default_excludes=false`**（或 `inherit="core"`）清洗子 Shell 中的 `*KEY*`/`*SECRET*`/`*TOKEN*`。
- **无状态 Gemini CLI（`google-gemini/gemini-api-cli@3dcbb6e`）**：
  - 所有意图命令皆为 Interactions API `CreateInteraction` 预设体（`intent_image.go#L132-L141`）；只读二审或多模态产出时，stdout 仅输出绝对路径或 `{path, kind, mime_type, size_bytes, response_id, status}` 信封（`artifact.go#L198-L228`），诊断走 `stderr`，退出码 `0/1/2/3`（`clierrors.go#L22-L97`），`--dry-run` 零网络零钥匙串（`config.go#L365-L380`），具备同源重定向与媒体下载禁回环 SSRF 护栏。

### 4. 最小实现骨架（CLI 桥接 + 盲审洗牌 Council）

```bash
# 1) 沙盒化 Codex 只读结构化审查（独立临时 schema 与预绑定输出文件，清洗子 Shell 密钥）
codex exec \
  --sandbox read-only \
  -c approval_policy="never" \
  -c shell_environment_policy.ignore_default_excludes=false \
  --skip-git-repo-check --ephemeral \
  --output-schema /path/to/review_schema.json \
  -o /path/to/codex_review.json \
  --json "Review uncommitted changes for money, data-loss, auth, and release risks."

# 2) 无状态 Gemini CLI 离线预检 & 二审（校验 checksum 后安装，避免 curl|bash）
gemini-api agent run --dry-run --model gemini-4-neon "Compare Option A vs B..."
gemini-api agent run --stream=false --output-format json "Analyze risks in ./diff.patch"
```

```python
# 3) 生产化 3-Stage LLM Council 核心去偏逻辑（修补 karpathy/llm-council@92e1fcc）
def run_blind_council(query: str, members: list[Adapter], chairman: Adapter):
    # Stage 1: 无状态并发作答，存活校验 >= 2
    s1 = {m.id: ans for m, ans in parallel_ask(members, query) if ans}
    assert len(s1) >= 2, "Stage 1 insufficient quorum"

    # Stage 2: 按评审员独立洗牌 + 剔除自评 + JSON Schema 全排列输出
    peer_maps, reviews = {}, {}
    for reviewer in members:
        candidates = [mid for mid in s1 if mid != reviewer.id]  # 剔除自评
        random.shuffle(candidates)                              # 消除位置偏置
        labels = [chr(65 + i) for i in range(len(candidates))]
        peer_maps[reviewer.id] = dict(zip(labels, candidates))
        anonymized = {lbl: s1[mid] for lbl, mid in peer_maps[reviewer.id].items()}
        reviews[reviewer.id] = reviewer.rank_with_json_schema(query, anonymized)  # 禁正则 split

    # Stage 3: 全盲主席（不暴露真实 Model 名，只传盲化标签映射后的跨审聚合分 + 硬事实核验指令）
    agg = aggregate_borda(reviews, peer_maps)
    return chairman.synthesize_blinded(query, anonymized_pool=s1, reviews=reviews, aggregate=agg)
```

- **Web 交付端的浏览器实测 Verifier 硬门槛（Prompt 4）**：任何 UI/全栈 Swarm 交付前，由异模型 Verifier 在真实浏览器强制执行四项检查，任一失败立即退回原撰写 worker（不许由他人代改）：① 逐个点击页面所有按钮确认交互闭环；② 控制台零报错（zero console errors）；③ `1280×720` 桌面端与手机窄屏均无元素重叠遮挡；④ 页面刷新后数据持久化存活。

## 反模式与常见踩坑

- **踩坑 1：继续照搬 `GPT-OSS-120b` 做 IDE 内置三方审校**：`antigravity.google/docs/models.md`（2026-11-29 核对）明确标记 `GPT-OSS-120b*`（连同 `Gemini 4 Argon*`、`Gemini 3.8 Flash*`、`Claude 4.6*`）将于 **`2026-11-30` 在 Free/Pro/Ultra 全计划移除**，并非原文误称的“仅 Free 计划离开”。到期后 Prompt 7 原样执行必挂，GPT 席位必须改为调用 `openai/codex`（`exec --json` 或 `app-server`，切勿写死已移除的 `codex mcp-server`）。
- **踩坑 2：自定义 Subagent `tools` 错名导致进程挂死（Hang）**：`antigravity.google/docs/subagents.md` 载有 `Known issue (tool validation)`——在 `.agents/agents/*.md` 的 `tools` 白名单写入未映射或拼写错误的工具名，可能导致 subagent 在运行期挂死。官方旧示例表仍混用旧 IDE 工具名（`view_file`、`replace_file_content`、`grep_search`），而 Antigravity 2.0 App 实际工具名为 `read_file`、`edit_file`、`write_file`、`run_command`。生成只读 `reviewer` 后必须先跑单步冒烟测试；另 `/automation` 新建任务在 `sidecar.json` 中默认 `Paused` 且无人值守运行会自动拒批未预授权的路径读取，须在试跑中记录精确 `agent_permissions`。
- **踩坑 3：照抄 `karpathy/llm-council` 导致位置偏置、注入劫持与半盲泄露**：`split("FINAL RANKING:")` 取 `parts[1]` 可被用户输入或 Stage 1 响应伪造；Stage 2 不洗牌固定推高 `Response A` 且含自评；Stage 3 传真模型 ID 却丢 `label_to_model` 令主席无法对照互评；`/message/stream` 在 Stage 1 全败后仍触发 Stage 2 扣费；客户端 SSE 缺跨块缓冲及后端不持久化 `metadata` 导致刷新丢榜单。
- **踩坑 4：盲信 `gemini-api` 一键安装脚本与误配 `codex` 环境密钥**：`gemini-api-cli` 的 `scripts/install.sh#L75-L90` 与 `install.ps1` **完全跳过 `checksums.txt` 校验**且发布产物无签名/SBOM（`GEMINI_CLI_AGENT_MODE` 亦未实现），生产环境改用 `go install ...@<pinned-tag>` 或人工验哈希；`codex` 在无头端忽略 `OPENAI_API_KEY`（需 `CODEX_API_KEY` 或 `auth.json`，且 `app-server` 禁用 `CODEX_API_KEY` 环境变量），且默认 `ignore_default_excludes=true` 会向子 Shell 透传环境变量密钥，Windows 默认未开沙箱时 `workspace-write` 会静默降级为只读（`config_toml.rs#L873-L886`）。
- **踩坑 5：把多模型工作流规范塞进常驻 `AGENTS.md`/`CLAUDE.md` 引发前缀膨胀**：将 Prompt 8 整套 `ask-gemini`/`ask-gpt`/红线清单硬写入全局常驻指令，会让每一次 10 秒小改都吞入无关上下文并冲淡主指令权重；全局规则应保持极简（仅留 1 行路由触发词），把 `ask-gemini`/`ask-gpt` 与 Council 流程封装进按需触发的 Skill（参见 google-agent-stack-protocols-and-runtimes）。
- **踩坑 6：把赞助评测与社媒自述跑分当成硬指标，以及 ADK 2.x 无限回环**：`@gregisenberg`（`status/2123943441017028866`）已明确披露其 5 天 Neon 实测为 Google 赞助与抢先体验内容，Theo 与 `@_mohansolo` 的 SWE-sweep（12.8%→39.0%）亦为未独立复现的社媒声明；落地 Prompt 10 的 ADK 2.x“2 轮质检闭环”时，因 `workflow/_workflow.py#L449-L551` 为无内置轮次上限的 `while True`，必须在 `FunctionNode` 手写轮次计数器守卫（详见 [verified-agent-swarm-harness-and-model-casting](verified-agent-swarm-harness-and-model-casting.md)）。

## 源码锚点与参考

- 源码实例：[`karpathy/llm-council@92e1fcc`](../repos/karpathy__llm-council.md) · `openai/codex@dfd76bb` · [`google-gemini/gemini-api-cli@3dcbb6e`](../repos/google-gemini__gemini-api-cli.md) · [`google/adk-python@03725e8`](../repos/google__adk-python.md)
- 关联模式：[verified-agent-swarm-harness-and-model-casting](verified-agent-swarm-harness-and-model-casting.md) · google-agent-stack-protocols-and-runtimes
