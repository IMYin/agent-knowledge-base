---
title: "rough-stuff/rough"
date: 2026-11-26
repo: "rough-stuff/rough"
commit: "56a2762"
tags:
  - sketchy-graphics
  - procedural-bezier
  - hachure-fill
  - canvas-svg
summary: "经典手绘草图图形库，通过编译期几何中间表示（OpSet）、分段自适应双笔贝塞尔抖动与弓形偏移算法，以及策略模式扫描线排线填充器同时支撑 Canvas2D 与 SVG 输出。"
domain: "frontend"
verdict: "OpSet中间表示配双笔抖动，同一扫线填充双出矢量与位图"
summary_en: "Sketchy graphics library compiling shapes to OpSet IR with adaptive double-stroke Bezier jitter and scanline hachure fills for Canvas2D and SVG."
visibility: "public"
---

# rough-stuff/rough

> 仓库地址：https://github.com/rough-stuff/rough · 审计版本：`rough-stuff/rough@56a2762` · 审计日期：2026-11-26

## 定位与解决的真问题

- **核心定位与目标用户**：面向图表库（如 Excalidraw、Chart.js 插件）、白板工具与可视化应用的轻量级 TypeScript 图形渲染库（npm 包名 `roughjs@4.6.6`），将标准几何图元与 SVG Path 编译为带有自然手绘抖动与排线填充质感（hachure / cross-hatch / zigzag / dots / dashed）的 Canvas2D 或 SVG 图形。
- **相比常规做法解决的关键痛点**：
  1. **告别机械矢量生硬感**：普通 Canvas/SVG 画出的矩形与椭圆绝对平滑对称；`rough` 模拟人手下笔时的起止误差、中段拱起（bowing）、二次复描错位（double-stroke）与椭圆闭合过冲（overlap）。
  2. **Canvas 与 SVG 同源一致输出**：避免为两套渲染后端分别维护抖动逻辑，核心 `RoughGenerator` 只产出纯数据绘图指令集 `Drawable`（`OpSet[]`），由 `RoughCanvas` 与 `RoughSVG` 无状态重放。
  3. **可复现的确定性手绘噪声**：支持显式 `seed` 种子伪随机（PRNG），使动画重绘帧或服务端/客户端渲染不出现画面乱闪（boiling）——除非主动更改种子。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：TypeScript 4.5 + Rollup 打包（输出 ESM/CJS）；核心几何拆分与扫描线算法依托作者拆出的 4 个轻量几何包：`hachure-fill`（旋转多边形扫描线求交）、`path-data-parser`（SVG `d` 解析与标准化）、`points-on-curve`（贝塞尔自适应采样点）、`points-on-path`（SVG 路径转多边形点集）（`package.json#L42-L47`）。
- **关键目录树与职责划分**：
  - `src/rough.ts`：对外门面工厂（`rough.canvas()`、`rough.svg()`、`rough.generator()`、`rough.newSeed()`）。
  - `src/core.ts`：核心类型定义（`Options`、`ResolvedOptions`、`Op`、`OpSet`、`Drawable`、`PathInfo`）。
  - `src/math.ts`：确定性 31 位乘同余伪随机数发生器 `Random`。
  - `src/generator.ts`：`RoughGenerator` 调度器，合并默认配置、组合填充集与描边集、转换 `opsToPath` / `toPaths`。
  - `src/renderer.ts`：所有手绘抖动原语实现（`_line`、`_doubleLine`、`_curve`、`_curveWithOffset`、`_computeEllipsePoints`、`_arc`、`_bezierTo`、`svgPath`）。
  - `src/fillers/`：基于策略模式与 `RenderHelper` 依赖倒置的 6 种图案填充器（`filler.ts`、`hachure-filler.ts`、`hatch-filler.ts`、`zigzag-filler.ts`、`zigzag-line-filler.ts`、`dot-filler.ts`、`dashed-filler.ts`）与扫描线桥接（`scan-line-hachure.ts`）。
  - `src/canvas.ts` / `src/svg.ts`：分别向 `CanvasRenderingContext2D` 与 `SVGSVGElement` 输出的薄后端适配器。

## 核心实现源码级剖析（附文件路径与行号）

1. **后端无关的指令集 IR（`Drawable` / `OpSet`）与双后端适配（`src/core.ts#L69-L95`, `src/generator.ts#L52-L298`, `src/canvas.ts#L16-L90`, `src/svg.ts#L14-L77`）**：
   - **纯数据中间表示**：`RoughGenerator` 不碰任何 DOM 或 Canvas API，所有图元方法（`line`、`rectangle`、`ellipse`、`arc`、`curve`、`polygon`、`path`）均返回包含有序操作集的 `Drawable`（`core.ts#L84-L88`）。每个 `OpSet` 携带语义标签 `type: 'path' | 'fillPath' | 'fillSketch'` 以及扁平操作指令序列 `Op`（`move`、`bcurveTo`、`lineTo`，`#L69-L82`）。
   - **三种语义渲染分流**：
     - `'path'`：使用用户 `stroke` 与 `strokeWidth` 描边（支持 `strokeLineDash`）；
     - `'fillPath'`：实色填充区域，针对复合或自交区域（`curve`、`polygon`、`path`）在 Canvas 端自动切换 `'evenodd'` 填充规则（`canvas.ts#L39`），在 SVG 端为 `curve`/`polygon` 写入 `fill-rule="evenodd"`（`svg.ts#L43-L45`）；
     - `'fillSketch'`：将填充线当成细笔画（默认 `fillWeight = strokeWidth / 2`）且以 `o.fill` 作为描边色绘制（`generator.ts#L287-L298`, `canvas.ts#L51-L67`, `svg.ts#L60-L77`）。
   - **零 DOM 快速序列化**：调用方可直接用 `RoughGenerator.toPaths(drawable)` 拿到 `{ d, stroke, strokeWidth, fill }` 数组（`generator.ts#L253-L285`），或直接将 `opsToPath(opSet, fixedDecimals)`（`#L234-L251`）传给 React/Vue 虚拟 DOM 渲染 SVG `<path>`。

2. **确定性线性同余 PRNG 与多笔种子偏移（`src/math.ts#L1-L19`, `src/renderer.ts#L258-L280`）**：
   - `Random` 类实现 Park-Miller 31 位乘同余生成器：`((2 ** 31 - 1) & (this.seed = Math.imul(48271, this.seed))) / 2 ** 31`（`math.ts#L12-L18`）；当 `seed === 0`（默认）时退回非确定性的 `Math.random()`。
   - `_offset(min, max, ops, roughnessGain)` 与 `_offsetOpt(x, ops, roughnessGain)`（`renderer.ts#L274-L280`）统一将随机值乘以 `ops.roughness * roughnessGain`，使 `roughness = 0` 时所有几何偏移精确归零。
   - 在 `curve()` 中构建第二遍复描曲线时，通过 `cloneOptionsAlterSeed(o)` 清空 `randomizer` 缓存并令 `seed + 1`（`#L62, L68, L258-L265`），保证两条曲线相关却不重合；而在直线 `_doubleLine` 中两遍笔画顺序消费同一个 `Random` 实例，实现天然无重叠的二次下笔效果（`#L282-L290`）。

3. **双笔直线的弓形弯曲、长短自适应衰减与端点锁定算法（`src/renderer.ts#L282-L361`）**：
   - **默认双笔机制**：`rectangle`、`polygon`、`linearPath` 拆解为边段后逐一调用 `_doubleLine()`（`#L25-L54`）。除非显式关闭 `disableMultiStroke`（或填充线关闭 `disableMultiStrokeFill`），每条边均会调用两次 `_line()`（基础笔 `overlay = false` 与叠加笔 `overlay = true`，`#L282-L290`）。
   - **按线段长度自适应衰减与防爆边界**：
     - 长度 `< 200px` 时 `roughnessGain = 1`；长度 `> 500px` 压低至 `0.4`；在 `[200, 500]` 之间线性插值 `(-0.0016668) * length + 1.233334`（`#L295-L302`），防止长线段产生过于夸张的偏移。
     - 当线段极短以致 `(maxRandomnessOffset * 10)^2 > lengthSq` 时，强制将最大随机偏移 `offset` 收缩为 `length / 10`（`#L304-L307`），避免小尺寸图标被抖成一团乱线。
   - **法向弓形拱起（Bowing）与三次贝塞尔控制点生成**：
     - 随机选取分岔比例 `divergePoint = 0.2 + random(o) * 0.2`（在线段 `20%~40%` 处放置第一个控制点，`2 * divergePoint` 即 `40%~80%` 处放置第二个控制点，`#L309, L339-L342`）。
     - 沿线段垂直法向 `(y2 - y1, x1 - x2)` 计算基准弓形位移 `midDisp = bowing * maxRandomnessOffset * delta / 200` 并施加正负随机调制（`#L310-L313`）。
     - 基础笔在起终点与两控制点均注入全量随机抖动 `randomFull`（±`offset`）；叠加笔仅注入半量抖动 `randomHalf`（±`offset / 2`）（`#L315-L359`）。若开启 `preserveVertices: true`，则跳过起终点的位置扰动，仅扰动两个内部贝塞尔控制点（`#L322-L331, L343-L356`），保证多边形顶点严丝合缝却依然保留手绘弯弧。

4. **闭合椭圆过冲、样条拟合与 SVG Path 管线（`src/renderer.ts#L56-L192, L363-L533`, `src/generator.ts#L131-L232`）**：
   - **椭圆自适应采样与手绘过冲（Overlap）**：`generateEllipseParams()` 依据周长近似值 `psq` 动态拉高 `stepCount` 避免大椭圆多边形化，并以 `1 - curveFitting` 微调半轴长度制造微扁或微胖误差（`renderer.ts#L97-L107`）。`_computeEllipsePoints()` 在非零粗糙度下不仅随机偏移起始角 `radOffset`，还在绕行 `2π` 后特意追加 `overlap` 角度范围的 3 个渐缩收尾控制点（`0.98 * r`、`0.9 * r`、`#L454-L480`），完美复刻手画圆圈结尾略微重叠收笔的习惯！
   - **Catmull-Rom 张力样条 `_curve()`**：将点列先经 `_curveWithOffset()` 对起止点重复加倍并全员施加扰动（`#L363-L389`），再用张力系数 `s = 1 - curveTightness` 通过四点差分切线公式换算为连续三次贝塞尔段（`#L391-L410`）。
   - **SVG Path 解析与简化分流**：`svgPath()` 使用 `path-data-parser` 执行 `parsePath` → `absolutize` → `normalize`，将所有命令规整为 `M/L/C/Z`（`renderer.ts#L163-L192`），其中直线走 `_doubleLine`，贝塞尔曲线走双次加噪的 `_bezierTo()`（`#L510-L533`）。在 `RoughGenerator.path()` 中（`generator.ts#L191-L232`），同步调用 `pointsOnPath(d, 1, distance)` 采样离散多边形供填充器消费；若设置 `simplification < 1`，描边也会放弃原 `C` 曲线改用简化多边形 `linearPath` 重新绘制（`#L201-L225`）。

5. **扫描线排线桥接与 6 种策略化填充器（`src/fillers/scan-line-hachure.ts#L5-L19`, `src/fillers/filler.ts#L12-L51`, `src/fillers/*-filler.ts`）**：
   - **排线生成桥接 `polygonHachureLines()`**（`scan-line-hachure.ts#L5-L19`）：将角度规整为 `o.hachureAngle + 90`（默然 `-41° + 90° = 49°`），`gap` 默认为 `o.strokeWidth * 4` 并取整（`max(gap, 0.1)`）。当 `o.roughness >= 1` 时，有 30% 概率将 `skipOffset` 设为 `gap` 以随机跳过部分扫描行制造笔触疏密感，随后委托给外部包 `hachure-fill` 的 `hachureLines(polygonList, gap, angle, skipOffset)` 执行多边形旋转与 Active Edge Table 扫描求交（注意：`rough-stuff/rough` 本身仅包装参数与跳过概率，扫描线核心算法已抽离到独立包 `hachure-fill`）。
   - **6 种填充器通过策略模式 + `RenderHelper` 复用抖动笔画**：`filler.ts#L12-L51` 按需惰性实例化并缓存 6 种 `PatternFiller`，通过 `RenderHelper` 接口（`filler-interface.ts#L8-L13`）逆向注入 `renderer.ts` 中的 `doubleLineOps` 与 `ellipse`，彻底解耦几何计算与笔触样式：
     - `HachureFiller`（`hachure-filler.ts#L17-L29`）：每条扫描线直接转为 `doubleLineOps`；
     - `HatchFiller`（`hatch-filler.ts#L5-L13`）：复用父类，以 `hachureAngle` 与 `hachureAngle + 90` 叠绘两遍形成交叉排线；
     - `ZigZagFiller`（`zigzag-filler.ts#L6-L33`）：每条排线从起点 `p1` 沿角度偏出 `±0.5 * gap` 拆为两条斜接回 `p2` 的折线；
     - `ZigZagLineFiller`（`zigzag-line-filler.ts#L13-L48`）：按 `hachureGap + zigzagOffset` 稀疏排线后，沿每条线步进切分出等腰锯齿三角链；
     - `DashedFiller`（`dashed-filler.ts#L13-L43`）：按 `dashOffset` + `dashGap` 对排线居中切分短划；
     - `DotFiller`（`dot-filler.ts#L13-L49`）：强制 `hachureAngle: 0` 生成垂直扫描线，按 `gap` 等距布点加抖动并调用 `helper.ellipse` 画小圆点。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **IR 先行 + 后端零侵入**：`Generator → OpSet[] → Canvas / SVG / PathInfo` 的三段式架构让同一套手绘几何核心可以无缝嵌入 SVG 静态导出、React 组件或高速 Canvas 渲染循环，无需耦合宿主 DOM。
  - **手绘真实感来自“受控不完美”而非纯随机噪点**：通过按线段长度做 `roughnessGain` 阻尼、起止错位双笔（全抖+半抖）、以及椭圆首尾刻意超调闭合（`overlap`），用极低算力（每条边仅 1~2 个三次贝塞尔）高度还原人类速写质感。
  - **`preserveVertices` 精确接缝开关**：允许在拓扑连接处（如多边形角点或架构图连线）锁定端点同时保持线段内部手绘弯曲，兼顾工程图表严谨度与草图风格。
- **局限、隐含假设与潜在坑点**：
  - **非完全一致的 PRNG 覆盖盲区**：`scan-line-hachure.ts#L14` 的跳行判定在 `o.randomizer` 未初始化时回退 `Math.random()`，而 **`DotFiller`（`src/fillers/dot-filler.ts#L41-L42`）直接使用 `Math.random()` 计算圆点坐标抖动**——因此即使显式传入固定 `seed`，`fillStyle: 'dots'` 每次生成仍不具确定性！
  - **模块级全局单例填充器缓存**：`src/fillers/filler.ts#L10` 使用模块级静态字典 `fillers` 缓存 `PatternFiller` 实例并绑定首个传入的 `helper`（好在 `helper` 无状态），但在多上下文调试或自定义 `helper` 扩展时缺乏隔离。
  - **实色填充 `path` 的多子路径分支不一致与笔误**：`generator.ts#L197` 存在正则字符串笔误 `.replace('/(\s\s)/g', ' ')`（被写成单引号字面量而非正则，实际无效）；`generator.ts#L208-L216` 对单子路径 `path` 用 `svgPath(..., roughnessGain)` 合并轮廓，而对多子路径（如带孔洞图形）则退化为离散多边形 `solidFillPolygon`，可能丢失平滑 `C` 曲线精度；此外 `ZigZagLineFiller` 与 `DashedFiller` 使用 `Math.atan((p2[1]-p1[1])/(p2[0]-p1[0]))` 计算倾角（`zigzag-line-filler.ts#L32`, `dashed-filler.ts#L32`），垂直线时依赖 JS `Infinity` 传给 `Math.atan` 得 `π/2` 并假设 `p1[0] <= p2[0]`（若垂直线 `p1[0] === p2[0]` 且 `p1[1] > p2[1]`，则倾角符号翻转导致锯齿越界）。
  - **缺少内置动画插值支持**：`rough` 只负责静态帧几何生成，若直接逐帧重调 `seed=0` 会产生剧烈闪烁（line boil 失控）；做动画时必须固定 `seed` 或先将路径离散为点列插值，再每帧复用同一 `seed` 渲染。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  1. **直接抄用 `_line` 双笔贝塞尔抖动公式（仅约 65 行）**：在需要手绘线条的轻量项目（如手写批注、代码渲染科普视频里的黑板粉笔/钢笔图解、流程图节点边框）中，无需引入整个库或 4 个几何依赖，可直接移植 `src/renderer.ts#L282-L361` 的长度阻尼 + 20%~40% 法向弓形偏移 + `preserveVertices` 算法与 `src/math.ts#L5-L18` 的 31 位 LCG `Random`。
  2. **借鉴 `Generator → OpSet → 多后端` IR 模式**：图形/动画中间层只输出可序列化操作指令（`move`/`lineTo`/`bcurveTo`），便于同时驱动浏览器实时预览（Canvas/SVG）与离线无头渲染导出。
  3. **固定周期换种子实现可控“手绘沸腾（Line Boil）”**：在动画循环中将 `seed = baseSeed + Math.floor(t * boilFps)`（如 `boilFps = 6` 或 `8`），即可利用 `rough` 的确定性 `Random` 免费获得经典手绘动画每秒 6~8 帧换笔重描的“沸腾线”效果而不致于 60fps 乱抖。
- **关联 Pattern**：[agentic-video-and-3d-toolchain-matrix](../patterns/agentic-video-and-3d-toolchain-matrix.md) · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md)
