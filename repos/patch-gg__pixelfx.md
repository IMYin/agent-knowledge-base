---
title: "patch-gg/pixelfx"
date: 2026-11-27
repo: "patch-gg/pixelfx"
commit: "5294518"
tags:
  - pixel-art
  - procedural-vfx
  - software-rasterizer
  - sprite-sheet
  - gamedev
  - agent-skills
  - claude-code-plugin
summary: "零运行时依赖的纯代码像素特效与 3D 逆运动学演武动画库（21 类共 244 个特效），通过双缓冲软光栅、4×4 Bayer 抖动、确定性物理步进与“草稿—渲染—看图—机检”Claude Code 技能闭环产出可实时换色与导图集的游戏 VFX。"
domain: "frontend"
verdict: "零依赖软光栅配抖动出244像素特效，带自检闭环"
summary_en: "Zero-dependency procedural pixel VFX (244 effects) and 3D IK library using double-buffered software rasterization, Bayer dithering, and QA loop."
visibility: "public"
---

# patch-gg/pixelfx

> 仓库地址：https://github.com/patch-gg/pixelfx · 审计版本：`patch-gg/pixelfx@5294518` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：Patch 出品的零运行时依赖 ESM 像素艺术特效库与 Claude Code 插件技能（`v0.3.1`，`package.json#L1-L23`、`.claude-plugin/plugin.json#L1-L14`、`skills/pixelfx/SKILL.md#L1-L158`），在 21 个分类目录中内置 **244 个代码驱动特效**（`docs/CATALOG.md#L1-L5`、`src/fx/categories.js#L3-L25`；注：`.claude-plugin/plugin.json#L5` 文案仍写为 20 个分类），服务浏览器 Canvas/WebGL 游戏及 Godot、Unity、Phaser 等任意引擎的精灵表（Sprite Sheet）工作流。
- **相比常规做法解决的关键痛点**：
  1. **告别静态贴图僵化与“一次性提示词糊图”**：全特效以纯 JS 过程式代码编写，不依赖外部位图，支持运行时无损换色（`palette`）、水平镜像（`flip`）、角度旋转（`angle`）、切分随机种子（`seed`）及一键烘焙 Aseprite 风格图集；同时将 Hugo Duprez（Sprite Fusion）方法论编码进 `SKILL.md` 与 CLI，强制 Agent 经历「搜参考 → 多草稿并排比较 → 渲染看 Contact Sheet → 逐条修病灶 → `check.mjs` 机检」迭代闭环（`skills/pixelfx/SKILL.md#L14-L134`）。
  2. **解决“炫酷特效贴在木桩假人上”的无力感**：引入 `act`（角色表演契约）与实时 3D 骨骼像素渲染器，把前摇蓄力、12fps 抽帧姿态、命中全局顿帧（Hit-Stop）、震屏、靶标弹簧回弹与收招恢复编排为可导出的时间轴数据（`docs/AUTHORING.md#L71-L112`、`src/core/act.js#L454-L466`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：纯 Node.js（`>=18`）与浏览器原生 ES Modules，运行时 **0 第三方依赖**（`package.json#L7-L19`）；仅构建静态画廊页面时使用 `devDependencies` 中的 `esbuild`（`package.json#L20-L22`、`tools/build-gallery.mjs#L7-L38`），GIF/MP4 预览按需调用系统 `ffmpeg`。
- **关键目录树与职责划分**（`patch-gg/pixelfx@5294518`，共 313 个受控文件）：
  - `src/core/`（15 个核心模块，统一经 `src/core/index.js#L1-L16` 导出）：`fx.js`（帧缓冲/实例化/合成）、`painter.js`（软光栅图元与 Bayer 抖动）、`color.js`（27 套 `PAL` 色阶与 `fit` 重采样）、`math.js`（缓动、整数哈希、`mulberry32`、周期循环噪声）、`sim.js`（12 类粒子/刚体碎片/光源/冰晶等高级特效基元）、`particles.js` & `shapes.js`（纯函数循环粒子与几何）、`rig.js`（3D 骨骼 IK 与 Z-Buffer 像素小人光栅化）、`act.js`（顿帧/震屏/稻草靶/贴身状态迁移）、`poses.js`、`chain.js`（多特效招式串联）、`actor.js`、`font.js`、`scene.js`。
  - `src/fx/`：21 个分类目录（`moves`、`fire`、`explosions`、`water`、`ice`、`lightning`、`scifi`、`melee`、`impacts`、`projectiles`、`spawn`、`arcane`、`holy`、`shadow`、`status`、`nature`、`weather`、`ui`、`pickups`、`transitions`、`critters`），每个目录可含共享 `_lib.js`，另由 `tools/index.mjs` 自动生成全量注册表 `src/fx/index.js`。
  - `tools/`：零安装 Node CLI 工具链——`render.mjs`、`act.mjs`、`compare.mjs`、`check.mjs`、`list.mjs`、`new.mjs`、`index.mjs`、`build-gallery.mjs`、`serve.mjs`、`sheets.mjs`、`montage.mjs` 及共享库 `tools/lib/{fxlib,png}.mjs`。
  - `gallery/`：交互式浏览器实时预览画廊（HTML/CSS/JS）。
  - `.claude-plugin/` & `skills/pixelfx/SKILL.md`：Claude Code 插件清单与作者级制作手册。

## 核心实现源码级剖析（附文件路径与行号）

1. **双缓冲 CPU 软件光栅器、4×4 Bayer 有序抖动与调色板自适应重采样**（`src/core/fx.js#L12-L131`、`src/core/painter.js#L9-L353`、`src/core/color.js#L6-L87`、`tools/lib/fxlib.mjs#L130-L143`）：
   - **Color + Light 独立 32 位整像素缓冲**：`createFrame(w, h, ox, oy)` 分配 `color`（主像素，小端 `ABGR` 排列直接对应 `ImageData` 内存布局，`color.js#L1-L10`）与 `light`（加性辉光）两块 `Uint32Array(w * h)`，并通过 `WeakMap` 为每个 `frame` 缓存复用单例 `Painter`（`fx.js#L12-L27`）。
   - **局部空间光栅与硬件无关像素艺术规则**：`Painter.place(x, y, flip, angle)` 在局部原点（如角色脚底或枪口 `(0, 0)`）与画布整像素格之间建立精确仿射映射（`toX/toY`、`fromX/fromY`、`cellX/cellY`，`painter.js#L30-L44`），所有填充图元底层经 `each(x0, y0, x1, y1, fn)` 遍历局部包围盒覆盖的屏幕像素中心再反算局部坐标调用逐像素着色器 `shade(x0, y0, x1, y1, fn)`（`#L108-L135`），确保任何 `flip`/`angle` 都不出现半像素模糊或锯齿破洞。
   - **严格区分硬抖动与软半透明体积**：普通绘图原语（`dot`、`line`、`beam`、`circle`、`ellipse`、`ring`、`arc`、`rect`、`poly`、`sprite`、`text`、`mask`/`outline`，`painter.js#L97-L352`）统一通过 `put()` 写入，半透明衰减按 `4×4` `BAYER` 矩阵阈值直接裁决丢弃而不做 Alpha 混色（`#L10`, `#L46-L53`），保持纯正像素边缘；仅烟雾/尘埃/蒸汽等软体积调用 `blendPx()`/`disc()` 执行真实 `alpha` 混合（`#L69-L89`）。
   - **透明底加性辉光反解与边缘柔化**：`composite()` 在无背景（`bg === null`）导出透明图集时，把累加辉光预乘进像素色再以 `na = min(1, max(pa, max(lr, lg, lb) / 255))` 反解出不溢出且在暗场景上呈现加性混合效果的新 Alpha（`fx.js#L116-L126`）；离线渲染工具在非全屏特效上默认调用 `edgeFade(frame, 8)`（`fxlib.mjs#L130-L143`），用 Hermite 平滑曲线将距画布边缘 `8px` 内的辉光衰减至零，防止游戏引擎贴片时露出矩形光晕截断框。
   - **27 套色阶与长度无关索引**：`color.js#L52-L83` 预置 `PAL`（`fire`/`ice`/`arcane`/`shadow`/`cyber` 等）色相偏移色阶（暗部偏冷、亮部偏暖白）；`resolveOptions()` 借助 `fit(r, n)` 将调用方传入的任意长度 `palette` 及额外色阶参数保真两端重采样到特效期望步长（`fx.js#L38-L44`、`color.js#L37-L41`），特效内部始终通过 `at(r, t)` 离散索引阶梯色而非平滑插值（`color.js#L43`）。

2. **Pure / Simulated 双模式契约、120Hz 物理子步与种子确定性体系**（`src/core/fx.js#L50-L93`、`src/core/math.js#L53-L152`、`src/core/sim.js#L19-L442`、`src/fx/ice/frost-nova.js#L80-L215`）：
   - **纯函数与模拟态双轨抽象**：循环类与时间解析型特效仅导出无状态 `draw(p, t, o)`（可选 `drawBack`）；带粒子、惯性、碰撞的特效导出 `create(o)` 返回 `{ update(dt), draw(p), drawBack?(p) }`（`docs/AUTHORING.md#L13-L45`）。`createFx()` 在 `update(dt)` 内按 `Math.max(1, Math.ceil(dt * 120 - 1e-9))` 自动将步长细分至 **`>= 120 Hz`**，保证 30fps 导出图集与 60/144fps 游戏运行时的抛物线弹道与阻尼完全一致（`fx.js#L63-L69`）；调用 `stop()` 触发 `FADE = 0.3s` 渐隐退出（`#L29`, `#L73`, `#L86-L91`）。
   - **全仓零 `Math.random` 与无缝循环噪声**：`math.js#L54-L99` 提供基于 Murmur 常数雪崩混合的整数哈希 `hash(...ns)`、`rand(...ns)` 与 `mulberry32` 状态机 `Rng`；针对无缝循环特效提供晶格取模平铺噪声 `tileNoise`/`tileFbm`（滚动整数个周期 `py` 即可无缝首尾相接）以及二维圆周采样 `loopNoise(phase)`（`#L129-L152`）。
   - **高复用 VFX 工具箱（`sim.js`）**：移植并半尺度适配 Sprite Fusion 的 `GRAVITY = 950 px/s²`（`sim.js#L10`，因原版以 `2 单位 = 1px` 计），内置 12 种粒子 `P.*`（`SPARK` 速度矢量拉伸加地面反弹发光、`STREAK` 加速聚能虚线、`FIRE` 随寿命沿 `FIRE_RAMP` 冷却并在 `PF.SMOKES` 标志下死亡派生三圆盘体积烟 `SMOKE`、`BRAND` 飞溅火块落地触发 `onLand` 回调喂养 `Blazes` 小火堆，`#L20-L276`）、刚体碎块 `Bits`（`SHARD`/`CHUNK`/`DRIP`，`#L279-L341`）、二次衰减光源 `Lights`（`#L344-L360`）以及 `sparkle`、`flare`、透视地面环 `band`（通过 `keep(ang)` 分离远半环到 `drawBack`）和刻面冰晶 `crystal`（`#L363-L442`）。以 `src/fx/ice/frost-nova.js#L40-L215` 为例，蓄力期 `STREAK` 向核心螺旋聚能、爆发期用立方根反解波前到达时间 `reachedAt(d)` 依序顶起三圈前/后层 `crystal`、停驻期随机刷新 `STAR` 闪烁与飘雪、融化期派生 `DRIP` 与升腾 `VAPOUR`，全程与 `act` 顿帧精准咬合。

3. **Dead Cells 式 3D 逆运动学像素角色（`rig.js`）、`act` 演武与 `chain` 招式编排**（`src/core/rig.js#L37-L516`、`src/core/act.js#L17-L486`、`src/core/chain.js#L10-L46`）：
   - **3D 骨架求解 + CPU Z-Buffer 像素化**：`rig.js` 在 `solve(pose)` 中基于固定骨长用解析双骨逆运动学 `ik()` 计算四肢肘膝极向量（持握武器时遍历 16 个方向角求解最贴合握柄的肘位，`#L112-L120`），再在 `300×240` 暂存栅格（`Zb`、`Tone`、`Part`、`Mat`、`Fr`，`#L140-L158`）上用椭球与球体扫掠体绘制躯干四肢及 11 种 3D 武器（`WEAPONS`，`#L265-L352`），随后在 `finish()` 中执行 4 阶卡通色阶量化、四邻域投票消除孤立单像素噪点、跨部位深度突变写黑墨线 `INK` 否则写柔缝 `SEAM` 并外扩 1px 轮廓（`#L355-L428`），结果按量化姿态键缓存于最大 6000 项的 `CACHE`（`#L459-L483`）。
   - **逆骨骼源像素追踪与贴身特效迁移**：`srcFor()` 将每个渲染像素从当前骨骼局部空间反投影回默认站立帧 `REST_FRAMES`，把对应 `24×38` 站立原图索引存入 `out.src`（`rig.js#L406-L412`）。当某特效标记 `act.onBody: true` 时，`act.js#L369-L435` 先在离屏缓冲绘制站立角色与贴身效果，再依据 `B.color[j]` 与 `REST_PX[s]` 的差异，经明暗比例保真函数 `carry()`（`#L189-L195`）将结冰、中毒、扫描线等贴身像素精确“搬运”到任意奔跑/下蹲/挥砍姿态的像素小人身上，同时非身体像素按高度加权随躯干或固定在地面（`shiftOf(ly)`，`#L381-L384`）。
   - **动作节奏与招式链**：`poseAt()` 将四肢关节插值量化到 **12fps 抽帧阶梯**（手绘动画顿挫感），同时保留角色脚部全局坐标 `x, y` 顺滑移动并支持 `"snap"`/`"out"`/`"in"`/`"line"` 到达方式（`act.js#L30-L51`）；命中事件 `hits` 驱动全局逻辑顿帧 `stop`、相机震动 `shake`、多草人靶标 `Target` 弹簧物理（`#L111-L163`）与 `light` 缓冲加法残影（`#L334-L346`），并由 `actTiming()` 导出结构化前摇/命中/恢复数据供外部游戏接入自己角色（`#L454-L466`）。`chain.js#L10-L46` 允许 `moves/*` 将充能、函数轨迹飞弹与命中爆炸及 `shiftKeys`/`shiftHits` 组合成完整连招。

4. **零依赖导出工具链、`check.mjs` 自动化质检与 Claude Skill 闭环**（`tools/lib/png.mjs#L24-L43`、`tools/lib/fxlib.mjs#L197-L262`、`tools/check.mjs#L26-L216`、`gallery/app.js#L23-L337`、`skills/pixelfx/SKILL.md#L19-L158`）：
   - **纯标准库图像/图集生产**：`png.mjs#L24-L43` 仅用 `node:zlib` 与 PNG Sub 滤波器实现 43 行 RGBA PNG 编码；`render.mjs` 与 `act.mjs` 统一生成 16 帧采样对比联系表 `contact.png`、Aseprite JSON 图集（`meta.pixelfx` 写入 `pivot` 与 `act` 时序，`fxlib.mjs#L221-L242`）及可选 GIF/MP4。
   - **全方位机器质检 `tools/check.mjs`**：校验 `meta` 合法性与禁用保留选项名（`x/y/flip/angle/light`），正则静态拦截 `Math.random`（`#L91-L93`）；分配外扩 `M = 24px` 哨兵画布与多种子 `[default, 2, 3, 7]` 捕获越界像素与溢光泄漏（`#L97-L133`）；断言非循环特效在 `t = duration` 归零清空、循环特效首尾帧跳变不超过正常步幅两倍（`seam > max(typical*2, 12)`，`#L135-L151`）；通过临时劫持 `Painter.prototype.put` 注入 4 色短调色板检测颜色数组越界 `NaN`/`undefined`（`#L153-L165`）；校验同种子双跑逐像素一致与单帧中位耗时 `<= 4ms`；并对 `act` 额外检验关键帧乱序、手部够不到（`shortfall > 3.5`）、单帧瞬移 `>30px` 与停顿超时（`#L26-L70`）。
   - **懒加载实时画廊与编码 Agent 工作流**：`gallery/app.js#L119-L147` 仅在视口附近通过 `IntersectionObserver` 实例化 `Player`，并在详情弹窗中实时生成可下载的 Base64 Sprite Sheet PNG 与接入代码；`skills/pixelfx/SKILL.md#L27-L138` 为 Agent 规定了“先搜 `tools/list.mjs` 复用换色 → 开放创作必须出 3–5 份差异化草稿用 `compare.mjs` 比选 → 对照 15 条视觉诊断表看图修 3 轮 → `check.mjs` 零报错”的工程准则。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **真像素化而非“低分辨率矢量降采样”**：全链路在整型像素网格上执行 Bayer 抖动与离散色阶映射，避免了浏览器抗锯齿带来的“伪像素艺术”发糊感，同时透明辉光反解与 `edgeFade` 彻底解决了导出 Sprite Sheet 切边方框问题。
  - **逆向 3D 骨架源映射（`src`）+ 双端可用 `act` 架构**：把 3D 人物姿态渲染成 `24×38` 像素时附带源像素追溯表，让冰霜/中毒等贴身效果无需为每套动作重绘遮罩；同时通过 `actTiming()` 把前摇与顿帧以纯 JSON 暴露给第三方游戏引擎。
  - **可自动化验证“视觉与数学契约”的 `check.mjs`**：把“尾帧忘记清干净”“循环动画最后一帧闪烁跳变”“传入 3 色调色板读出 `undefined`”和“角色手腕够不着特效位置”全变成快速无浏览器依赖的单元测试。
- **局限、隐含假设与潜在坑点**：
  - **CPU 软光栅算力上限**：逐像素 JS 循环（尤其 `rig.js` 的椭球光线求交与 `painter.shade`）对 1x 低分像素风极快（要求 `<= 4ms/帧`），但不适合直接用于 1080p 高分辨率全屏着色或海量同屏粒子。
  - **透明底加性辉光对亮底场景的假设**：`composite()` 在透明图集模式将 `light` 转为带 Alpha 的前景像素（`SKILL.md#L71-L72`），在暗背景叠加自然，若直接贴在纯白/高明度游戏背景上会显脏，需拆分暗层或重写加性通道。
  - **固定身材角色耦合与文档小偏差**：`rig.js` 硬编码 `24×38` 站立人体尺寸与特定 `DUMMY_PAL` 配色（`rig.js#L15-L19`），`onBody` 贴身特效强依赖该几何比率；此外 `.claude-plugin/plugin.json#L5` 仍标注 “20 categories”，与实际 `src/fx/categories.js` 21 类（`moves` + 20 类）及 244 个特效存在一处描述微差。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **代码渲染短视频与像素动画管线复用**：在类似 `code-rendered-film` 或 HTML-to-Video 渲染管线 的纯代码渲染场景中，可直接借鉴 `math.js`（整数雪崩哈希 + `tileFbm`/`loopNoise` 无缝循环噪声）、`painter.js`（4×4 Bayer 有序抖动与 `color`/`light` 双缓冲分离）及 `tools/lib/png.mjs`（零依赖 43 行原生 PNG 编码器）。
  2. **多 Agent 资产生产质检范式**：在编写图像/动效生成 Skill 时，直接复用 `check.mjs` 的“外扩哨兵画布查越界 + 最小参数边界 Monkey-Patch + 双跑确定性断言 + Contact Sheet 诊断表”组合，避免 Agent 盲写代码。
- **关联 Pattern**：[hand-drawn-pixel-stylization-and-animation-remake-loop](../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md) · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md)
