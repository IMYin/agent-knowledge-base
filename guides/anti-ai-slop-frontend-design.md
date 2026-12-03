---
title: "反 AI Slop 前端设计：物理数值约束、状态化发牌与像素验收"
date: 2026-12-01
domain: "frontend"
tags:
  - anti-slop
  - frontend-design
  - oklch
  - visual-linting
  - design-systems
summary: "用物理与版式硬指标替代模糊审美形容词，结合跨轮次状态化发牌、像素级渲染门禁与五步减法审查，系统消除 LLM 前端产出的模板化同质倾向。"
summary_en: "Replaces vague aesthetic adjectives with quantitative layout/color budgets, stateful anti-convergence dealing, pixel-behind linting, and 5-step subtraction."
visibility: "public"
---

# 反 AI Slop 前端设计：物理数值约束、状态化发牌与像素验收

> [Overview (EN)](../README.md) · [总览 (中文)](../README.zh-CN.md) · [Engineering Playbook](../PLAYBOOK.md) · [核心工程模式](../patterns/anti-ai-slop-design-and-numeric-prompts.md)

让大模型生成网页或展示界面时，一旦提示词停留在「高级感」「现代」「有科技感」等主观形容词，模型往往会收敛到固定套路：深色背景配紫蓝霓虹渐变、标题上方强插发光状态标签（eyebrow badge）、下方平铺三张等宽圆角卡片。解决这一问题需要将主观审美转化为**可度量的物理数值契约、有状态的选型防重机制与渲染后自动化门禁**。

---

## 核心工程法则

1. **用精确物理与版式数值替代空洞形容词**
   - **色彩与中性底色**：禁止纯黑（`#000`）与纯白（`#FFF`）的生硬对比，在中性底色中向主色相注入 `0.005–0.018` OKLCH 色度偏移；高饱和强调色在首屏视口中的面积占比严格压低至 **`< 5%`**（超过 `8%` 直接判定失败）。
   - **版式与首屏结构**：正文行宽控制在 `45–75ch`，全页字体族收敛在 2 套以内；按页面真实类型（工具/仪表盘 vs 叙事/作品集）分流首屏结构，避免所有场景硬套营销 Hero 横幅与居中双按钮。
   - **视觉尺度与镜头**：避免虚无的“有质感/现代”，显式给出材质物理参数、焦距景深与主体像素占比要求。
2. **有状态主题发牌（Anti-Convergence Dealing）+ 像素级渲染门禁**
   - **持久化选型记录**：在项目内维护选型日志（如 `.hallmark/log.json`），记录最近 `3` 轮使用过的色板、字体组合与布局骨架并将其列入下一轮禁选池，迫使模型从多样化的设计系统骨架中重新抽牌。
   - **渲染后像素体检**：无头浏览器渲染后，临时隐藏前景文字并采样文字所在区域的真实底层像素（`pixelBehind`），按真实渲染背景计算对比度；沿按钮边界核查 `:hover` 状态变化；同步校验桌面与移动端视口，未达标时阻断交付。
3. **五步减法审查（5-Step Subtraction Gate）**
   - 识别页面中可疑的装饰元素并精确命名（如冗余状态徽章、套娃边框、无信息增益的发光阴影）。
   - 评估隐藏该元素是否影响核心信息传达与交互路径。
   - 若删除后信息密度更聚焦、视觉层次更清晰，则直接移除——**关键约束在于移除冗余装饰后禁止再叠加新的阴影或动效填补空白**。

---

## 相关开源项目与架构分工

| 开源仓库 | 在体系中的核心职责 | GitHub | 源码剖析 |
|---|---|---|---|
| `Nutlope/hallmark` | 有状态主题发牌（`.hallmark/log.json`）、OKLCH 令牌脚手架、静态与 `pixelBehind` 渲染检查器及冷启动盲审 | [github.com/Nutlope/hallmark](https://github.com/Nutlope/hallmark) | [Nutlope__hallmark.md](../repos/Nutlope__hallmark.md) |
| `MengTo/Skills` | 223 个前端与动效 Markdown Skill、5 步减法审查流程、6 类 AI 模板味清单与自包含 Demo 沙箱校验 | [github.com/MengTo/Skills](https://github.com/MengTo/Skills) | [MengTo__Skills.md](../repos/MengTo__Skills.md) |
| `google-gemini/demolab` | Google 官方 13 文件紧凑插件，通过数值预算规范校准 Gemini 4 的前端审美与首屏内容分流 | [github.com/google-gemini/demolab](https://github.com/google-gemini/demolab) | [google-gemini__demolab.md](../repos/google-gemini__demolab.md) |
| `pbakaus/impeccable` | 20-crate Rust 引擎驱动的跨 22 宿主前端设计规则检查（62 条确定性规则）、双智能体评审与编辑期 Hook | [github.com/pbakaus/impeccable](https://github.com/pbakaus/impeccable) | [pbakaus__impeccable.md](../repos/pbakaus__impeccable.md) |

---

## 关联工程模式

- [反 AI Slop 审美门禁、防收敛发牌与物理数值提示词体系](../patterns/anti-ai-slop-design-and-numeric-prompts.md)
- [手绘像素风格化、参考动效逐帧逆向复刻与多运行时确定性寻帧闭环](../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md)
