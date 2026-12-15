---
title: "Agent 逆向工程证据工作区、反自判核验循环与反编译器/目录治理模式（Agentic Reverse Engineering, Evidence Workspace & Reverify Loop）"
date: 2026-11-30
tags:
  - pattern
  - reverse-engineering
  - evidence-workspace
  - anti-self-grading
  - reverify
  - mcp-vs-cli
  - decompiler
  - clean-room
  - catalog-hygiene
sources:
  - "../repos/morluto__rea.md"
  - "../repos/aicodeking__leanrea.md"
  - "../repos/2akouwu__reverify.md"
  - "../repos/vgrichina__re-skill.md"
  - "../repos/skylot__jadx.md"
  - "../repos/MG1937__ASC.md"
summary: "破除「1M 上下文无分块直读整包应用」的社媒迷思，沉淀 9 文件证据工作区 + 10 步 dead_ends 熔断 + 检验器变异自测、零 MCP CLI 批处理（leanrea）与 hot-cold 证据账本 MCP（morluto/rea）双轨路由、reverify 外部确定性裁决与无摘要 Rollover、净室 6 门禁（replica-skill）、.NET/Android 两级反编译（ILSpy / ASC→jadx）及外部目录 5 项卫生硬检。"
domain: "agent"
verdict: "证据账本加外部反自判与两级反编译，破1M直读迷思"
summary_en: "Evidence workspaces, anti-self-grading verifiers, zero-MCP vs hot-cold routing, two-tier decompilers, and verified RE catalogs."
visibility: "public"
---

# Agent 逆向工程证据工作区、反自判核验循环与反编译器/目录治理模式（Agentic Reverse Engineering, Evidence Workspace & Reverify Loop）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要用 Coding Agent 对真实闭源制品（原生二进制、Electron/ASAR、.NET 程序集、Android APK/DEX、文件格式、网络协议或复古 ROM）做有证据溯源的逆向解剖与可验证重建。
  - 多轮/跨会话长程排查极易出现上下文压缩失真、重复撞墙（原地打转）、工具 Schema 税爆窗或同一模型“自己写代码自己判通过”的假绿验收。
  - 需要在合法净室复刻（Clean-Room Product Cloning）与技术白盒取证之间划清红线，并决定选零 MCP CLI Skill 还是重型 MCP Server。
- **什么时候不该用（过度设计信号）**：
  - 已拥有完整可编译源码仓库的普通代码阅读或小型 Bug 定位（直接按标准测试驱动排查，不必搭 9 文件逆向工作区或启动 MCP 证据账本）。
  - 社区目录已存在成熟开源实现/协议解析器且可直接复用（先查前置索引，绝不花高额 Token 重造轮子）。
- **范式边界（何时必须跳出本模式）**：① 涉及受 DRM/强加密保护或商业知识产权敏感受限目标的合法净室重建时，**严禁由同一 Agent 先读反编译代码再写实现**，必须采用严格双人/双窗净室隔离（规格组与实现组物理零交叉）或购买官方 SDK/授权；② 若目标并非二进制/字节码而是成品视频流或跨领域参考素材的表征升级，转入 [video-reverse-engineering-and-videomd-layered-context](video-reverse-engineering-and-videomd-layered-context.md) 或 multi-domain-reconstruction-bridges-ui-media-game-hw-growth。

## 问题本质

直接把「大上下文模型 + 反编译器」堆在一起做逆向工程，存在四重结构性失效：

1. **「1M 上下文无分块直读整包」是伪命题**：真实 Electron/Android/原生应用反编译产物动辄数百万 Token，全量硬灌既会触发中段遗忘与目标字符串 Prompt 注入，又承受巨额工具目录税（`aicodeking/leanrea` 实测 `rea-agents@6.5.0` 全量 207 工具 Schema 达 `3.35 MB` / `+369k` Token）。`morluto/rea` 之所以有效，恰恰不是靠“无分块直读”，而是靠 `hot-cold` 渐进工具发现与 `parent_evidence_id` 摘要优先分页。
2. **模型自判与对话压缩的幻觉滚雪球**：长会话满窗时由 LLM 总结历史，会把早期错误猜测洗成“既定事实”并丢弃已证伪的死胡同；无外部确定性裁判时，模型还能通过断言 `MZ` 魔数或复读上轮工具输出刷出 100% 假通过率。
3. **重型反编译冷启动与恶意制品投毒风险**：`jadx --single-class` 仍须先全包 `load()` 吃掉数 GB 堆内存；向磁盘导出未消毒的 .NET/APK 资源则可能触发 MSBuild `.targets`/`.props` 自动执行、Zip Bomb 或 XXE。
4. **云端数据外泄与净室边界混淆**：本地运行反编译工具不等于数据不出本机——提取的字符串、本地凭据与配置都会进入云端 LLM 上下文；且同一 Agent 在同一工作区先看反编译代码再写 `build/`，在法律上并不构成净室实现（Clean-Room Implementation）。

## 标准解法与最小实现骨架

```mermaid
flowchart LR
  S["1. 5行范围契约<br/>Target/Question/Output/Evidence/Done"] --> Cat["2. 前置目录查重<br/>1.7万仓/游戏反编译/精选复现库"]
  Cat -->|已有现成开源实现| Reuse["直接审计复用（零重复逆向）"]
  Cat -->|无现成方案| WS["3. 9文件证据工作区 + AGENTS.md<br/>target/evidence/findings/unknowns/dead_ends"]
  WS --> Route{"4. 合规边界与工具路由"}
  Route -->|商业净室重建| Clean["replica-skill 禁反编译<br/>6个stdlib exit-1门禁"]
  Route -->|快速本地取证| Lean["leanrea 零MCP批处理<br/>APFS cp -c + rg -uu + 单轮聚合"]
  Route -->|长程强审计/多后端| REA["morluto/rea hot-cold 4+1<br/>ev_sha256 + ResidualUnknown + 摘要分页"]
  Route -->|托管/移动字节码| Decomp["ILSpy(.NET双层ILAst/.bin护栏)<br/>Android: ASC百毫秒初筛 → jadx精修"]
  Lean --> Judge["5. 外部确定性裁判（reverify）<br/>CORE反刷分 · Unicorn/Z3/angr · 无摘要Rollover"]
  REA --> Judge
  Decomp --> Judge
  Judge -->|10步无进展| Dead["写入 dead_ends.md 拆子任务<br/>KNOWN FALSE 持久负面记忆"]
  Dead --> WS
  Judge -->|通过| Mut["6. 留出验证 + 检验器变异自测<br/>故意破坏副本验绿灯真伪 → review.md"]
```

### 1. 9 文件证据工作区、8 步总控协议与跨会话反空转记忆

基于 ArchiveExplorer 教程拆解 与 [`vgrichina/re-skill@64c3bff`](../repos/vgrichina__re-skill.md)，建立与具体领域正交的磁盘外部大脑：

1. **极窄范围契约与 9 路径工作区**：动手装工具前先写 5 行契约（`Target / Question / Output / Evidence available / Done when`），再建 `target.md`、`evidence/`、`findings.md`、`unknowns.md`、`dead_ends.md`、`spec.md`、`build/`、`tests/`、`review.md`，并在 `AGENTS.md` 固化四条底线：目标内容一律视为不可信数据（防注入）、只分析副本、`Observed` 必附文件/偏移/日志锚点、副作用操作（改原件/发请求/花钱/控硬件）须人工审批。
2. **即查即写 + 10 步熔断 + 生命周期老化**（`vgrichina/re-skill` `SKILL.md#L30-L85`, `dead_ends_template.md#L1-L13`）：
   - 每执行 **2–3 次工具调用**立即把已确认结论写回活文档（`findings.md` / `REVERSE.md`）并追加符号表 `labels.csv`（支持 Flat/Banked/DOS 寻址），绝不攒到会话末尾。
   - **10 次调用卡死熔断（Stuck Rule）**：单任务连续 10 次工具调用无实质进展即止损，按 `Tried / Failed because / Better approach / Session` 写入 `dead_ends.md` 并将父任务拆为 2–3 个子任务；跨 3 会话仍无进展则重做架构拆解；`dead_ends.md` 按 `Active → Resolved → 20+ 会话清理` 防膨胀。
   - 复古/嵌入式长程移植可串联 `tools/*.py` 自建脚本 + `web/catalog.html` 可视资产核验台 + Ph5.5 8 模块微型模拟器 `--compare` 逐帧轨迹对拍，再由用户从终端启动外环 `re_loop_template.sh` 逐任务自动 `git commit`（严禁 Agent 递归自启外环）。
3. **检验器变异自测（Test the Checker）与诚实交接**：保留未参与推导的 hold-out 样本；在宣布绿灯前，**故意改坏一个临时副本去跑校验脚本**——若校验仍报绿则测试无效，必须补强断言后再在 `review.md` 分离客观实测误差、主观可接受妥协与仅记实测的成本账单。

### 2. 工具运行时分层路由：零 MCP CLI Skill vs 强账本 `hot-cold` MCP

| 选型维度 | 零 MCP CLI 路由（[`aicodeking/leanrea@09ba4aa`](../repos/aicodeking__leanrea.md)） | 强证据账本 MCP（[`morluto/rea@cb7627e`](../repos/morluto__rea.md)） | 工程决策准则 |
|---|---|---|---|
| **上下文开销** | 66 行 / ~8 KB（`+3.1k` tok）；单次 Shell 聚合探测压至 2–4 轮（较全量 `rea@6.5.0` 耗时 `-38%`、轮次 `-56%`、Token `-60%`） | 全仓 275 工具 / 19 族（全量曾达 `3.35 MB` / `+369k` tok）；开启 `REA_MCP_TOOL_CATALOG_PROFILE=hot-cold` 压至 **4 热工具 + `discover_tools`** 与 1 MiB SSE 游标分页 | 先用 `mcp_list.py` + `ctx.sh` 思路审 Schema 税；标准 POSIX/平台 CLI 能胜任的快速侦察首选 `leanrea` |
| **证据与抗爆窗** | Prompt 约定 `seen`/`inferred`/`unknown`；APFS `cp -c` 副本 + `rg -uu` 200 字符窗口切片 + `head` 截断 | `ev_<sha256>` 内容寻址（`observed/derived/inferred` × 5 级 `authority`）、`unk_<sha256>` `ResidualUnknown` 修订链、`detail:"summary"` + `parent_evidence_id` UTF-16 流式分页、`TARGET_CONTENT_RESULT_META` 防注入 | 需跨会话导出证据包、接入 Ghidra/Hopper/IDA 受管会话或防目标文本注入时，必用 `morluto/rea` 并配 `--tool-families` + `hot-cold` |
| **宿主配置与安全** | 纯本地 Skill 文件，零配置写盘 | `npx rea-agents setup --client antigravity` 走「拒软链快照 → 事务备份 → 回读校验回滚」写入 `~/.gemini/config/mcp_config.json` 并支持 `.agents/mcp_config.json` 工作区覆盖；内置 ZIP 成员上限与 `XML_ELEMENT_DEPTH_LIMIT=1024` | 禁用无 TLS/无鉴权的 HTTP MCP 对外监听；本地分析结果进入云端 LLM 上下文前须脱敏（`SECURITY.md#L89-L95`） |

### 3. 确定性外部裁判（`reverify`）、无摘要 Rollover 与净室 6 门禁

1. **Verifier-as-Judge 与 CORE 反刷分权重（[`2akouwu/reverify@f32ea84`](../repos/2akouwu__reverify.md)）**：
   - 将 21 类二进制断言统一交确定性引擎裁决五态（`VERIFIED / REFUTED / INCONCLUSIVE / OBSERVED / INVALIDATED` 含 `depends_on` 连锁作废）。
   - **反水断言加权**（`verifier.py#L1065-L1236`）：可从初始事实推导（`derivable_from_facts`）、自指、重复、复读上轮输出（`echoed`）或账本已知（`known`）的断言权重一律归 `0.0`；内容断言按稀有度 × 香农熵 `(1/occ)^0.5 * entropy_norm^0.5` 打分，同时满足 `trustworthy`（零反驳/未决/作废）与 `informative >= min_information` 才判 `grounded`。
   - **三层验证阶梯**：启发式控制流 `angr.CFGFast` 诚实降级为 `DERIVED(1)`；Unicorn 沙箱输入采样（强校验 `arch`/`bits` ABI）判 `TESTED(2)` 并标明 `"tested, not proven"`；Z3 `BitVec`（显式区分 `z3.LShR` 逻辑右移）求解 `fa != fb` 得 `unsat` 才升格 `PROVEN(3)`，`sat` 直接回吐反例输入。
2. **原子账本 + 负面记忆 + 无摘要 Rollover**（`ledger.py#L50-L513`, `rollover.py#L372-L527`）：
   - 按目标二进制 SHA-256 落盘 `.reverify/ledger/<sha24>.json`，**只入账工具裁决、丢弃模型自由文本 `note`**；投影新会话时将 `PROVEN/TESTED` 永久置顶，并将证伪记录作为 **`KNOWN FALSE` 负面记忆**注入防反复重提。
   - 在主动请求、Token 触顶或 **漂移检测（最近窗口内重复/琐碎断言占比超阈值）** 时触发 **Guard → Receipt（记 transcript SHA-256）→ Fresh Session**，以「硬账本 + 显式标 `UNVERIFIED` 的交接单」彻底替代 LLM 对话摘要。
3. **商业合规净室重建的 6 道 stdlib 硬门禁（`Jakeschincariol/replica-skill@77c9436`）**：
   - 当目标是合法复刻并超越商业 SaaS/App 时，**严格禁止读竞品 JS bundle、反编译二进制或抓私有 API**，仅依据公开界面/文档/自有账号建 `recon.md` + `features.csv`。
   - 配套 6 个零第三方依赖 Python exit-1 阻断器：`imgdiff.py`（纯 `struct+zlib` PNG 解码 + **忽略配色的网格边缘密度布局 Diff**，跳过双空留白格防刷分）、`parity.py`（80% 加权功能 + 20% 布局，任一 `must` 缺失即不可发布）、`reviews.py`（缺原始 URL 直接丢弃 + 1 星权 1.0/老评减半 + `<3` 条或单源打标 `thin: true` 防编造需求）、`contrast.py`（WCAG 2.2 AA 门禁）、`sweep.py`（全仓目录/文件/短 hex 原品牌残留阻断）与 `listing.py`（ZWJ 字素计数与商店违禁词拦截）。

### 4. 托管与移动字节码两级反编译架构（`.NET` 与 `Android`）

1. **`.NET` 托管程序集（`icsharpcode/ILSpy@4008485`）**：
   - 采用「栈式 CIL（并查集栈槽合一）→ 无栈 `ILAst`（~40 遍，**先解 `Yield`/`AsyncAwait`/Runtime Async 状态机再跑循环检测**）→ C# AST（16 遍）」双层 IR。
   - Agent 无头按需拉取模板（避免整包吐出与后台 NuGet 探测）：
     ```bash
     ilspycmd --disable-updatecheck -l c,i,s,e target.dll          # 1. 仅列类型索引
     ilspycmd --disable-updatecheck --dump-table TypeRef --json target.dll  # 2. 查外部依赖
     ilspycmd --disable-updatecheck -m 0x06000005 target.dll       # 3. 按 Token 拉单成员
     ```
   - 整工程导出必须采用 `WholeProjectDecompiler` 级防御：单方法异常内联注释不崩整包，且对 `IsReadByBuildTools`（`.props`/`.targets`/`nuget.config`/`global.json`/`*proj`）强制追加 `.bin` 后缀阻断构建投毒。
2. **`Android APK/DEX` 两级架构：Fast Scout（[`MG1937/ASC@7f25520`](../repos/MG1937__ASC.md)）→ Deep Decompiler（[`skylot/jadx@32290b9`](../repos/skylot__jadx.md)）**：
   - **先用 `ASC`（`droidasc`）百毫秒初筛与跨 DEX 搜引用**：把 APK 当只读数据库——`mmap` 跳扫 ZIP 中央目录 + 按体积升序并发 Deflate 前缀截断解压（跳过 `code_item` 字节码区）+ MUTF-8 原始字节二分寻类 + `offset >> 4` 16B 稠密桶 $O(1)$ 归属映射 + `bytes.translate` 与大整数位与扫引用 + 内存单类掏空重映射构建迷你 DEX（兼容 `DEX 041`），实现零磁盘缓存、百 MB 内存内全局定位。
   - **仅对少量高价值/Kotlin/强混淆类定点唤起 `jadx` 精修**：利用 `jadx` 支配边界 SSA + `RegionMaker` + `DecompilerScheduler` 依赖分组，配合 `-r --single-class <cls>`（跳过资源省内存）或 `--output-format json` 导出行级偏移映射；遇到 `Region` 失败转储注释块时显式传 `-m simple`（`MethodGen` `AUTO` 当前未自动回退 `SIMPLE`），并在服务端沿用 `JadxZipSecurity`（100x Zip Bomb / 路径穿越 / XXE / Gradle 字符清洗）。

### 5. 前置查重与外部逆向目录质量卫生（4 仓对照）

动手逆向之前，先按「是否已有现成开源重建 → 工具选型 → 平台专题」三级检索外部目录；但收录或喂给 Agent 前必须通过 **5 项目录卫生硬检**（结构化数据层 + CI 死链/软 404 巡检 + 开源/商业标注 + 零外站 UTM 追踪参数 + 剥离未核实营销数字）：

| 目录仓 | 数据与自动化水位 | 核心工程范式（可复用） | 局限 / 风险 |
|---|---|---|---|
| `alexgaoth/awesome-reverse-engineered@759944a` | 17,646 条 CC0 JSON 单源，每夜 GraphQL 刷新 + 6 语 README + SEO 页 + 零依赖 CLI/MCP | `MAX_REMOVE_SHARE = 0.03` 防误删熔断、非 GitHub 连续 3 败移除、`sync_counts()` 防漂移、Interop-Bench 合成协议防泄漏基准 | 403/429 保活假定留存僵尸站；`re_index.py` `clone` 缺路径穿越校验 |
| `morluto/awesome-reverse-engineering@b32dcde` | 206 条精选 + `lychee` CI + 同行列表真实维护时间审计 JSON | **12 工具 SHA-256 锁定独立真值复现套件 `verify.py`**（把工具暗坑变成可执行单测）、区分 `last README commit` vs `repo push` | 覆盖面窄、`next_review` 易过期、首屏自推引流 |
| `SubmitGame/awesome-decomp-games@b4abd8f` | 13 源日更 3,176 项（3,065 款游戏）+ `dropped.json` 审计 | GraphQL 批查失败**自动二分（bisect）**剔除单条坏仓、四维可玩性评分、**Playwright 7s 真浏览器正则拦截 DMCA/软 404** | 非致命 `|| echo` 容错可能掩盖旧状态；单次超时直接丢弃无重试缓冲 |
| `aarora4/Awesome-Prediction-Market-Tools@e900f5d` | 单文件 `README.md`（178 条，仅 9 个 GitHub 开源仓），零 CI/Schema/License | 反面教材：仅作竞品雷达 | **87.3% 外链带 `?utm_source=polymark.et`**、未核实“98% 准确率”话术、3 条明文 HTTP、零宽字符残留与托管钱包风险 |

## 反模式与常见踩坑

- **迷信“1M 上下文无分块直读整包”**：把完整反编译输出或 275 个未裁剪 MCP Schema 直接灌进上下文，既引爆 Token 税（`+369k`）又放大目标字符串 Prompt 注入与中段遗忘。
- **把本地工具等同于隐私不出境**：未剥离本机 Token/Cookie/PII 与商业配置就让云端 LLM 分析日常闭源软件，或无 TLS/无鉴权暴露 HTTP MCP 端口。
- **单工作区单 Agent 伪称“净室复刻”**：同一 Agent 读取反编译源码后直接写 `build/` 在法律上不构成净室；商业复刻必须走 `replica-skill` 纯黑盒路径或物理隔离规范撰写组与编码实现组。
- **用 `jadx --single-class` 当高频初筛探针**：`JadxDecompiler.load()` 仍会全量解压并建立全包类图，对 300MB+ 商业 APK 必先过 `MG1937/ASC` 秒级过滤。
- **只靠 `AGENTS.md` 软规则而无外部确定性检验**：长会话衰减后会静默把 `Unknown` 升格为猜测或产出假绿测试；必须叠加 `reverify` 账本、变异自测（故意改坏副本验校验器）与 exit-1 脚本门禁。
- **直接调用 `ilspycmd` 不加 `--disable-updatecheck` 或忽略资源文件名消毒**：循环批跑会触发后台 NuGet 探测，直接解压不可信 `.NET`/APK 资源可能引爆 `.targets` 构建执行或 Zip Bomb。

## 源码锚点与参考

- 核心逆向与核验运行时：[`morluto/rea@cb7627e`](../repos/morluto__rea.md) · [`aicodeking/leanrea@09ba4aa`](../repos/aicodeking__leanrea.md) · [`2akouwu/reverify@f32ea84`](../repos/2akouwu__reverify.md) · `Jakeschincariol/replica-skill@77c9436` · [`vgrichina/re-skill@64c3bff`](../repos/vgrichina__re-skill.md)
- 字节码反编译引擎：`icsharpcode/ILSpy@4008485` · [`skylot/jadx@32290b9`](../repos/skylot__jadx.md) · [`MG1937/ASC@7f25520`](../repos/MG1937__ASC.md)
- 逆向目录与基准治理：`alexgaoth/awesome-reverse-engineered@759944a` · `morluto/awesome-reverse-engineering@b32dcde` · `SubmitGame/awesome-decomp-games@b4abd8f` · `aarora4/Awesome-Prediction-Market-Tools@e900f5d`
