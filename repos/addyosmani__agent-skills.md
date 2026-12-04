---
title: "addyosmani/agent-skills"
date: 2026-11-28
repo: "addyosmani/agent-skills"
commit: "e997ac5"
tags:
  - agent-skills
  - sdlc-workflows
  - tdd
  - spec-driven-development
  - constraint-driven-development
  - cross-host-plugin
  - skill-evals
summary: "MIT 开源的工程生命周期技能库（v0.6.18）：将 Define→Plan→Build→Verify→Review→Ship 全流程编码为 26 个标准化 SKILL.md、5 个专职审查 Persona、7 份共享检查表与 10 条跨宿主斜杠命令，以纯 Markdown 流程规则为主体并辅以 4 个 Claude Code 生命周期 Hook、Semgrep/axe 质量门禁脚本及零依赖三层路由/行为评测体系（Tier 2 命中率 95% 棘轮门禁 + Tier 3 headless claude 轨迹评分），同步维护 Claude/Codex/Gemini/Antigravity/Cursor 等 10+ 宿主适配。"
domain: "agent"
verdict: "把全研发周期编码为26个技能，配95%棘轮门禁与十宿主适配"
summary_en: "MIT SDLC skill suite encoding 26 skills, 5 review personas, Semgrep/axe gates, and 3-tier trajectory evals across 10+ coding-agent hosts."
visibility: "public"
---

# addyosmani/agent-skills

> 仓库地址：https://github.com/addyosmani/agent-skills · 审计版本：`addyosmani/agent-skills@e997ac5`（`v0.6.18`）· 审计日期：2026-11-28

## 定位与解决的真问题

- **核心定位与目标用户**：由 Google Chrome 团队 Addy Osmani 等人维护的跨宿主 AI 编码 Agent 工程工作流套件（MIT 许可，`LICENSE`、`plugin.json#L1-L11`），面向使用 Claude Code、Codex CLI、Antigravity CLI、Gemini CLI、Cursor、OpenCode、GitHub Copilot、Windsurf、Kiro 等工具的个人开发者与工程团队（`README.md#L47-L213`）。
- **相比常规做法解决的关键痛点**：
  1. **对抗“最短路径偷懒与合理化”**：AI 编码 Agent 默认倾向跳过 Spec、测试、安全与可访问性审查；项目把《Software Engineering at Google》等工程准则编码为强约束步骤、**Common Rationalizations（反合理化借口对照表）**、**Red Flags** 与不可豁免的 **Verification** 证据门禁（`README.md#L324-L382`、`scripts/lib/skill-lint.js#L75-L89`）。
  2. **解决多技能目录路由漂移与跨宿主碎片化**：用零依赖自研 CI 门禁校验 YAML 严格合规性（防 Cursor 等宿主解析崩溃）、三端命令描述零漂移（`validate-commands.js`）、TF-IDF 路由冲突/命中率棘轮（`run-evals.js`），并通过 `sync-shared-references.js` 把全局检查表物理复制到各技能目录，规避 `npx skills add --skill` 单技能安装断链与 Windows Git symlink 失效（`scripts/sync-shared-references.js#L1-L11`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 Markdown 技能与指令（核心零运行时依赖）+ **Node.js 24** 原生脚本/单测（零外部 npm 依赖，无根目录 `package.json`，见 `.github/workflows/test-plugin-install.yml#L17-L38`、`scripts/lib/skill-lint.js#L223`）+ **Bash / `jq` / `curl` / `shasum`** 生命周期 Hooks（`hooks/*.sh`）+ **Semgrep / `@axe-core/cli` / `pa11y`** 按需质量门禁适配器（`skills/constraint-driven-development/scripts/quality-gate.mjs`、`skills/accessibility-engineering/scripts/audit-a11y.sh`）。
- **关键目录树与职责划分**（`addyosmani/agent-skills@e997ac5`）：
  - `skills/`（**26 个技能**）：1 个路由元技能 `using-agent-skills` + 25 个覆盖 6 阶段生命周期的技能，部分含 `references/shared/`（自动同步副本）与少量 `scripts/`（仅 3 个技能自带脚本：`accessibility-engineering/scripts/audit-a11y.sh`、`constraint-driven-development/scripts/quality-gate.mjs`、`idea-refine/scripts/idea-refine.sh`）。
  - `agents/`（**5 个专家审查 Persona**）：`code-reviewer.md`、`test-engineer.md`、`security-auditor.md`、`web-performance-auditor.md`、`accessibility-auditor.md`（`README.md#L292-L304`、`scripts/validate-skills.js#L58-L77`）。
  - `references/`（**7 份共享检查表**）：`definition-of-done.md`、`testing-patterns.md`、`security-checklist.md`、`performance-checklist.md`、`accessibility-checklist.md`、`observability-checklist.md`、`orchestration-patterns.md`（`README.md#L308-L321`）。
  - 跨宿主命令与清单适配层：`.claude/commands/`（10 `.md`）、`.gemini/commands/`（10 `.toml`）、`commands/`（10 `.toml`，Antigravity 旧式包装）、`plugin.json`（根清单）、`.claude-plugin/{plugin,marketplace}.json`、`.codex-plugin/plugin.json`、`.agents/plugins/marketplace.json`（`README.md#L355-L371`、`scripts/validate-versions.js#L7-L13`）。
  - `hooks/`（**4 个脚本 + 3 个回归测试**）：`session-start.sh`、`sdd-cache-pre.sh`、`sdd-cache-post.sh`、`simplify-ignore.sh`。
  - `scripts/`（**13 个校验/评测脚本及测试**）：`validate-skills.js`、`lib/skill-lint.js`、`validate-commands.js`、`validate-versions.js`、`validate-reference-links.js`、`validate-artifact-paths.js`、`sync-shared-references.js`、`run-evals.js`、`lib/skill-resources.js`、`lib/behavioral-record.js`、`lib/execution-status.js`。
  - `evals/`（**26 份 Case JSON + Fixtures + `evals/plugin/`**）：每个技能 1 份路由+行为评测文件（`evals/cases/<skill>.json`）。

## 核心实现源码级剖析（附文件路径与行号）

1. **全量 26 技能清单与 SDLC 六阶段门禁拓扑**（`README.md#L225-L290`、`skills/using-agent-skills/SKILL.md#L14-L44`, `#L144-L194`）：
   - **Meta（1）**：`using-agent-skills`（唯一免检标准章节的路由元技能，确立“暴露假设 → 主动管理困惑 → 拒绝奉承式反驳 → 强制简洁 → 范围纪律 → 证据核验”六条核心准则，`skills/using-agent-skills/SKILL.md#L46-L131`）。
   - **Define（4）**：`interview-me`（一次一问至 ~95% 置信度）、`idea-refine`（发散/收敛，带 `scripts/idea-refine.sh`）、`spec-driven-development`（Phase 0 多能力域切分 `spec/capability-map.md` + `SPEC-<id>.md` → Phase 1 六大必含域 + 三层边界 `Always/Ask first/Never`，`skills/spec-driven-development/SKILL.md#L22-L140`）、`constraint-driven-development`（4 问采访生成 `CONSTRAINTS.md`、外部/项目/测试三级真实度分级、棘轮阈值防回退及 diff 级 5 步反作弊防线，`skills/constraint-driven-development/SKILL.md#L57-L258`）。
   - **Plan（1）**：`planning-and-task-breakdown`（依赖序原子任务拆解 + `Source spec:` 绑定）。
   - **Build（7）**：`incremental-implementation`（薄垂直切片 + `/build auto` 仅去除任务间人工确认但保留每任务 RED→GREEN→回归→独立 commit 门禁，`.claude/commands/build.md#L28-L44`）、`test-driven-development`（80/15/5 金字塔 + Bug 修复先复现后修的 Prove-It 模式，`skills/test-driven-development/SKILL.md#L40-L139`）、`context-engineering`、`source-driven-development`（官方文档逐条引证）、`doubt-driven-development`（**高风险决策在线对抗审查**：`CLAIM → EXTRACT(只传 ARTIFACT+CONTRACT，剥离推理与 CLAIM) → DOUBT(对抗词 Prompt) → RECONCILE(4 级优先级) → STOP(最多 3 轮)`，并在交互式会话强制询问是否使用 `codex exec --sandbox read-only` / `gemini --approval-mode plan` 跨模型复核，`skills/doubt-driven-development/SKILL.md#L51-L194`）、`frontend-ui-engineering`、`api-and-interface-design`。
   - **Verify（2）**：`browser-testing-with-devtools`（依赖 Chrome DevTools MCP 采集真实 DOM/控制台/网络/性能）、`debugging-and-error-recovery`（复现→定位→最小化→修复→防护）。
   - **Review（5）**：`code-review-and-quality`（5 轴审查 + ~100 行变更切片）、`code-simplification`（切斯特顿栅栏原则 + 500 行上限）、`security-and-hardening`（OWASP Top 10）、`performance-optimization`（先测后优 CWV）、`accessibility-engineering`（WCAG 2.2 AA，`audit-a11y.sh`）。
   - **Ship（6）**：`git-workflow-and-versioning`、`ci-cd-and-automation`、`deprecation-and-migration`、`documentation-and-adrs`、`observability-and-instrumentation`、`shipping-and-launch`（与 `.claude/commands/ship.md#L10-L73` 联动，单回合并发扇出 `code-reviewer`、`security-auditor`、`test-engineer` 三子代理，主会话在 Phase B 合并为 `GO/NO-GO` 与强制回滚计划；明确**禁止 Persona 互相调用**）。

2. **“纯 Prompt 规约” vs “可执行脚本与 Claude Code Hooks”的真实工程边界**：
   - **绝大部分技能（23/26）为纯 Markdown 工作流**，约束力依赖宿主遵守 `SKILL.md` 的步骤、反合理化表与 Verification 检查单；甚至 `constraint-driven-development` 的 `floor-guard` 也故意只提供参考脚本范本（`references/floor-guard.md`），需用户集成进项目自身 `package.json`（`skills/constraint-driven-development/SKILL.md#L170-L224`）。
   - **真代码脚本（3 个技能辅助器）**：
     - `skills/constraint-driven-development/scripts/quality-gate.mjs#L1-L45`：针对 `semgrep scan` 与 `axe` 在发现高危/严重问题时仍可能 `exit 0` 的痛点，强制校验扫描完整性（如 `errors.length === 0`、`paths.scanned.length > 0`、`http:/https:` 真实 URL 防浏览器错误页伪装成无障碍 0 违规）并返回 `0`（放行）/ `1`（阻断）/ `2`（报告不可用）。
     - `skills/accessibility-engineering/scripts/audit-a11y.sh#L14-L233`：锁定 `@axe-core/cli@4.13.0` 与 `pa11y@9.1.1`，规避 `pa11y` 用 exit code `2` 表示发现违规、将 `pa11y` `typeCode=1` 映射为 `serious`（而非 `critical`）以免误杀 `/ship`，且任一引擎失败即拒绝输出汇总总数（`#L102-L106`）。
   - **生命周期 Hooks（`hooks/*.sh`，面向支持 Claude Code Hook 协议的宿主，且未在 `plugin.json` 默认全量强制挂载）**：
     - `hooks/session-start.sh#L5-L33`：输出 `{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":...}}` 注入 `using-agent-skills`；注释明确指出 Claude Code 与 Codex CLI 已有原生 description 路由，仅建议无原生路由的宿主挂载（`#L5-L8`）。
     - `hooks/sdd-cache-pre.sh#L1-L106` & `hooks/sdd-cache-post.sh#L1-L135`：围绕 `WebFetch` 实现基于 HTTP 校验器（`ETag` / `Last-Modified`）的确定性缓存（无 TTL，仅 `curl -sI` 返回 `304` 时在 `PreToolUse` `exit 2` 并将 `.claude/sdd-cache/<sha>.json` 内容写往 `stderr` 拦截重抓，同时透传原始 `prompt` 供判断视角是否变化）。
     - `hooks/simplify-ignore.sh#L1-L464`：围绕 `Read`（PreToolUse）/ `Edit|Write`（PostToolUse）/ `Stop` 实现“代码保护块隐藏术”——读取时备份原文件并将 `simplify-ignore-start ... simplify-ignore-end` 替换为 `BLOCK_<sha1_8>` 占位符（带 `mkdir` 原子锁）；编辑后还原真实块再重过滤；`Stop` 阶段检测外部 `git checkout`/手改整文件恢复情况并防丢失地展开，还专门处理了 Bash 5.2+ `patsub_replacement` 破坏 `&&` 与反斜杠的跨平台 Bug（`#L19-L25`、`test-plugin-install.yml#L147-L152`）。

3. **跨宿主兼容机制与精确校验器**（`scripts/lib/skill-lint.js`、`scripts/validate-commands.js`、`docs/antigravity-setup.md`）：
   - **严格 Frontmatter 白名单与宿主 YAML 防爆**：`SPEC_FRONTMATTER_KEYS` 仅允许 `name`、`description`、`license`、`compatibility`、`metadata`、`allowed-tools`（`scripts/lib/skill-lint.js#L45-L52`），且 `frontmatterYamlErrors()` 专门拦截会让 Cursor 等严格 YAML 解析器整文件崩溃的未加引号 `: `、反引号开头（`` `skill` ``）与 Tab 缩进（`#L196-L322`，标注对应 `#494`）。
   - **跨工具命令同步守卫**：`scripts/validate-commands.js#L38-L204` 强制 `.claude/commands/*.md`、`.gemini/commands/*.toml` 与 `commands/*.toml`（映射 `plan ↔ planning`）三目录的命令集与 `description` 文本完全一致。
   - **Antigravity CLI 已知限制实录**：`docs/antigravity-setup.md#L46-L65` 坦诚记录 `agy` 1.1.x 虽校验通过 `commands/*.toml` 并报告已转换，但包装命令实际不可发现，需直接调用 `/agent-skills:<skill-name>`（如 `/agent-skills:spec-driven-development`），且 `/build auto` 与 `/ship` 自动扇出在受影响版本不可用；同时提醒禁止往 TOML 加 YAML frontmatter（会破坏 Gemini CLI 严格 TOML 解析）。

4. **零依赖三层技能评测体系（CI 门禁级工程资产）**（`scripts/run-evals.js#L1-L748`、`.github/workflows/test-plugin-install.yml#L22-L168`）：
   - **Tier 1（结构与引用）**：`validate-skills.js`（必备 5 个二级标题、`<=500` 行预算、声明工作流编号与 `### Step N:` 一致性、防技能自声明豁免 `SECTION_EXEMPT_SKILLS`、`#L408-L463`）、`validate-versions.js`（5 处清单版本一致）、`validate-reference-links.js`、`sync-shared-references.js --check`。
   - **Tier 2（确定性路由与碰撞评测，CI 每次必跑）**：`run-evals.js` 构建 `name(2×) + description` 的词袋 TF-IDF 语料库（带轻量词干提取与 `doc↔document`/`repo↔repository` 别名映射 `#L73-L145`），要求全部 26 个技能的 `evals/cases/<skill>.json` 满足：① 每技能至少 3 正例进入 `top_k=3`、2 负例不排 #1（含 `owner` 成对竞争断言 `#L385-L400`）；② 任意两技能描述余弦相似度 `< 0.75`（`>=0.5` 告警、`>=0.75` 失败 `#L61-L62`, `#L421-L428`）；③ CI 强制 `--min-rank1 95`（正例排第一名比例 `>= 95%`，`test-plugin-install.yml#L38`）。
   - **Tier 3（opt-in 行为轨迹评测）**：`--behavioral <skill>` 在临时 Git 沙箱复原 `evals/fixtures/`（含 `.eval/working-tree.patch`），用 `stageSkillResources()` 隔离暂存技能文件，调用 `claude -p --output-format stream-json` 执行真实工具调用后再交由独立 Grader 验证工具调用证据（区分 `execution` 与 `dialogue` 两类评测，`#L584-L745`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **把“防止 Agent 偷懒”做成工程闭环**：从 `SKILL.md` 内嵌反合理化表、`doubt-driven-development` 的 `ARTIFACT+CONTRACT` 去偏置抽离、到 `constraint-driven-development` 针对“Agent 删测试/加 `@ts-ignore` 凑绿灯”的 `floor-guard` 与外部工具真伪校验（`quality-gate.mjs`），层层直击 LLM 常见退化模式。
  - **零依赖的技能 CI 基础设施**：仅靠 Node 标准库就在 CI（Linux/macOS/Windows 三矩阵）把 Frontmatter YAML 兼容性、跨目录命令描述一致性、单技能安装引用副本同步、TF-IDF 路由碰撞与 95% Rank-1 棘轮全部自动化（`.github/workflows/test-plugin-install.yml#L88-L168`）。
  - **`simplify-ignore.sh` 与 `sdd-cache` Hook 工程质量极高**：不仅解决实际痛点（防止代码简化器改坏受保护块、复用 WebFetch 文档缓存），还附带跨 Bash 3.2/5.2 回归测试与完整崩溃恢复路径。
- **局限、隐含假设与潜在坑点**：
  - **跨宿主能力不均等**：10 条斜杠命令与 `/build auto`、`/ship` 并发扇出重度绑定 Claude Code 命令/Subagent 语义；在 Codex/Copilot/受影响版本 Antigravity 中包装命令或自动扇出不可用（`README.md#L168`, `docs/antigravity-setup.md#L46-L63`）。
  - **单技能安装丢失部分资产**：虽然 `sync-shared-references.js` 解决了 `references/shared/`，但根级 `agents/`（5 个审查 Persona）与 `hooks/` 在 `npx skills add --skill <name>` 局部安装时不会自动带上（`README.md#L64-L69`）。
  - **Tier 2 路由评测基于词法 TF-IDF 而非真实 LLM 语义路由**：`run-evals.js` 能低成本抓出描述词表覆盖缺失或严重重叠，但无法完全等同 Claude/Codex 真实模型调度行为；Tier 3 需人工显式触发并消耗真实 Claude API 配额。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **Skill 仓库 CI 黄金四件套**：直接复用 `scripts/lib/skill-lint.js`（Cursor 严格 YAML 预检 + 必填节 + 500 行预算）、`scripts/sync-shared-references.js`（物理拷贝共享清单避免 symlink/单包断链）、`scripts/validate-commands.js`（多宿主命令描述同步）与 `scripts/run-evals.js`（Tier 2 TF-IDF 路由碰撞+Rank-1 棘轮）。
  2. **`quality-gate.mjs` + `floor-guard`**：在任意编码 Agent 项目的 CI/任务收尾命令中复用 `quality-gate.mjs`（阻止空报告或错误页绕过 `semgrep`/`axe` 门禁）及 `CONSTRAINTS.md` 的五项 diff 防作弊规则。
  3. **`doubt-driven-development` 的 `EXTRACT` 协议**：在主控 Agent 做高风险架构决策前，强制只把 `ARTIFACT + CONTRACT`（严禁附带推理过程与 `CLAIM`）喂给独立上下文审校者。
