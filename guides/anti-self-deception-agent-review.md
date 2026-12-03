---
title: "对抗 Agent 幻觉与自证偏置：上下文隔离、匿名评议与确定性账本"
date: 2026-12-02
domain: "agent"
tags:
  - context-isolation
  - llm-council
  - claim-verification
  - anti-hallucination
  - code-review
summary: "通过执行者与只读盲审者上下文隔离、去位置偏置的跨模型匿名互评、以及确定性工具裁决账本与无摘要上下文轮换，消除多轮协作中的自欺与压缩失真。"
summary_en: "Prevents multi-turn agent self-deception via stateful-builder vs zero-history reviewer isolation, debiased cross-vendor peer review, and deterministic claim ledgers."
visibility: "public"
---

# 对抗 Agent 幻觉与自证偏置：上下文隔离、匿名评议与确定性账本

> [Overview (EN)](../README.md) · [总览 (中文)](../README.zh-CN.md) · [Engineering Playbook](../PLAYBOOK.md) · [核心工程模式](../patterns/cross-vendor-llm-council-and-sandboxed-cli-review.md)

当编码 Agent 在长会话中连续迭代数十轮后，准确率下滑往往并非源于模型基础能力不足，而是**历史路径依赖与自证偏置**：构建者会在已有假设上自圆其说，同源模型互审易出现偏心，而上下文压缩（Compaction）又常常把未验证的猜测当作事实保留、把已证伪的分支遗忘。解决这一类系统性失真需要三层工程隔离。

---

## 三层防自欺工程防线

| 防线层级 | 解决的工程失效点 | 核心机制 | 关键源码参考 |
|---|---|---|---|
| **1. 上下文记忆隔离（Elephant vs Goldfish）** | 长期构建会话背负历史包袱，复核时容易顺着旧假设放行缺陷 | 主会话充当保留完整推理轨迹的 **Elephant**（规划、编码、修复）；验收环节派发零历史会话、禁用上下文继承与指令泄漏的只读 **Goldfish** 子代理独立审查 | [`google/elephant-goldfish-model`](../repos/google__elephant-goldfish-model.md) |
| **2. 跨厂商匿名互评（Debiased Council）** | 单模型“既写又审”易自我说服；不洗牌/不剔除自评会引入位置偏置与同家族偏好 | 独立并发作答 → 对候选方案匿名编码并随机洗牌且剔除自评 → 严格校准输出解析与 SSE 持久态 → 主席模型仅凭匿名答卷与汇总榜定稿 | [`karpathy/llm-council`](../repos/karpathy__llm-council.md) |
| **3. 确定性事实账本与无摘要轮换** | 上下文压缩摘要易产生幻觉滚雪球；模型可通过简单复读已知事实刷高验证通过率 | 所有结论收敛为结构化断言交由确定性工具（如 Unicorn / Z3 / 哈希检查）裁决；对重复或可推导出断言权重清零；上下文触顶或漂移时跳过摘要，直接以磁盘账本（`ESTABLISHED` + `KNOWN FALSE`）重启新会话 | [`2akouwu/reverify`](../repos/2akouwu__reverify.md) |

---

## 落地选型与成本边界

- **分级升级，禁止默认重型编排**：2 分钟单模型可决定的局部修改不启动多 Agent Swarm 或 3 阶段 Council（Council 至少放大 `2N+1` 次推理开销）；仅在架构选型、高风险迁移或关键交付验收时触发独立盲审与跨模型评议。
- **修补原版 Council 源码缺陷**：直接复用 `karpathy/llm-council` 时，需先补齐 Stage 2 位置洗牌、剔除作者自评、禁止向 Stage 3 主席泄漏真实模型 ID、持久化 `metadata` 与加固 SSE 跨块缓冲。
- **用磁盘硬账本替代纯自然语言交接**：在长程调试或逆向分析任务中，必须区分「工具实测已确立状态」与「未经工具确认的模型交接猜测」，并将被证伪假设写入 `KNOWN FALSE` 列表防止新会话重踩死路。

---

## 相关开源项目与工程模式

- 开源项目源码剖析：
  - [`google/elephant-goldfish-model`](../repos/google__elephant-goldfish-model.md) — 跨 7+ 宿主的 Elephant/Goldfish 上下文隔离插件与 Trace 探针
  - [`karpathy/llm-council`](../repos/karpathy__llm-council.md) — 三段式多模型评议流水线与生产化缺陷审计
  - [`2akouwu/reverify`](../repos/2akouwu__reverify.md) — 零依赖断言验证引擎、CORE 反刷分加权与无摘要 Rollover 状态机
- 关联工程模式：
  - [跨厂商 LLM Council 盲审、沙盒化外部 CLI 评审与多模型升级梯模式](../patterns/cross-vendor-llm-council-and-sandboxed-cli-review.md)
