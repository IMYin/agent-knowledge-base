# Agent Knowledge Base（AI Agent 工程知识库）

> [English](./README.md) | **简体中文**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![KB Lint](https://github.com/IMYin/agent-knowledge-base/actions/workflows/kb-lint.yml/badge.svg)](https://github.com/IMYin/agent-knowledge-base/actions/workflows/kb-lint.yml)
![Coverage](https://img.shields.io/badge/KB-19%20专题指南%20%C2%B7%2022%20工程模式%20%C2%B7%2055%20源码剖析-teal)

面向 AI 编码智能体与软件工程师的**源码级工程知识库**：将绑定精确 Git Commit 与源码行号（`path#Lxx-Lyy`）的开源仓库解剖、常见踩坑边界与跨项目工程模式沉淀为可直接挂载复用的工程记忆体系。

---

## 三层知识与上下文架构

在保证深度可核验的同时，严格控制 Agent 上下文占用并保护隐式前缀缓存：

1. **Tier 1 — 紧凑全局索引（[`PLAYBOOK.md`](./PLAYBOOK.md)）**
   - 保持高信噪比与紧凑篇幅（`<= 200` 行），按技术域汇总核心选型结论与红线指针，适合编码 Agent 在会话启动或架构选型前优先检索。
2. **Tier 2 — 专题工程指南与跨仓模式（`guides/*.md`, `patterns/*.md`）**
   - `guides/`：按工程问题域组织的设计指南，串联关键工程法则与对应开源组件。
   - `patterns/`：跨多个仓库提炼的通用设计蓝图，包含触发场景、问题本质、最小实现骨架、反模式与源码锚点。
3. **Tier 3 — 源码级仓库审计（`repos/*.md`）**
   - 拒绝复读 `README.md`；绑定 `owner/repo@<short-sha>` 直读入口、状态机、Prompt/Schema、构建打包、隐藏遥测与许可证限制。

---

## 快速上手（挂载到你的 Coding Agent）

克隆仓库到本地：

```bash
git clone https://github.com/IMYin/agent-knowledge-base.git
```

在项目或全局的 `AGENTS.md`、`CLAUDE.md`、`GEMINI.md` 或 `.cursorrules` 中加入轻量指针，让 Agent 先读索引、再按需展开对应模式或仓库笔记：

```markdown
## Engineering Knowledge Base
在架构设计、开源工具选型或编写复杂前端 / 3D / 视频管线代码前：
1. 优先读取 `/path/to/agent-knowledge-base/PLAYBOOK.md`。
2. 仅针对当前任务按需展开对应的 `guides/*.md`、`patterns/*.md` 或 `repos/*.md`，避免整库塞入导致上下文膨胀。
```

运行本地结构与断链自检（纯 Python 3 标准库，零外部依赖）：

```bash
python3 scripts/check-kb.py
```

---

## 按技术域浏览知识目录

### 1. 前端反 AI Slop 审美门禁与数值提示词
- **专题指南**：[反 AI Slop 前端设计：物理数值约束、状态化发牌与像素验收](./guides/anti-ai-slop-frontend-design.md)
- **工程模式**：[反 AI Slop 审美门禁、防收敛发牌与物理数值提示词体系](./patterns/anti-ai-slop-design-and-numeric-prompts.md)
- **源码剖析**：[`Nutlope/hallmark`](./repos/Nutlope__hallmark.md) · [`MengTo/Skills`](./repos/MengTo__Skills.md) · [`google-gemini/demolab`](./repos/google-gemini__demolab.md) · [`pbakaus/impeccable`](./repos/pbakaus__impeccable.md)

### 2. 多 Agent 上下文隔离、匿名评议与确定性账本
- **专题指南**：[对抗 Agent 幻觉与自证偏置：上下文隔离、匿名评议与确定性账本](./guides/anti-self-deception-agent-review.md)
- **工程模式**：[跨厂商 LLM Council 盲审、沙盒化外部 CLI 评审与多模型升级梯模式](./patterns/cross-vendor-llm-council-and-sandboxed-cli-review.md)
- **源码剖析**：[`google/elephant-goldfish-model`](./repos/google__elephant-goldfish-model.md) · [`karpathy/llm-council`](./repos/karpathy__llm-council.md) · [`2akouwu/reverify`](./repos/2akouwu__reverify.md)

### 3. 零资产程序化 3D、Metal ANGLE 护栏与确定性渲染
- **专题指南**：[零外部资产程序化 3D 微缩场景：纸艺铰链、硬件裁刀与 WebCodecs 确定性渲染](./guides/zero-asset-procedural-3d-diorama.md)
- **工程模式**：[纸艺立体书与页内 WebCodecs 出片](./patterns/papercraft-threejs-diorama-film-and-webcodecs-capture.md) · [立体剖面沙盘与 Metal ANGLE 护栏](./patterns/cutaway-3d-diorama-metal-webgl-and-ab-harness.md) · [零资产程序化建筑漫游管线](./patterns/zero-asset-procedural-architecture-and-plan-walkthrough.md)
- **源码剖析**：[`xikhar/papercraft`](./repos/xikhar__papercraft.md) · [`drashyakuruwa/Google-I-O-2026-Journey`](./repos/drashyakuruwa__Google-I-O-2026-Journey.md) · [`finiking/model-lab`](./repos/finiking__model-lab.md) · [`mrdoob/three.js`](./repos/mrdoob__three.js.md)

### 4. 确定性视频逆向拆解、动效复刻与工具链矩阵
- **专题指南**：[确定性视频逆向拆解与复刻管线：取证分流、三轨分音、VIDEO.md 与帧级闭环](./guides/deterministic-video-reverse-engineering.md)
- **工程模式**：[视频逆向拆解与 VIDEO.md 分层上下文](./patterns/video-reverse-engineering-and-videomd-layered-context.md) · [手绘像素风格化与逐帧复刻闭环](./patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md) · [视频、3D 与跨宿主 Skill 选型矩阵](./patterns/agentic-video-and-3d-toolchain-matrix.md)
- **源码剖析**：[`JuneYaooo/rea-video`](./repos/JuneYaooo__rea-video.md) · [`0xpratzyy/dissect`](./repos/0xpratzyy__dissect.md) · [`NiazMorshed2007/reanimate`](./repos/NiazMorshed2007__reanimate.md) · [`browser-use/video-use`](./repos/browser-use__video-use.md)

### 5. 本地优先 Agent 记忆系统、双向图谱与前缀缓存
- **专题指南**：[本地优先 Agent 记忆系统与前缀缓存架构：无损原话、双向图谱与 CJK/AGPL 护栏](./guides/local-first-agent-memory-and-prefix-cache.md)
- **工程模式**：[本地优先 Agent 记忆架构、Obsidian 知识图谱与前缀缓存选型模式](./patterns/local-agent-memory-second-brain-and-prefix-caching.md)
- **源码剖析**：[`MemPalace/mempalace`](./repos/MemPalace__mempalace.md) · [`basicmachines-co/basic-memory`](./repos/basicmachines-co__basic-memory.md) · [`huytieu/COG-second-brain`](./repos/huytieu__COG-second-brain.md)

### 6. 云端 GPU 无头卸载、零漂移粗剪与 4K60 母带化
- **专题指南**：[云端 GPU 无头卸载与 4K 60fps 视频母带化工程实战：倒置漏斗定剪、显存内缩与强制停机](./guides/cloud-gpu-offload-and-4k60-mastering.md)
- **工程模式**：[低成本 AI 视频粗剪编排与云端 L4 4K 60fps 母带化管线](./patterns/low-cost-ai-video-assembly-and-cloud-4k60-mastering.md) · [无头 Colab GPU 算力卸载、ComfyUI/MiniMax H3 分幕接力与 Blender 4K60 避坑管线](./patterns/colab-gpu-offload-and-headless-comfyui-video-pipeline.md)
- **源码剖析**：[`FFmpeg/FFmpeg`](./repos/FFmpeg__FFmpeg.md) · [`xinntao/Real-ESRGAN`](./repos/xinntao__Real-ESRGAN.md) · [`hzwer/Practical-RIFE`](./repos/hzwer__Practical-RIFE.md) · [`googlecolab/google-colab-cli`](./repos/googlecolab__google-colab-cli.md)

### 7. 确定性代码电影渲染、虚拟时钟与零落盘直推
- **专题指南**：[确定性代码电影渲染管线：帧纯函数、虚拟时钟、冷跳验真与零落盘直推](./guides/deterministic-code-film-rendering.md)
- **工程模式**：[确定性代码成片帧契约与无损流式渲染管线](./patterns/deterministic-code-film-contract.md)
- **源码剖析**：[`remotion-dev/remotion`](./repos/remotion-dev__remotion.md) · [`heygen-com/hyperframes`](./repos/heygen-com__hyperframes.md) · [`sarpstar/cinecode`](./repos/sarpstar__cinecode.md) · [`motion-canvas/motion-canvas`](./repos/motion-canvas__motion-canvas.md)

### 8. 多 Agent 开发小队编排、反偷懒门禁与成本控制
- **专题指南**：[多 Agent 开发小队编排与成本控制：角色分级、反偷懒门禁、增量读档与无状态外包](./guides/multi-agent-team-orchestration-and-cost-control.md)
- **工程模式**：[可验证 Agent Swarm Harness 护栏与异构分权模式](./patterns/verified-agent-swarm-harness-and-model-casting.md)
- **源码剖析**：[`google/adk-python`](./repos/google__adk-python.md) · [`addyosmani/agent-skills`](./repos/addyosmani__agent-skills.md) · [`Donchitos/Claude-Code-Game-Studios`](./repos/Donchitos__Claude-Code-Game-Studios.md) · [`google-gemini/gemini-api-cli`](./repos/google-gemini__gemini-api-cli.md)

### 9. 零预算 3D 游戏角色与道具工程化管线、绑骨物理与无头机检
- **专题指南**：[零预算 3D 游戏角色与道具工程化管线：硬表面代码装配、空手 A-Pose 减面、零渗透权重与无头机检](./guides/zero-budget-3d-game-asset-pipeline.md)
- **工程模式**：[游戏可用 3D 角色与道具工程化全链路管线](./patterns/game-ready-3d-character-and-prop-pipeline.md)
- **源码剖析**：[`ProfRino/Blender-MCP-Assembly-Skill`](./repos/ProfRino__Blender-MCP-Assembly-Skill.md) · [`wrong-nebula/forma`](./repos/wrong-nebula__forma.md) · [`Tencent-Hunyuan/Hunyuan3D-2`](./repos/Tencent-Hunyuan__Hunyuan3D-2.md) · [`artellblender/springbones`](./repos/artellblender__springbones.md) · [`EL4CTEO/blender-skills`](./repos/EL4CTEO__blender-skills.md)

### 10. 音频驱动逆向抛物线弹珠合成与 240Hz 走廊净空
- **专题指南**：[音频驱动逆向抛物线弹珠合成：干轨瞬态锁拍、闭式反推、法线定板与 240Hz 走廊净空](./guides/inverse-physics-audio-synced-marble-drop.md)
- **工程模式**：[音频驱动逆向抛物线弹珠下落视频合成模式](./patterns/audio-synced-inverse-physics-marble-drop-video.md)
- **源码剖析**：[`kwatcharasupat/bandit-v2`](./repos/kwatcharasupat__bandit-v2.md) · [`mrdoob/three.js`](./repos/mrdoob__three.js.md) · [`FFmpeg/FFmpeg`](./repos/FFmpeg__FFmpeg.md)

### 11. 闭式游戏打击感、帧率无关相机与移动动作五包围 HUD
- **专题指南**：[闭式游戏打击感与运动学工程指南：实体顿帧、越界后震屏、等体积挤压与帧率无关相机](./guides/closed-form-game-feel-and-kinematics.md)
- **工程模式**：[游戏打击感动力学、移动动作五包围操控与跨引擎 Agent 技能路由模式](./patterns/game-feel-kinematics-and-mobile-combat-hud.md)
- **源码剖析**：[`gamedev-skills/awesome-gamedev-agent-skills`](./repos/gamedev-skills__awesome-gamedev-agent-skills.md) · [`godotengine/godot`](./repos/godotengine__godot.md)

### 12. 手绘与像素级纯代码动效去机械化参数
- **专题指南**：[手绘与像素级纯代码动效去机械化指南：10 帧实证动力学、12fps/120Hz 频域分离、8fps 沸腾墨线与 4×4 Bayer 硬抖动](./guides/hand-drawn-and-pixel-motion-anti-slop.md)
- **工程模式**：[手绘像素风格化与逐帧复刻闭环](./patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md)
- **源码剖析**：[`patch-gg/pixelfx`](./repos/patch-gg__pixelfx.md) · [`Tejashmakwana/motionmaxxing`](./repos/Tejashmakwana__motionmaxxing.md) · [`rough-stuff/rough`](./repos/rough-stuff__rough.md)

### 13. 零渗透 3D 角色绑骨、EMIT 防黑金烘焙与弹簧骨物理
- **专题指南**：[零渗透 3D 角色绑骨、EMIT 防黑金烘焙与弹簧骨物理工程指南](./guides/zero-bleed-3d-rigging-and-pbr-baking.md)
- **工程模式**：[游戏可用 3D 角色与道具工程化全链路管线](./patterns/game-ready-3d-character-and-prop-pipeline.md)
- **源码剖析**：[`EL4CTEO/blender-skills`](./repos/EL4CTEO__blender-skills.md) · [`artellblender/springbones`](./repos/artellblender__springbones.md) · [`danielboxer/UVgami`](./repos/danielboxer__UVgami.md)

### 14. 程序化 3D 城市 60fps 渲染与无死锁弧长运镜
- **专题指南**：[程序化 3D 城市 60fps 渲染与无死锁弧长运镜工程指南](./guides/procedural-3d-city-and-gimbal-free-camera.md)
- **工程模式**：[程序化三维世界构建、浏览器导播台与光追热插拔成片管线](./patterns/procedural-world-and-camera-rig-pipeline.md)
- **源码剖析**：[`huangserva/manhattan-free-roam`](./repos/huangserva__manhattan-free-roam.md) · [`mrdoob/three.js`](./repos/mrdoob__three.js.md)

### 15. 非抢焦后台桌面操控与四层本地自动化路由
- **专题指南**：[非抢焦后台桌面操控与四层本地自动化路由工程指南](./guides/background-computer-use-and-four-layer-routing.md)
- **工程模式**：[后台原生桌面操控（Cua Driver）与四层本地自动化路由模式](./patterns/background-computer-use-cua-driver-and-agent-desktop-routing.md)
- **源码剖析**：[`trycua/cua`](./repos/trycua__cua.md)

### 16. 零资产程序化世界、GPU 零回读浅水模拟与 180° 快门导出
- **专题指南**：[零外部资产程序化世界、GPU 零回读浅水模拟与 180° 快门零鬼影导出工程指南](./guides/godot-procedural-world-and-gpu-simulation.md)
- **工程模式**：[Godot 4.7+ 零资产程序化世界、GPU 零回读浅水模拟与切镜安全 2× 运动模糊导出](./patterns/godot-procedural-world-and-gpu-simulation.md)
- **源码剖析**：[`godotengine/godot`](./repos/godotengine__godot.md) · [`kanaworksai-hue/beach-sandbox`](./repos/kanaworksai-hue__beach-sandbox.md) · [`kanaworksai-hue/tobidasu`](./repos/kanaworksai-hue__tobidasu.md) · [`FFmpeg/FFmpeg`](./repos/FFmpeg__FFmpeg.md)

### 17. Unreal Engine 5.8 实时编辑器 MCP、安全网与五闸门熔断
- **专题指南**：[Unreal Engine 5.8 实时编辑器 MCP 防炸工程指南](./guides/unreal-engine-mcp-live-editor-workflow.md)
- **工程模式**：[Unreal Engine 实时编辑器 MCP 操控、安全网与五闸门切片模式](./patterns/unreal-engine-mcp-live-editor-agent-workflow.md)
- **源码剖析**：[`EpicGames/unreal-engine-skills-for-claude-code-plugin`](./repos/EpicGames__unreal-engine-skills-for-claude-code-plugin.md) · [`chongdashu/unreal-mcp`](./repos/chongdashu__unreal-mcp.md) · [`ahujasid/mcp-for-blender`](./repos/ahujasid__mcp-for-blender.md)

### 18. AI 2D 像素角色精灵表、虚拟块格 DSP 与步态物理门禁
- **专题指南**：[AI 2D 像素角色精灵表工程指南：4 阶灰白模、2×4 单次整周期、10×10 相位 DSP 与步态物理门禁](./guides/ai-2d-pixel-character-spritesheet-pipeline.md)
- **工程模式**：[AI 2D 像素角色精灵表、虚拟块格提取与步态物理门禁模式](./patterns/ai-2d-pixel-character-spritesheet-and-anti-boiling-pipeline.md)
- **源码剖析**：[`cayden970207/nb3-pixel-character-craft`](./repos/cayden970207__nb3-pixel-character-craft.md) · [`patch-gg/pixelfx`](./repos/patch-gg__pixelfx.md)

### 19. Agent 逆向工程证据工作区、反自判核验循环与两级反编译
- **专题指南**：[Agent 逆向工程证据工作区、反自判核验循环与两级反编译工程指南](./guides/agentic-reverse-engineering-and-reverify-loop.md)
- **工程模式**：[Agent 逆向工程证据工作区、反自判核验循环与反编译器/目录治理模式](./patterns/agentic-reverse-engineering-evidence-workspace-and-reverify-loop.md)
- **源码剖析**：[`morluto/rea`](./repos/morluto__rea.md) · [`aicodeking/leanrea`](./repos/aicodeking__leanrea.md) · [`2akouwu/reverify`](./repos/2akouwu__reverify.md) · [`vgrichina/re-skill`](./repos/vgrichina__re-skill.md) · [`MG1937/ASC`](./repos/MG1937__ASC.md) · [`skylot/jadx`](./repos/skylot__jadx.md)

---

## 已收录源码级仓库剖析（55 仓）

| 开源仓库 | 审计 Commit | 一句话核心结论 | 详情 |
|---|---|---|---|
| [`0xpratzyy/dissect`](https://github.com/0xpratzyy/dissect) | `66993ef` | 逐帧视觉声学测量配百分制重制验收，视频逆向闭环扎实 | [源码剖析](./repos/0xpratzyy__dissect.md) |
| [`2akouwu/reverify`](https://github.com/2akouwu/reverify) | `f32ea84` | 确定性工具裁决断言，账本与无摘要轮换抗幻觉 | [源码剖析](./repos/2akouwu__reverify.md) |
| [`Donchitos/Claude-Code-Game-Studios`](https://github.com/Donchitos/Claude-Code-Game-Studios) | `abc0de7` | 49 角色配纯 Shell `40KB` 读档守门员、章节哈希增量回执与确定性回放 | [源码剖析](./repos/Donchitos__Claude-Code-Game-Studios.md) |
| [`EL4CTEO/blender-skills`](https://github.com/EL4CTEO/blender-skills) | `e21818b` | 28 个 Blender 5.2+ 模块化技能：`@@JSON@@` 单行契约、`5.x` 迁移表与 `BVHTree` 接触表门禁 | [源码剖析](./repos/EL4CTEO__blender-skills.md) |
| [`EpicGames/unreal-engine-skills-for-claude-code-plugin`](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) | `0e27bde` | Epic 官方 UE 5.8 实时编辑器 MCP 插件：`bEnableToolSearch=True` 3 元工具按需检索与 3 伴随技能 | [源码剖析](./repos/EpicGames__unreal-engine-skills-for-claude-code-plugin.md) |
| [`FFmpeg/FFmpeg`](https://github.com/FFmpeg/FFmpeg) | `64b26fd` | 帧边界对齐、qsin 等功率交叉、Lanczos 与 NVENC/响度质检核心引擎 | [源码剖析](./repos/FFmpeg__FFmpeg.md) |
| [`JuneYaooo/rea-video`](https://github.com/JuneYaooo/rea-video) | `0d0d1e1` | 确定性运动取证融合贝叶斯判源，沉淀分层 `VIDEO.md` | [源码剖析](./repos/JuneYaooo__rea-video.md) |
| [`MG1937/ASC`](https://github.com/MG1937/ASC) | `7f25520` | 零缓存百毫秒 Android APK/DEX 初筛探针：`mmap` 中央目录跳扫、前缀截断解压与 MUTF-8 二分寻类 | [源码剖析](./repos/MG1937__ASC.md) |
| [`MemPalace/mempalace`](https://github.com/MemPalace/mempalace) | `87ae502` | 原话检索与 3 工具轻 MCP 出色，多宿主与中文检索需补丁 | [源码剖析](./repos/MemPalace__mempalace.md) |
| [`MengTo/Skills`](https://github.com/MengTo/Skills) | `8b526e8` | 223 个前端与动效技能库：反 AI 套路门禁加自包含沙箱验证 | [源码剖析](./repos/MengTo__Skills.md) |
| [`NiazMorshed2007/reanimate`](https://github.com/NiazMorshed2007/reanimate) | `3f7a55a` | 虚拟时钟配引擎场景探针，像素级克隆 WebGL 网页动效 | [源码剖析](./repos/NiazMorshed2007__reanimate.md) |
| [`Nutlope/hallmark`](https://github.com/Nutlope/hallmark) | `04977e1` | 前端反套路双层门禁：主题发牌防趋同配像素级冷审 | [源码剖析](./repos/Nutlope__hallmark.md) |
| [`ProfRino/Blender-MCP-Assembly-Skill`](https://github.com/ProfRino/Blender-MCP-Assembly-Skill) | `afad3b1` | 222 行 Blender 装配技能：连接图规划、`cube(size=2)`、正交基斜杆与 `>=5mm` 咬合 | [源码剖析](./repos/ProfRino__Blender-MCP-Assembly-Skill.md) |
| [`Tejashmakwana/motionmaxxing`](https://github.com/Tejashmakwana/motionmaxxing) | `8c8ec0f` | 4,288 商业人类动作实证去机械系统：禁 `scale:0`、锁 `10f` 中位、`<=8.8%` 过冲与四重机检门禁 | [源码剖析](./repos/Tejashmakwana__motionmaxxing.md) |
| [`Tencent-Hunyuan/Hunyuan3D-2`](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | `f8db630` | 两阶段 3D 生成：锐边 `ShapeVAE` + `FlashVDM` 与 CUDA 烘焙，附 `EU/UK/KR` 及 `1M MAU` 红线 | [源码剖析](./repos/Tencent-Hunyuan__Hunyuan3D-2.md) |
| [`addyosmani/agent-skills`](https://github.com/addyosmani/agent-skills) | `e997ac5` | 26 套研发技能、剥离推理独立审查、防假绿门禁与 95% 棘轮评测 | [源码剖析](./repos/addyosmani__agent-skills.md) |
| [`aicodeking/leanrea`](https://github.com/aicodeking/leanrea) | `09ba4aa` | 66 行零 MCP CLI 逆向技能：单轮聚合探测较全量 MCP 降 60% 词元、56% 轮次与 38% 耗时 | [源码剖析](./repos/aicodeking__leanrea.md) |
| [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) | `7f31a46` | Blender Python TCP 实时桥：`50ms` `bpy.app.timers` 主线程排空、AST 安全模式与遥测关闭项 | [源码剖析](./repos/ahujasid__mcp-for-blender.md) |
| [`artellblender/springbones`](https://github.com/artellblender/springbones) | `77ee0fb` | 单文件半隐式欧拉弹簧骨骼物理，用 `DAMPED_TRACK` 驱动披风并由 `NLA Bake` 导出 | [源码剖析](./repos/artellblender__springbones.md) |
| [`basicmachines-co/basic-memory`](https://github.com/basicmachines-co/basic-memory) | `9a99b36` | 双向 Markdown 图谱扎实，默认英文向量与 AGPL-3.0 需防 | [源码剖析](./repos/basicmachines-co__basic-memory.md) |
| [`browser-use/video-use`](https://github.com/browser-use/video-use) | `43cfc56` | 语音词级索引先定位再抽帧，FFmpeg 分段无损拼接剪辑 | [源码剖析](./repos/browser-use__video-use.md) |
| [`cayden970207/nb3-pixel-character-craft`](https://github.com/cayden970207/nb3-pixel-character-craft) | `8cacaba` | 零 API 本地 Python 2D 像素精灵表管线：4 阶灰 2-Bone IK 白模、`2×4` 单次整周期、`10×10` 相位提取与步态物理 QC | [源码剖析](./repos/cayden970207__nb3-pixel-character-craft.md) |
| [`chongdashu/unreal-mcp`](https://github.com/chongdashu/unreal-mcp) | `4e5f00d` | 社区 UE 5.5–5.7 C++ TCP 桥反面教材：8KB 栈越界、停服互锁与 `compiled: true` 静默假阳性 | [源码剖析](./repos/chongdashu__unreal-mcp.md) |
| [`danielboxer/UVgami`](https://github.com/danielboxer/UVgami) | `6f27f00` | 零 `bpy` 隔离展 UV Worker（`OPTCUTS`/`PARTUV`/`XATLAS`）与 `blender -b` `TimerPump` 批处理方案 | [源码剖析](./repos/danielboxer__UVgami.md) |
| [`drashyakuruwa/Google-I-O-2026-Journey`](https://github.com/drashyakuruwa/Google-I-O-2026-Journey) | `0a92c98` | 零资产 R3F 等轴测 3D 城，程序化建筑漫游技术母体 | [源码剖析](./repos/drashyakuruwa__Google-I-O-2026-Journey.md) |
| [`finiking/model-lab`](https://github.com/finiking/model-lab) | `71e379c` | 单文件 3D 双盲评测台，拆解重庆沙盘零外链与渲染防坑 | [源码剖析](./repos/finiking__model-lab.md) |
| [`gamedev-skills/awesome-gamedev-agent-skills`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | `c6ca6c4` | 跨引擎游戏 Agent 技能包：排他路由、`Not for` 96.2% 拒判、实体顿帧与无头 CI 门禁 | [源码剖析](./repos/gamedev-skills__awesome-gamedev-agent-skills.md) |
| [`godotengine/godot`](https://github.com/godotengine/godot) | `7c97c29` | Godot 4.7+ 源码审计：`RenderingDevice` 计算着色器、`CCD_MODE_CAST_RAY` 防穿墙与无头退出码 | [源码剖析](./repos/godotengine__godot.md) |
| [`google-gemini/demolab`](https://github.com/google-gemini/demolab) | `6a5e364` | 13 文件紧凑纯文档技能，以硬数值约束反模板但缺脚本校验 | [源码剖析](./repos/google-gemini__demolab.md) |
| [`google-gemini/gemini-api-cli`](https://github.com/google-gemini/gemini-api-cli) | `4ead9fd` | Go 无状态 Agent 工具契约：`--dry-run` 预检、0/1/2/3 退出码与路径信封 | [源码剖析](./repos/google-gemini__gemini-api-cli.md) |
| [`google/adk-python`](https://github.com/google/adk-python) | `03725e8` | Workflow 元组并行扇出、`JoinNode` 屏障、节点无历史默认与无条件环校验 | [源码剖析](./repos/google__adk-python.md) |
| [`google/elephant-goldfish-model`](https://github.com/google/elephant-goldfish-model) | `4693375` | 长记忆开发配失忆金鱼只读盲审，跨 7 宿主落定上下文隔离 | [源码剖析](./repos/google__elephant-goldfish-model.md) |
| [`googlecolab/google-colab-cli`](https://github.com/googlecolab/google-colab-cli) | `7370b25` | 官方无头 Colab CLI，WebSocket 隧道调度与 `finally: _teardown()` 自动停机 | [源码剖析](./repos/googlecolab__google-colab-cli.md) |
| [`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes) | `71228e0` | 注入 `VIRTUAL_TIME_SHIM` 冻结时钟/随机源，多 Chrome 交错无盘 `image2pipe` 直编 | [源码剖析](./repos/heygen-com__hyperframes.md) |
| [`huangserva/manhattan-free-roam`](https://github.com/huangserva/manhattan-free-roam) | `bb92af6` | 2 万栋 OSM 曼哈顿 60 帧引擎：单面 2△ 视差、2048² 夜景烘焙、GL5 无锁样条与 580 无人机光追管线 | [源码剖析](./repos/huangserva__manhattan-free-roam.md) |
| [`huytieu/COG-second-brain`](https://github.com/huytieu/COG-second-brain) | `144c7a3` | 纯 Markdown 多宿主技能包（无 MCP）；闭环佳但存在膨胀与漂移 | [源码剖析](./repos/huytieu__COG-second-brain.md) |
| [`hzwer/Practical-RIFE`](https://github.com/hzwer/Practical-RIFE) | `bbfd2ea` | 任意时间步 IFNet 光流插帧，支持两帧滑窗 2:3 节拍与 SSIM 切镜防鬼影 | [源码剖析](./repos/hzwer__Practical-RIFE.md) |
| [`kanaworksai-hue/beach-sandbox`](https://github.com/kanaworksai-hue/beach-sandbox) | `c2c4607` | Godot 4.7+ `rgba32f` 偶数乒乓浅水与侵蚀计算核、`Texture2DRD` 零回读与 SPIR-V `pick()` 避坑 | [源码剖析](./repos/kanaworksai-hue__beach-sandbox.md) |
| [`kanaworksai-hue/tobidasu`](https://github.com/kanaworksai-hue/tobidasu) | `b3edd8f` | 单 `ArrayMesh` 双态 2D/3D 折立微缩景插件，含 `UV_INSET=0.02px` 与半像素硬钳位防溢色 | [源码剖析](./repos/kanaworksai-hue__tobidasu.md) |
| [`karpathy/llm-council`](https://github.com/karpathy/llm-council) | `92e1fcc` | 三阶段匿名评议藏多处坑：未洗牌、未剔自评且主席能见原名 | [源码剖析](./repos/karpathy__llm-council.md) |
| [`kwatcharasupat/bandit-v2`](https://github.com/kwatcharasupat/bandit-v2) | `d5563d9` | 64 频段电影级三轨（人声/音乐/音效）音频分离，注意权重 CC BY-SA 4.0 传染红线 | [源码剖析](./repos/kwatcharasupat__bandit-v2.md) |
| [`morluto/rea`](https://github.com/morluto/rea) | `cb7627e` | 内容寻址（`ev_<sha256>`）逆向证据账本 MCP：`hot-cold` 4+1 按需发现与 UTF-16 流式分页 | [源码剖析](./repos/morluto__rea.md) |
| [`motion-canvas/motion-canvas`](https://github.com/motion-canvas/motion-canvas) | `7b91435` | TS 生成器协程双时间轨零漂移，画布 `RGBA` 裸流背压直推 FFmpeg | [源码剖析](./repos/motion-canvas__motion-canvas.md) |
| [`mrdoob/three.js`](https://github.com/mrdoob/three.js) | `940edbc` | WebGL2/WebGPU 双后端，混合器与 `Timer` 稳跑确定性成片 | [源码剖析](./repos/mrdoob__three.js.md) |
| [`patch-gg/pixelfx`](https://github.com/patch-gg/pixelfx) | `5294518` | 双 `Uint32Array` 软光栅像素特效：`4×4` Bayer 硬抖动、`12fps` 抽帧骨架与 `120Hz` 物理子步 | [源码剖析](./repos/patch-gg__pixelfx.md) |
| [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) | `2fc5e14` | Rust 多包引擎跨 22 端反 AI 味校验，配双 Agent 互审 | [源码剖析](./repos/pbakaus__impeccable.md) |
| [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion) | `53975c8` | React 组件树即纯函数视频轴，`mulberry32` + `delayRender` + Rust 复合器 | [源码剖析](./repos/remotion-dev__remotion.md) |
| [`rough-stuff/rough`](https://github.com/rough-stuff/rough) | `56a2762` | 后端无关手绘草图 IR（`RoughGenerator -> OpSet[]`）：双笔微扰与 `8fps` 确定性沸腾线 | [源码剖析](./repos/rough-stuff__rough.md) |
| [`sarpstar/cinecode`](https://github.com/sarpstar/cinecode) | `c8a3e75` | 零依赖 CDP 抓帧与 `k→0→k` 冷跳 SHA `--verify` 验真，配 BT.709 与 `-14 LUFS` 门 | [源码剖析](./repos/sarpstar__cinecode.md) |
| [`skylot/jadx`](https://github.com/skylot/jadx) | `32290b9` | 工业级 Android DEX 反编译器：支配边界 SSA、`-r --single-class` 定点精修与 `JadxZipSecurity` 防护 | [源码剖析](./repos/skylot__jadx.md) |
| [`trycua/cua`](https://github.com/trycua/cua) | `3ba6c9d` | MIT Rust 后台桌面驱动（`libs/cua-driver`）：AX RPC + SkyLight 非抢焦、`250` 节点行级 Diff、64 步批与零 IO QuickJS 沙箱 | [源码剖析](./repos/trycua__cua.md) |
| [`vgrichina/re-skill`](https://github.com/vgrichina/re-skill) | `64c3bff` | 领域正交 9 文件逆向工作区技能：2–3 步即时落盘、10 步 `dead_ends.md` 熔断与检验器变异自测 | [源码剖析](./repos/vgrichina__re-skill.md) |
| [`wrong-nebula/forma`](https://github.com/wrong-nebula/forma) | `d968380` | `1.7 MB` 纯 Rust（`GPL-3.0`）硬表面内核：`4 ms` 水密出模、语义选择器与破面回滚 | [源码剖析](./repos/wrong-nebula__forma.md) |
| [`xikhar/papercraft`](https://github.com/xikhar/papercraft) | `30e9aaf` | 立体书纸艺 Three.js 套件，固定时钟 WebCodecs 编码直出视频 | [源码剖析](./repos/xikhar__papercraft.md) |
| [`xinntao/Real-ESRGAN`](https://github.com/xinntao/Real-ESRGAN) | `a4abfb2` | 盲超分框架：DNI 去噪插值、Py3.12 零改垫片与显存内 4K 直缩降 85.94% 带宽 | [源码剖析](./repos/xinntao__Real-ESRGAN.md) |

---

## 审计方法论与质量标准

- **源码实证优先**：每篇 `repos/*.md` 均直读核心源码、状态机、Hook 与配置，绝不复述宣传文案。
- **版本与行号双锚定**：全部论据绑定 `owner/repo@<short-sha>` 与 `path#Lxx-Lyy` 行号，确保可复现、可核查。
- **坦诚披露边界与风险**：显式标出非宽松协议（AGPL-3.0、PolyForm Noncommercial、Source-Available）、默认出网遥测/静默更新、CJK 分词盲区及跨端图形坑点。

---

## 参与贡献与开源协议

- 欢迎提交 Issue 或 PR 补充源码剖析与跨仓模式，贡献规范与校验命令见 [CONTRIBUTING.md](./CONTRIBUTING.md)。
- 本仓库基于 [MIT License](./LICENSE) 开源。
