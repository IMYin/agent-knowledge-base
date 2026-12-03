---
title: "MengTo/Skills"
date: 2026-11-26
repo: "MengTo/Skills"
commit: "8b526e8"
tags:
  - agent-skills
  - ui-design
  - web-motion
  - anti-slop
  - threejs
  - gsap
summary: "面向设计师与前端构建者的 223 个便携式 Markdown Agent 技能库，覆盖反 AI Slop 减法门禁、量化动效/版式令牌、视频逆向提示词与自包含 Demo 沙箱校验管线。"
domain: "frontend"
verdict: "223个前端与动效技能库：反AI套路门禁加自包含沙箱验证"
summary_en: "223 Markdown frontend and motion skills enforcing anti-slop subtraction gates, quantitative design tokens, and sandboxed demo checks."
visibility: "public"
---

# MengTo/Skills

> 仓库地址：https://github.com/MengTo/Skills · 审计版本：`MengTo/Skills@8b526e8` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向使用 Codex、Claude Code、Cursor、Aura Build 等 AI 编码工具的设计师与前端工程师，提供即插即用、零构建锁定的领域级操作规程（SOP）与视觉/动效约束包。
- **相比常规做法解决的关键痛点**：
  1. 用「设计系统式规格提示词 + 量化阈值 + 减法门禁」替代“做得好看一点”的模糊指令，防止大模型回退到紫蓝渐变、通用卡片栅格、空泛宣传词与炫技动画。
  2. 将视频、网页交互与真实页面截图逆向拆解为可版本化、可复现的 `SKILL.md` + `demo/` 资产包，并以自动化脚本验证产物自包含性、可访问性与安全性。

## 技术栈与核心目录结构

- **形式与运行时**：纯 Markdown + YAML 技能文件夹体系；配套校验与资产同步脚本基于 Node.js（ESM，`node:vm`、`node:crypto`）与 Python（浏览器录制、音视频及图像检查辅助脚本）。
- **关键目录树与职责划分**（`MengTo/Skills@8b526e8` 共含 **223 个 `SKILL.md`**）：
  - `CLAUDE.md` / `README.md`：约定文件夹契约与四大设计哲学。
  - `agent-skills/web-design/`（102 个技能）：动效系统、GSAP + Lenis 编排、Three.js / WebGL、版式流派与着陆页转化框架。
  - `agent-skills/3d/`（32 个技能）：材质、水域、体积光、镜头焦距与交互粒子。
  - `agent-skills/game-development/`（25 个）与 `agent-skills/game-combat/`（6 个）：Three.js 游戏架构、关卡、敌人 AI 与技能特效。
  - `agent-skills/codex/`（20 个）：视频转超详细提示词、HTML 交互拆解、整页拼接截图、浏览器动效性能优化与参考原研审计。
  - `agent-skills/illustration/`（14 个）：手写 SVG 插画流派库与渲染检查循环。
  - `agent-skills/ui/`（7 个）：反 AI Slop 门禁/审计与设计先行提示词。
  - `agent-skills/media/`（7 个）、`agent-skills/video-editing/`（5 个）、`agent-skills/workflow/`（5 个）：媒体获取、短片剪辑与多轮盲审打分流。
  - `scripts/`：Demo 完整性验证（`validate-skill-demos.mjs`）、Neuform 沙箱化同步（`sync-neuform-skill-demos.mjs`）与画廊生成脚本。

## 核心实现源码级剖析（附文件路径与行号）

1. **便携文件夹契约与高密度操作规范**（`CLAUDE.md#L12-L33`, `README.md#L47-L80`）：
   - 规定每个技能目录遵循 `agent-skills/<category>/<skill-name>/` 结构，其中 `SKILL.md` 必选且保持精简可执行，`REFERENCES.md` **严格只放外链不做大段解释**（`CLAUDE.md#L24-L28`），长篇理论下沉至 `ARTICLE.md`，可附带 `demo/`、`scripts/` 与 `assets/`。
   - 确立四条工程原则：`Prompts are assets`（提示词作为版本化资产）、`Specs beat vibes`（每次迭代只改 1–2 个变量）、`References beat paragraphs`（用截图和源码传递间距/字体/节奏）、`Skills are operating procedures`（明确触发条件、默认参数与禁忌清单，`README.md#L58-L80`）。

2. **双轨反 AI Slop 门禁与“减法测试（Removal Test）”**（`agent-skills/ui/no-ai-design-slop/SKILL.md#L10-L118`, `agent-skills/ui/audit-ai-design-slop/SKILL.md#L10-L139`, `agent-skills/ui/no-ai-design-slop/ARTICLE.md#L39-L282`）：
   - **语境化判断准则**：在 `no-ai-design-slop` 中明确“Slop 不是某种颜色、字体、渐变或卡片本身，而是未经产品思考的条件反射选择”，并列出 5 条疑似信号（可原封不动贴到无关产品、重复常见生成模板、与本地设计系统冲突、不传达有效状态/层级、与内容竞争注意力，`no-ai-design-slop/SKILL.md#L12-L22`）。同时严禁猜测作品是否由 AI 生成或打主观品味分数（`#L22`, `audit-ai-design-slop/SKILL.md#L12-L17`）。
   - **8 维紧凑质量门禁与 5 步减法测试**：构建期被动检查 `System`、`Hierarchy`、`Composition`、`Typography`、`Color and material`、`Product truth`、`Interaction`、`Motion and access`（`no-ai-design-slop/SKILL.md#L74-L86`）；对每个可疑元素执行 **Removal Test**：精确命名模式 → 陈述其职责 → 心智移除后若语义和层级反而更清晰则直接删除 → 仅在产生实质信息损失时做最小修正，**严禁用新特效做补偿**（`#L87-L96`）。
   - **证据分级审计与 6 大高信号故障簇**：`audit-ai-design-slop` 将问题二分为 `Quality defect` 与 `Slop pattern`，按 `P0–P3` 输出 5–8 个根因级发现（`audit-ai-design-slop/SKILL.md#L33-L39`, `#L100-L125`）。配套 `ARTICLE.md` 沉淀 10 类共百余条具体缺陷清单，并将其归并为 6 大高信号根因簇（`Generic AI SaaS`、`Card apocalypse`、`Motion theater`、`Fake sophistication`、`Reference mismatch`、`Polish before truth`，`ARTICLE.md#L255-L266`），附带精确修订提示词词典防止“一刀切”重置风格（`#L268-L282`）。

3. **量化动效令牌与 GSAP + Lenis 电影级编排系统**（`agent-skills/web-design/animation-systems/SKILL.md#L47-L151`, `agent-skills/web-design/cinematic-gsap-lenis-motion-system/SKILL.md#L28-L82`, `#L158-L617`, `agent-skills/web-design/build-awwwards-quality-sites/SKILL.md#L18-L65`）：
   - **通用动效数值基线**：`animation-systems` 将交互抽象为 4 个原语（`Fade + rise` 位移 `12–24px` / `300–700ms`、`Scale + fade` `0.98 → 1`、`Slide`、`Morph`），锁定五档时长：Micro 悬停/按压 `120–200ms`、状态切换 `180–260ms`、弹层 `220–320ms`、区块入场 `400–800ms`、Hero 序列 `800–1600ms`，行/卡片错峰 `40–90ms`，悬停抬升 `Y: -2px ~ -6px`（`animation-systems/SKILL.md#L47-L116`）；强制 Canvas DPR 钳制为 `1–2` 且在 `prefers-reduced-motion` 下退化为瞬时终态并禁用 `scroll-scrub/pin`（`#L130-L151`）。
   - **GSAP + Lenis 主时钟同步与无障碍文字拆分**：`cinematic-gsap-lenis-motion-system` 规定默认缓动 `power3.out` / `power4.out` / `expo.out`，平滑滚动阻尼 `lerp: 0.08`，滚动搓动 `scrub: 0.8–1.4`，单词错峰 `0.035–0.07s`、行错峰 `0.08–0.14s`，触发线 `start: "top 82%"`，置顶防抖 `anticipatePin: 1`（`#L28-L38`）；通过 `lenis.on("scroll", ScrollTrigger.update)`、`gsap.ticker.add((time) => lenis.raf(time * 1000))` 与 `gsap.ticker.lagSmoothing(0)` 将 Lenis 锁定在 GSAP 帧主循环内（`#L62-L77`）。手写 `splitWords`/`splitLines` 拆分容器时，先将原文写入父元素 `aria-label` 再为所有 `.motion-word-mask`/`.motion-line-mask` 设 `aria-hidden="true"`（`#L165-L224`）；磁性按钮与鼠随图层使用 `gsap.quickTo()` 复用单个补间，限制缩放 `< 1.03`、卡片 3D 倾角 `< 4deg`，并在 `(pointer: coarse)` 触屏端自动关闭光标与磁吸效果（`#L151-L155`, `#L469-L577`）。
   - **Awwwards 站点资产诚实度与单一引擎约束**：`build-awwwards-quality-sites` 禁止用大模型手写 SVG/CSS 路径拼装伪插画、禁止伪造头像或客户 Logo 墙（`#L18-L25`），强制在 Lenis 与 Locomotive Scroll 之间只选其一、严禁双装（`#L35-L37`），并要求静态首帧在无 JS/无 WebGL 时保持完整可读（`#L31`, `#L47`）。

4. **设计先行提示词、闭环性能剖析与盲审评分工作流**（`agent-skills/ui/design-first-ui-prompting/SKILL.md#L10-L92`, `agent-skills/codex/video-to-superprompt/SKILL.md#L19-L69`, `agent-skills/codex/optimize-web-animations/SKILL.md#L23-L117`, `agent-skills/workflow/workflow-score-to-target/SKILL.md#L23-L71`）：
   - **设计系统式提示词骨架**：`design-first-ui-prompting` 要求先写 `GOAL` / `FORMAT` / `LAYOUT` / `TYPE SYSTEM` / `COLOR + MATERIAL`（限定仅 1 个强调色） / `IMAGERY` / `COPY` / `CONSTRAINTS`（每次变体仅改 1 个维度） / `NEGATIVE PROMPT`，对易出错排版采用“先出无字底图、后在 Figma 排版”的双通道工作流（`#L16-L92`）；具体流派技能（如 `agent-skills/web-design/book-serif-index/SKILL.md#L18-L52`、`agent-skills/web-design/editorial-tech/SKILL.md#L18-L52`）则以“Scope / Visual target / Implementation guidance / Tuning knobs / Avoid”五段式固化布局与调参旋钮。
   - **动效逆向与屏外零空转优化**：`video-to-superprompt` 先以 `ffprobe` 提取帧率尺寸、再用 `ffmpeg -vf fps=1` 抽帧，按 Story → Screen → Motion → Visual → Technical → A11y 六层还原重构提示词（`#L19-L69`）；`optimize-web-animations` 要求测量首屏/中段/页脚/移动端基线，通过 `IntersectionObserver`（阈值 `0.01`）为区块和卡片打 `.is-offscreen` 暂停 CSS 与伪元素动画（`animation-play-state: paused !important`），同时显式 `cancelAnimationFrame` 暂停 WebGL/Canvas RAF 循环并设置 `isDisposed` 异步加载防泄漏守卫，验证目标为 `offscreenRunningCount: 0`（`#L23-L117`）。
   - **锚定分值盲审闭环**：`workflow-score-to-target` 将每项评分拆为 3–5 个各占 `0–2` 分的可测量维度（如滑步率、下载体积），交由不知晓历史分数的独立子智能体或双盲裁判评分，禁止四舍五入达标（7.5 分不等于 8 分，`#L23-L71`）。

5. **Demo 自包含静态/动态校验与 Neuform 沙箱化同步**（`scripts/validate-skill-demos.mjs#L37-L188`, `scripts/sync-neuform-skill-demos.mjs#L30-L81`, `#L188-L220`）：
   - `validate-skill-demos.mjs` 扫描所有含 `demo/index.html` 的技能包：手动解析 JPEG SOF 标记检查预览图分辨率（`>= 1200×700`、各技能间尺寸漂移 `<= 2%`、体积 `<= 2MB`，`#L37-L105`）；校验 HTML 必须包含 `<!doctype html>`、`<html lang="en">`、视口 meta、`<title>`、`<main>`、恰好 1 个 `<h1>`、非 `codex` 类必含 `prefers-reduced-motion`、无远程 URL（非 `source.json` 衍生 Demo）、无本机 `/Users/` 路径或邮箱，并用 `new vm.Script()` 校验内联 `<script>` 语法（`#L107-L154`）；要求 `PROMPT.md >= 120` 词且包含 `$slug` 触发词与固定三段标题（`#L171-L181`）。
   - `sync-neuform-skill-demos.mjs` 将外部网页案例同步为沙箱 Demo 时，自动注入严格 CSP（`default-src 'none'; connect-src 'none'; img-src blob:`，`#L30-L44`）与 `postMessage` Blob URL 资产引导脚本（`#L46-L81`），并通过 `isBlockedIp` 拦截 IPv4/IPv6 内网与回环地址以防 SSRF（`#L188-L220`）。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **纯减法思维的 Removal Test**：不一味封杀特定样式（如渐变、圆角、暗色），而是追问元素是否承担独特信息/层级/状态职责，并禁止用“再加一个特效”去替换删掉的冗余装饰，直接避免过度设计。
  - **真资产与自包含 Demo 纪律**：要求可运行 Demo 零外部依赖、强制检查 `prefers-reduced-motion`、限制截图漂移并在提示词中禁用虚假数字与手绘 SVG 占位图，使技能库本身具备高信噪比参考价值。
  - **从生产到治理的完整 Codex 运维技能**：不仅包含设计生成技能，还把屏外动画停帧（`offscreenRunningCount: 0`）、全页拼接截图、视频逐帧逆向和双盲评分流做成了可重复执行的 SOP。
- **局限、隐含假设与潜在坑点**：
  - **无全局冲突检查器与规则引擎**：截至 `MengTo/Skills@8b526e8`（`2026-11-26`），仓库主体仍是松散的 Markdown 集合，缺少类似静态 AST/CSS Linter 的机械化阻断器（`validate-skill-demos.mjs` 只验 Demo 资产格式，不校验用户项目源码），部分领域技能（如 `web-design` 下早期流派模板与新版 `no-ai-design-slop`）在严格度上存在一定张力。
  - **手写 `splitWords`/`splitLines` 的边界**：`cinematic-gsap-lenis-motion-system/SKILL.md#L165-L224` 中的拆词示例直接重置 `element.textContent = ""`，若标题内含 `<em>`/`<a>`/`<span>` 等富文本子标签将被扁平化抹除（因此 `build-awwwards-quality-sites/SKILL.md#L39` 特别补了一条“绝不拆分链接或有意义行内标记”的提醒）。
  - **部分 Codex 技能含硬编码路径示例**：如 `CLAUDE.md#L48` 保留了作者本机工作路径，且 `video-to-superprompt/SKILL.md#L25` 示例命令使用了 `/tmp/video-frames`，跨环境直接复制时需替换为项目或外置盘临时路径。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. 直接将 `no-ai-design-slop` 的 8 项质量门禁与 5 步 Removal Test 作为前端代码审查或 Agent 生成后自检的 Checklist。
  2. 复用 `cinematic-gsap-lenis-motion-system` 的 GSAP + Lenis 单时钟同步骨架、`quickTo` 磁吸封装与 `aria-label` 无障碍拆词模式；结合 `optimize-web-animations` 的 `IntersectionObserver` `.is-offscreen` 停帧逻辑降低长页面能耗。
  3. 借鉴 `validate-skill-demos.mjs` 思路，为自建多模态/HTML 生成管线加上“单 `h1` + `prefers-reduced-motion` + `vm.Script` 语法校验 + 外链/隐私泄露正则扫描”的轻量级确定性门槛。
- **关联 Pattern**：[anti-ai-slop-design-and-numeric-prompts](../patterns/anti-ai-slop-design-and-numeric-prompts.md) · automated-motion-and-loudness-qa
