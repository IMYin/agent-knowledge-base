---
title: "huytieu/COG-second-brain"
date: 2026-12-03
repo: "huytieu/COG-second-brain"
commit: "144c7a3"
tags:
  - second-brain
  - agent-skills
  - obsidian
  - verification-harness
  - agent-plugins
  - memory-hygiene
summary: "纯 Markdown + Obsidian/Git 知识库与 43 技能/10 子代理多宿主插件包（并非 MCP Server）；沉淀了 V-Model 闭环验真、双层 People CRM 与运行时记忆体检，但存在显著范围膨胀与跨宿主文档漂移。"
domain: "agent"
verdict: "纯Markdown多宿主技能包，无MCP；闭环佳但膨胀"
summary_en: "Pure-Markdown Obsidian+Git vault & 43-skill/10-agent multi-host pack (not an MCP server); strong V-model/CRM patterns, heavy bloat & doc drift."
visibility: "public"
---

# huytieu/COG-second-brain

> 仓库地址：https://github.com/huytieu/COG-second-brain · 审计版本：`huytieu/COG-second-brain@144c7a3`（`COG-VERSION: 3.16.0`） · 审计日期：2026-12-03

## 推文事实核查（@shmidtqq 关键宣称对照）

| 核查项 | 原推文宣称 | 源码实测真相（`144c7a3`） | 源码证据 |
|---|---|---|---|
| **是否提供 MCP Server** | 暗示可作为 MCP 接入或直接挂入代理 | **否。仓库零 MCP Server 实现、零 `mcp.json` / `mcpServers` 配置**，无法直接写入 `~/.gemini/config/mcp_config.json`。它是一个需 `git clone` 后以工作区打开的 Obsidian Markdown 仓库 + Agent Skills / Agent Plugins 1.0.0 技能包。全库 131 处 `mcp` 均为提示词中要求宿主调用第三方 MCP（Linear/Slack/Notion/PostHog/Atlassian）。 | `SETUP.md#L19-L41`、`plugin.json#L1-L32`、`.claude/skills/export-open-issues/SKILL.md#L69-L72` |
| **Skill 数量** | "33 skills" | **实际为 43 个 Skill（非 33）**。`.claude/skills/*/SKILL.md`、`skills/*/SKILL.md`、`.agents/skills/*/SKILL.md`、`AGENTS.md`、`plugin.json`（及 `.claude-plugin`/`.cursor-plugin` 的 `skills[]` 数组）均实装 43 个；Kiro 与 Gemini CLI 仅覆盖 7 个核心工作流。推文数字源自仓库自身的文档漂移（`README.md` 与 `plugin.json` 多处元信息仍残留 `33`）。 | `scripts/validate-agent-surface.sh#L80-L87`、`README.md#L14,L58`、`.claude-plugin/plugin.json#L4,L352` |
| **Agent 数量与构成** | "10 agents" | **总数确为 10 个**（`.claude/agents/*.md` 与 `.agents/agents/*.md`），但仓库自称 `"6 workers + 4 read-only verifiers"` **不实**：实际为 6 个 Worker + 2 个只读验证器（`task-verifier`、`integration-verifier`）+ 1 个写文件修复代理（`fix-agent`）+ 1 个提案整理代理（`harvest-curator`）。且所有验证器均未在 frontmatter 声明工具白名单，只读仅靠提示词约束。 | `.claude/agents/task-verifier.md#L1-L12`、`.claude/agents/fix-agent.md#L1-L20`、`.claude/agents/harvest-curator.md#L1-L16` |

## 定位与解决的真问题

- **核心定位与目标用户**：COG（Cognition + Obsidian + Git）面向重度使用 Claude Code / Antigravity / Cursor / Codex / Gemini CLI 的产品经理、工程负责人与独立开发者，将个人笔记、团队情报、研发交付与内容生产统一收敛到无数据库、纯文本、Git 版本控制的 Obsidian Vault 中（`CLAUDE.md#L219-L251`、`plugin.json#L5`）。
- **相比常规做法解决的关键痛点**：
  1. **配置即知识（Config-as-Knowledge）**：不用私有 DB 或黑盒 SaaS，用 `00-inbox/MY-PROFILE.md`、`MY-INTERESTS.md`、`MY-INTEGRATIONS.md` 与 `.claude/roles/*.md` 角色包驱动技能推荐与外部工具静默降级（`CLAUDE.md#L194-L217`、`.claude/skills/onboarding/SKILL.md#L101-L176`）。
  2. **框架升级与个人数据冲突**：通过按白名单逐文件 `git show` 拉取上游的 `cog-update.sh`，绕开 `git merge` 冲突，保证 `00-inbox/`～`05-knowledge/` 个人目录零侵入（`cog-update.sh#L22-L275,L341-L362`）。
  3. **AI 幻觉与记忆陈旧（Stale-but-Confident）**：引入 Brain-First 强制检索、带置信度行内引用、可选 V-Model 证据账本与定期 `memory-hygiene` 环境复验（`CLAUDE.md#L121-L145`、`WORKFLOW.md#L14-L71`、`.claude/skills/memory-hygiene/SKILL.md#L10-L80`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：核心为纯 Markdown + YAML Frontmatter（无 `package.json` / `pyproject.toml` / 守护进程），MIT 协议（`LICENSE#L1-L21`）。辅助脚本使用 Bash、Python 3（标准库 + 可选 Playwright）与原生 Browser JS，外部能力依赖宿主 Agent 内置工具、`gh` CLI、ElevenLabs API（可选）及用户自行配置的第三方 MCP。
- **关键目录树与职责划分**（全仓 3.8 MB）：
  - `00-inbox/` ～ `06-templates/`：7 层 Obsidian Vault 骨架（`00-inbox` 配置着陆、`01-daily/{briefs,checkins,journal}`、`02-personal/braindumps`、`03-professional/{braindumps,COMPETITIVE-WATCHLIST.md}`、`04-projects/<slug>/` 及 `harness/`、`05-knowledge/{people,consolidated,patterns,timeline,booklets}`、`06-templates`）。
  - `.claude/`（1.3 MB）：**权威单一事实源（SSOT）**，含 `skills/`（43 技能 / 110 文件 / 1.16 MB）、`agents/`（10 代理）、`roles/`（7 角色包）、`lib/`（`checkpoint.sh`、`lane-classify.sh`）。
  - `plugin.json` + `skills/`（1.16 MB）：面向 Agent Plugins 1.0.0 规范的生成镜像，由 `scripts/build-agent-plugin.sh` 从 `.claude/skills/` 整树复制。
  - `.agents/`（216 KB）：Antigravity 适配层，采用薄指针存根（`rules/cog.md` + 43 技能存根 + 10 代理存根，将 worker 路由到 `model: flash`）。
  - `.claude-plugin/plugin.json`、`.cursor-plugin/plugin.json`、`.cursorrules`、`marketplace-entry.json`：Claude / Cursor 市场清单与规则文件。
  - `.kiro/powers/`（7 个 `POWER.md`）与 `.gemini/{commands,skills}/`（各 7 个文件）：仅覆盖个人核心工作流的轻量宿主适配。
  - `CLAUDE.md`（18.1 KB）、`AGENTS.md`（56.4 KB）、`WORKFLOW.md`（10.1 KB）、`cog-update.sh`（22.2 KB）、`scripts/validate-agent-surface.sh`。

## 核心实现源码级剖析（附文件路径与行号）

1. **多宿主表面构建、指针存根与校验管线**（`scripts/build-agent-plugin.sh#L1-L27`、`scripts/validate-agent-surface.sh#L38-L168`、`.agents/rules/cog.md#L1-L11`）：
   - 规范源固定在 `.claude/skills/`；`build-agent-plugin.sh#L23-L27` 通过 `rm -rf skills && cp -R .claude/skills skills` 生成 Agent Plugins 1.0.0 根目录镜像，避免双写分叉但带来 1.16 MB 仓库体积翻倍。
   - Antigravity 表面（`.agents/skills/braindump/SKILL.md#L1-L10`、`.agents/agents/task-verifier.md#L1-L10`）则仅保留 10 行 YAML + 指针正文，运行时要求 Agent 直接读取 `.claude/` 原文并把 `sonnet` 替换为 `model: flash`（`.agents/rules/cog.md#L8-L11`）。
   - `validate-agent-surface.sh` 实测通过（0 warnings），检查 JSON 合法性、`skills/` 与 `.claude/skills/` 字节级 `diff -r`（`#L65`）、清单与 `AGENTS.md` `### /<name>` 覆盖率（`#L80-L103`）及 4 处版本号对齐（`#L107-L131`），但**未校验** `.cursor-plugin/plugin.json`、`.cursorrules`、`GEMINI.md`、`README.md` 与 `metadata.skillArchitecture` 中的硬编码数字。

2. **无冲突上游同步器 `cog-update.sh`**（`cog-update.sh#L16-L275,L318-L390,L516-L612`）：
   - 维护 228 个 `FRAMEWORK_FILES` 显式白名单（`#L23-L275`，实测覆盖 `.claude/skills/` 全部 110 个文件，漏项为 0）。
   - 更新时不执行 `git merge` / `git rebase`，而是 `git fetch cog-upstream main` 后逐文件对比 `git show cog-upstream/main:<file>` 并重定向覆盖（`#L341-L362`），`--force` 模式下会先生成 `*.backup-YYYYMMDD-HHMMSS` 备份（`#L365-L372,L518-L524`），随后自动调用 `build-agent-plugin.sh` 与 `validate-agent-surface.sh`（`#L529-L530`）。

3. **Worker 模型路由、文件落盘与新鲜上下文隔离**（`CLAUDE.md#L48-L118`）：
   - 明确将 Opus 留给主会话推理/综合，把 10 个子代理全部分配给 Sonnet（Antigravity 下为 `flash`），并设 `Delegation Cap` 抑制条件反射式派发（`#L48-L77`）。
   - **Worker Output Rule**（`#L81-L104`）：`>= 2K tokens` 的采集结果强制写文件，只向编排器返回一行状态 + 路径，规避串行长输出耗时。
   - **Fresh-Context Isolation**（`#L115-L118`）：禁止将前序 Worker 原文贴入下游 Prompt，防止下游被预置叙事锚定（narrativisation）导致幻觉与错引。

4. **可选 V-Model 验证脚手架与真实代码缺陷**（`WORKFLOW.md#L14-L130`、`.claude/skills/closed-loop/SKILL.md#L26-L105`、`.claude/lib/checkpoint.sh#L16-L65`、`.claude/lib/lane-classify.sh#L15-L56`）：
   - 通过 `CP-0`～`CP-7` 门禁实现需求到证据双向追踪：`EVIDENCE <AC-id> | <checkpoint> | PASS|FAIL | <observation> | <artifact>`（`WORKFLOW.md#L64-L70`），`checkpoint.sh#L37-L46` 追加写入运行目录 `evidence/checkpoints.tsv` 及全局 `.claude/logs/checkpoint-ledger.tsv`。
   - `closed-loop` 在 `CP-3v` 规定 `task-verifier` 验真 → `FAIL:fixable` 最多派 `fix-agent` 修 2 轮 → 仍败升级人类（`.claude/skills/closed-loop/SKILL.md#L62-L77`）；对高危/跨会话任务（`full` / `ultragoal`）额外定义跨模型家族复核门禁（`WORKFLOW.md#L79-L91`）。
   - **源码逻辑 Bug**：`.claude/lib/lane-classify.sh#L31-L50` 中，第 31 行命中 `typo|one line|...` 已提前 `exit 0`，导致第 41 行同名正则分支**永远不可达**，且若可达反而执行 `score=$((score+3))` 把微型任务误判为 `full`；同时第 46 行对 `< 8` 词短任务加 `+1` 分，使未命中硬规则的短指令永远无法落入第 50 行的 `tiny` 通道（`score <= 0 && word_count < 12` 仅 8–11 词可触发）。

5. **双层 People CRM、运行时记忆体检与技能蒸馏模式**（`05-knowledge/people/README.md#L19-L77`、`06-templates/people-profile-template.md#L1-L41`、`.claude/skills/memory-hygiene/SKILL.md#L12-L87`、`docs/SKILL-DISTILLATION.md#L1-L60`）：
   - People CRM 借鉴 `garrytan/gbrain`，每个人物档案分上层可变 `Compiled Truth` 与下层只追加 `Timeline`，按交互密度分 Tier 3（1 次提及存根）→ Tier 2（3+ 跨源）→ Tier 1（8+ 提及/直面会议）渐进丰满，每条断言强制附 `[Source: [[path]] | YYYY-MM-DD | confidence: high|medium|low]`。
   - `memory-hygiene` 把记忆可信度从静态属性改为运行时复验：区分环境依赖声明（用 `test -e`/`curl -sI`/`gh repo view` 低成本核实）与偏好判断，原地打标 `last_verified` + `confidence`，废弃条目仅提案不自动删，并在 `01-daily/YYYY-MM-DD-memory-hygiene.md` 输出跨周期漂移趋势。
   - `SKILL-DISTILLATION.md` 总结了「强模型一次性探索 → 蒸馏为 `<1K` 路由 + `~200 token` 编译配方 + `healing.md` 决策树 → 小模型低成本执行」架构，并将失败严格二分为 `FAIL-REAL`（产品真缺陷）与 `FAIL-STALE`（环境变更需修技能）。

6. **第二大脑之外的真实可执行工具链（范围膨胀证据）**（`.claude/skills/slop-gate/scripts/scan.py#L28-L177`、`.claude/skills/release-video/scripts/engine.js#L1-L120`、`.claude/skills/release-video/scripts/render.py#L20-L80`、`.claude/skills/release-video/scripts/gen_audio.sh#L1-L19`）：
   - `slop-gate/scripts/scan.py` 是一个高质量的 206 行确定性 AI 腔检测器，区分单次即拦的 `HARD` 规则（破折号、"It's not X, it's Y" 伪对比、套话标题等）与软阈值 `FILLER`（默认 3 次），剥离引号/代码块内展示文本，并原生支持 `--hook` 模式接入 Claude Code 的 `PreToolUse` 与 `Stop` 钩子自动拒写（`#L102-L177`）。
   - `release-video` 实为一套独立的浏览器帧渲染视频引擎：`engine.js` 提供纯函数 `window.renderAt(t)` 与确定性 `mulberry` 粒子爆发，`render.py` 用 Playwright Chromium 多进程截帧，`gen_audio.sh` 直连 ElevenLabs `/v1/sound-generation` 与 `/v1/music` 接口。此类与「个人第二大脑」弱相关的发布/视频/封面/UI 审美技能现已占全库近半数。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **薄指针多宿主复用（`.agents/` → `.claude/`）**：相比 `skills/` 的物理拷贝，Antigravity 存根几乎零维护成本且保持单一权威源。
  - **白名单式 `git show` 无冲突框架升级（`cog-update.sh`）**：非常适配「框架代码 + 用户私有数据同仓共存」的模板项目。
  - **确定性规则外置**：`slop-gate/scripts/scan.py` 的 Hook 拦截、`memory-hygiene` 的实境探活、`SKILL-DISTILLATION.md` 的 `FAIL-REAL` vs `FAIL-STALE` 分流，均有效减少纯靠大模型自觉的不可靠性。
  - **Obsidian 原生友好**：标准 YAML frontmatter + `[[wikilinks]]` + Obsidian Tasks `📅 YYYY-MM-DD` 语法 + `daily-brief` 基于前 3 篇 `dedup_urls` 的去重机制（`.claude/skills/daily-brief/SKILL.md#L69-L83`）。
- **局限、隐含假设与潜在坑点**：
  - **严重的跨文档数量/口径漂移**：同一 commit（`144c7a3`）中，`43`（实际数量）、`33`（`README.md#L58,L64,L242`、`.cursor-plugin/plugin.json#L5`、`.claude-plugin/plugin.json#L322,L352-L362`、`SETUP.md#L47,L50,L134`）、`17`（`.cursorrules#L8`、`docs/AGENT-SUPPORT.md#L14`、`SETUP.md#L10`）与 `14 vs 7`（`GEMINI.md#L30` 声称 14 个技能而 `.gemini/skills/` 实仅 7 个）四套口径并存，直接误导外部评测者。
  - **作者私有环境硬编码泄漏**：多处技能写死了作者本人的 Claude MCP 实例名，如 `mcp__claude_ai_Linear_2__list_issues`（`.claude/skills/export-open-issues/SKILL.md#L69-L72`、`.claude/skills/update-knowledge-base/SKILL.md#L112-L114`）与 `mcp__claude_ai_Notion__notion-create-pages`（`.claude/skills/generate-prd/SKILL.md#L331`）；`.claude/agents/harvest-curator.md#L3,L12` 仍残留不存在的私有目录 `05-knowledge/lizard/`。
  - **上下文膨胀与强侵入全局指令**：43 个技能仅 YAML frontmatter 元数据即占 14.5 KB，全量 `SKILL.md` 达 9,881 行 / 533 KB（`taste-skill` 73 KB、`product-ui-taste` 64 KB）；`AGENTS.md` 高达 1,226 行 / 56.4 KB（自动加载型客户端如 Codex 开局即烧 ~14K tokens）；`CLAUDE.md#L5-L20,L182-L190` 强制所有回复套用 80% ASD-STE100 句长限制并在每次任务后静默追加 `01-daily/journal/`。
  - **安全与隐私隐患**：(1) `.gitignore#L15-L36` 默认**不忽略**个人内容目录，直接 clone 而非私有 fork 的用户极易误推送隐私笔记；(2) 子代理固定向共享 `/tmp/*.md` 落盘（`CLAUDE.md#L88`、`.claude/agents/fix-agent.md#L18`），既无多用户隔离也违背沙箱/外置盘规范；(3) 验证器只读全凭提示词自觉，缺少 `disallowedTools` 硬拦截；(4) `cog-update.sh` 从上游 `main` 无签名直覆可执行脚本，存在上游供应链风险。无任何埋点或后台遥测。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **直接复用 `slop-gate/scripts/scan.py` 思路**：为中文/英文文档流水线搭建确定性 `PreToolUse` / CI 风格门禁（剥离代码块与引文后扫硬规则 + 软计数）。
  2. **迁移 `memory-hygiene` 与双层 People CRM**：在个人/项目知识库中为环境敏感记忆增加 `last_verified` + `confidence` 字段与定期探活脚本，并采用「顶部 Compiled Truth + 底部 Append-Only Timeline」管理实体档案。
  3. **借鉴 `SKILL-DISTILLATION.md` 与薄指针多宿主层**：将探索型技能与低成本执行配方拆层，并用 `.agents/` 指针存根替代物理拷贝来兼容多 Agent IDE。
  4. **避坑清单**：不要将其当作 MCP Server 接入；若参考其 Vault 骨架，建议剥离 `release-video` / `taste-skill` 等非知识库技能，开启个人目录 `.gitignore` 保护，并为只读子代理显式配置工具白名单。
