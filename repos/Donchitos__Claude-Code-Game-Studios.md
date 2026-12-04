---
title: "Donchitos/Claude-Code-Game-Studios"
date: 2026-11-30
repo: "Donchitos/Claude-Code-Game-Studios"
commit: "abc0de7"
tags:
  - game-dev
  - multi-agent
  - claude-code
  - hooks
  - deterministic-testing
  - governance
summary: "面向独立游戏研发的 Claude Code 工作室级治理框架（v1.3.0，MIT）：表层由 49 个分层角色 Agent 与 78 个工作流 Skill 组成，底层由零 Python 依赖的 Bash/PowerShell 多语种钩子、只产事实不判死刑的守卫脚本、内容哈希增量审阅回执与确定性浏览器回放驱动器支撑。"
domain: "agent"
verdict: "49角色配纯Shell守卫与确定性回放的游研治理框架"
summary_en: "49-agent, 78-skill game studio harness with polyglot Bash/PS hooks, observation-only guards, hash receipts, and deterministic JS replay."
visibility: "public"
---

# Donchitos/Claude-Code-Game-Studios

> 仓库地址：https://github.com/Donchitos/Claude-Code-Game-Studios · 审计版本：`Donchitos/Claude-Code-Game-Studios@abc0de7`（`v1.3.0`） · 审计日期：2026-11-30

## 定位与解决的真问题

- **核心定位与目标用户**：将完整独立游戏工作室组织架构（创意/技术总监 → 部门主管 → Godot/Unity/Unreal/Web 引擎专家）与工程护栏打包进单仓模板的 Claude Code 协作研发框架（`CLAUDE.md#L1-L81`, `project.yaml#L1-L27`）。
- **相比常规做法解决的关键痛点**：
  1. **抑制「一句话全自动乱改」导致的跨系统雪崩**：游戏工程中改一处数值表、UI 字符串或 `.uasset` 极易破坏场景引用与本地化冻结；项目强制执行 `Question -> Options -> Decision -> Draft -> Approval` 人类拍板协议，并通过 `.claude/settings.json` 封禁直接编辑 `.uasset`/`.umap`、读写 `.env*` 及破坏性 Git 命令（`CLAUDE.md#L47-L61`, `.claude/settings.json#L45-L176`）。
  2. **防止设计长文档撑爆上下文与全量重复审校**：`validate-read.sh` 拦截超过 40KB 设计文档的无范围整读并回吐章节行号目录；`review-receipts.sh` 用内容/章节 SHA-1 回执实现跨会话增量复审（`.claude/hooks/validate-read.sh#L15-L109`, `.claude/scripts/review-receipts.sh#L4-L92`）。
  3. **消除 Web 原型游戏自动化验收的时间与随机性漂移**：`one-shot-driver.js` 在页面脚本加载前接管时钟、随机数、请求帧与离线音频上下文，把「能不能玩通、掉不掉帧」变成可逐帧哈希比对的确定性 TSV 观测流（`.claude/scripts/one-shot-driver.js#L1-L150`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：运行时守卫与状态脚本严格限定为 **Bash 3.2 + BWK `awk`（零 Python 依赖）**，确保 macOS 原生旧版 Bash 与 Windows Git Bash 开箱即跑（`.claude/scripts/write-guard.sh#L69-L74`）；Web 一镜到底测试驱动为原生 ES5 JavaScript（`one-shot-driver.js`）；框架自身回归测试套件使用 `pytest`（`studio-tests/`）；开源协议为 **MIT**（`LICENSE`）。
- **关键目录树与职责划分**：
  - `.claude/agents/`（**49 个角色定义**）：覆盖总监层（如 `creative-director` 锁死 `model: opus` 且 `disallowedTools: Bash`）、专业程序员/策划/美术/QA 及引擎专精组（Godot 5 个、Unity 5 个、Unreal 5 个，`CLAUDE.md#L3-L16`, `.claude/agents/creative-director.md#L1-L10`）。
  - `.claude/skills/`（**78 个 `SKILL.md` 工作流**）：覆盖立项引导（`/start`、`/prototype`、`/setup-engine`）、生产拆解（`/create-epics`、`/dev-story`、`/cut`）、多部门会审（`/team-combat`、`/team-qa`、`/review-all-gdds`）与发布门禁（`/gate-check`、`/release-checklist`）。
  - `.claude/hooks/`（**18 个生命周期钩子**）& `.claude/settings.json`：挂载 `SessionStart`、`PreToolUse`（`Bash|PowerShell`、`Write|Edit`、`Read`）、`PostToolUse`、`PreCompact`、`Stop`、`SubagentStart`、`SubagentStop` 全链路钩子（`.claude/settings.json#L178-L321`）。
  - `.claude/scripts/`（**54 个确定性观测与脚手架脚本**）：`write-guard.sh`、`read-guard.sh`、`registry.sh`、`review-receipts.sh`、`adr-dep-graph.sh`、`one-shot-driver.js`、`godot-parse-check.gd` 等。
  - `.claude/engines/` & `.claude/genres/` & `.claude/rules/`：四引擎代码/测试/冒烟命令映射表（`.claude/engines/engines.tsv#L1-L5`）、玩法品类基因芯片库（`chipsets.yaml`）与 14 份按需规则。
  - `project.yaml` & `production/session-state/active.md`：项目配置唯一事实源与抗上下文压缩会话检查点（`CLAUDE.md#L30-L40,L76-L78`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **Bash/PowerShell 双解释器多语种（Polyglot）钩子外壳与快速短路**（`.claude/settings.json#L184-L186`, `.claude/hooks/validate-write.sh#L51-L98`）：
   - Windows 用户默认 Shell 可能是 PowerShell 而非 Bash；`.settings.json` 所有钩子命令均写成 ``echo `# <#` >/dev/null; bash "$CLAUDE_PROJECT_DIR/.claude/hooks/xxx.sh"; exit $? #> ; echo '...'; exit 0``——在 Bash 中 `` `# `` 视为空反引号加注释而直接运行 `bash ...`，在缺失 Git Bash 的 PowerShell 中 `<# ... #>` 恰好构成多行块注释，优雅降级输出安装提示且绝不炸断会话。
   - 每个高频 `PreToolUse` 钩子都在启动任何子进程前仅用 Shell 内建字符串切片（`${INPUT#*'"tool_input"'}`）过滤无关调用，避免因项目所在宿主目录名恰好包含 `"design"`、`"Source"` 或 `"GitHub"` 而误触发每次全量 JSON 解析（`validate-write.sh#L53-L97`, `validate-read.sh#L36-L71`）。
2. **「脚本只吐观测事实、绝不下裁决（Observations, Never Verdicts）」解耦架构**（`CLAUDE.md#L79-L81`, `.claude/scripts/write-guard.sh#L14-L66,L178-L214`）：
   - `write-guard.sh` 统一收口 6 类写入约束並输出结构化 TSV 行：`OVERWRITE`（保护 `EPIC.md`、`project.godot`、`tests/helpers/*`、`tech-debt-register.md` 不被整文件覆盖）、`ENUM`/`NOT_LOCAL`/`REVIEW_MODE`（防止在 `project.local.yaml` 写入不可本地覆盖键，或提前写死 `modes.review_mode` 遮蔽 `modes.rigor` 展开，`project.yaml#L17-L22`）、`PROTOTYPE_IMPORT`（双向隔离 `prototypes/` 与正式代码根目录 `src`/`Assets`/`Source` 互相引用）、`FREEZE`（本地化锁定期改字符串表告警）以及 `AGENT_WRITE`（限制子 Agent 免批特权仅能写 `production/`、`docs/`、`tests/` 下的新文件）。
   - 钩子侧（`validate-write.sh`、`validate-registry.sh`）保持 `exit 0` 顾问告警而不硬锁死，防止自动化模式或特殊重构陷入死锁；真正决定是否阻断交给掌握上下文模式的调用方 Skill 或用户。
3. **防绕过的 Shell/PowerShell 命令分段器与提交前门禁**（`.claude/hooks/validate-commit.sh#L37-L160`）：
   - 针对 `PreToolUse(Bash|PowerShell)`，`validate-commit.sh` 显式采用 Fail-Open 策略（防止单次慢启动封死所有终端调用），但一旦命中含 `git ... commit` 的输入，其纯 `awk` 实现的 `command_segments()` 会精细剥离行尾续行符、`git -C "my repo"` 带空格引号参数、环境变量前缀（`env`/`sudo`/`xargs`/`timeout`）以及非解释器 Here-Doc 正文（区分 `cat <<EOF` 文本与 `bash <<EOF` 真实执行流，同时识别 PowerShell 单引号 `@'...'@` 字面量与会展开 `$(...)` 的双引号 `@"..."@`），杜绝链式命令漏检或提交说明里提到 `git push` 造成误报。
4. **超长设计文档整读拦截（40KB Read Guard）与内容哈希增量复审回执**（`.claude/hooks/validate-read.sh#L88-L109`, `.claude/scripts/review-receipts.sh#L128-L237`）：
   - 当 Agent 对 `design/`、`docs/architecture/`、`production/session-state/` 下大于 `features.read_guard_kb`（默认 40KB）的文档发起无 `offset/limit` 的 `Read` 时，`validate-read.sh` 以 `exit 2` 拒绝读取，并实时提取前 40 个 Markdown 标题及行号返回给模型，迫使其改用按节精读。
   - `review-receipts.sh` 摒弃依赖提交习惯的 `git diff` 与备份恢复会失真的 `mtime`，改用 `git hash-object`（回退 `sha1sum`/`shasum -a 1`，无工具时打 `NO-HASH-TOOL` 占位符严防空串相等造成漏审假阴性，`#L218-L236`）生成文件级 `Reviewed-Content-Hash` 与 `##` 章节级 `Reviewed-Section-Hash`，并精确区分「可选字面路径不存在（静默跳过）」与「Shell 未展开的通配符 `UNRESOLVED` / 曾审文件被删 `GONE`（禁止跳过审阅）」（`#L166-L195`）。
5. **Web 游戏确定性步进与离线音频回放驱动器**（`.claude/scripts/one-shot-driver.js#L40-L150`）：
   - 注入在被测游戏脚本之前：锁死 `performance.now`、`Date.now`（锚定 `2026-01-01T12:00Z`）与 `Math.random`（Mulberry32 种子发生器）；即使面对未暴露 `window.game` 接口的野生游戏（`hookless=1`），也能劫持 `requestAnimationFrame`、`setTimeout`、`setInterval` 按固定 `1/60s` 步进驱动（`#L60-L93`）。
   - 用 `OfflineAudioContext` 替换浏览器因无用户手势而挂起的真实 `AudioContext`，并重写 `AudioParam.prototype.value` setter 为 `setValueAtTime(v, t)`（避免第 30 秒静音赋值污染整段离线渲染起点，`#L135-L144`），实现无人值守的逻辑帧耗时、渲染帧耗时、安全余量（`state.margin`）与音频输出全自动采集。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **上下文经济学工程化**：用 `validate-read.sh`（硬拒大文件裸读 + 自动给目录索引）和 `review-receipts.sh`（章节级哈希增量重审）从机制上根治多 Agent 反复吞吐巨型 GDD 的 Token 浪费。
  - **极致的跨平台 Shell 健壮性**：源码注释完整记录了每一次真实翻车（如 CRLF 回车符残留导致哈希全判变更、macOS 缺 `sha1sum` 导致空串相等假阴性、`\\r` 转义吞掉 Windows 路径字符），极具教学价值。
- **局限、隐含假设与潜在坑点**：
  1. **强耦合 Claude Code 原生目录与权限/钩子协议**：如 `CLAUDE.md#L58-L60` 自述，一旦不在仓库根目录启动 Claude Code，或换用不支持 `.claude/settings.json` `PreToolUse` 钩子的宿主，整套权限拦截与读写守卫即静默失效（仅剩 Skill 末尾主动调用脚本一层兜底）。
  2. **重治理流程对小型 Game Jam 偏重**：49 个角色、三级垂直委派（总监 → 主管 → 专员）加每次写文件前人工审批，若不通过 `/prototype` 或调低 `modes.rigor` / 调高 `modes.automation`，在快速原型期会产生较高的交互往返开销。
  3. **四引擎自动化深度不均衡**：从 `.claude/engines/engines.tsv#L2-L5` 可见，Web（内置 `one-shot-driver.js`）与 Godot（`gdUnit4` + `godot-parse-check.gd`）具备开箱命令行闭环，而 Unity 与 Unreal 的 `run/build/test/smoke` 列默认均为 `-` 占位符，仍需结合外部引擎 MCP 或命令行脚本补齐。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - **直接复用 `validate-read.sh` + `read-guard.sh` 大文档守门模式**：任何拥有大型 `specs/` 或 `docs/` 的仓库，都可以在 `Read` 钩子里拦截 >40KB 无分页读取并自动打印标题行号表，一劳永逸教会所有模型按章节分页阅读。
  - **直接复用 `review-receipts.sh` 章节哈希回执**：在多轮架构评审、长文校对或合规审计中，将 `Reviewed-Section-Hash` 追加进审校日志，下次仅重审 `SECTION-CHANGED` / `SECTION-NEW` 段落。
  - **复用 `one-shot-driver.js` 确定性 Web 仿真外壳**：开发 Canvas / Three.js / WebGL 交互作品或小游戏时，直接挂载该前置脚本即可获得固定种子的无头回放、帧耗时分布与离线音频验证。
