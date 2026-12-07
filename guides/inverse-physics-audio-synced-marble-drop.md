---
title: "音频驱动逆向抛物线弹珠合成：干轨瞬态锁拍、闭式反推、法线定板与 240Hz 走廊净空"
date: 2026-12-07
tags:
  - guide
  - inverse-physics
  - marble-drop
  - audio-sync
  - webcodecs
  - procedural-animation
summary: "用因果倒置的恒定重力闭式求解替代易雪崩的正向刚体模拟：先通过三轨分离锁定毫秒级音符瞬态，再用解析抛物线反推初速度与速度差法线自动定弹板倾角，配合 240Hz 走廊净空扫描根绝帧间穿模，经纯函数 renderAt(t) 与 WebCodecs 直出零漂移音频同步弹珠动画。"
domain: "multimodal"
visibility: "public"
---

# 音频驱动逆向抛物线弹珠合成：干轨瞬态锁拍、闭式反推、法线定板与 240Hz 走廊净空

> **关联模式与源码审计**：[audio-synced-inverse-physics-marble-drop-video](../patterns/audio-synced-inverse-physics-marble-drop-video.md) · [deterministic-code-film-contract](../patterns/deterministic-code-film-contract.md) · [`kwatcharasupat/bandit-v2`](../repos/kwatcharasupat__bandit-v2.md) · [`mrdoob/three.js`](../repos/mrdoob__three.js.md) · [`FFmpeg/FFmpeg`](../repos/FFmpeg__FFmpeg.md)

## 1. 为什么正向物理模拟在音乐踩点场景必然崩盘？

使用常规刚体物理引擎（前向欧拉 / Verlet 逐帧积分 `pos += vel * dt` + 恢复系数 $e$）去让弹珠精准踩中真实音乐节拍，会面临三个不可调和的结构性死穴：

1. **初始误差的指数级雪崩**：发射角度或浮点舍入哪怕偏差 `+0.01°`，经过 2–3 次碰撞就会偏移数十像素，后续弹跳彻底错拍偏航；
2. **拍点非等距分布**：真实乐句包含附点、切分与加速琶音，每次微调前一块弹板都会引发整条后续轨迹级联崩溃；
3. **破坏确定性寻帧（`renderAt(t)`）**：依赖跨帧累加状态的模拟无法在并行渲染或任意时间戳冷跳时保持字节级一致。

---

## 2. 四步「因果倒置」闭式求解管线

### Step 1 · 干轨分离与 `< 5 ms` 瞬态主时钟
对复杂混音先做三轨分离（[`kwatcharasupat/bandit-v2`](../repos/kwatcharasupat__bandit-v2.md) 或 MDX/Demucs），剔除混响与底噪干扰，提取精确到毫秒的音符撞击时刻序列 $\{t_0, t_1, \dots, t_n\}$，作为整部作品的唯一时间真源（Single Source of Truth）。

### Step 2 · 恒定重力闭式反推抛物线（设计误差严格 `0.000s`）
先在屏幕上钉死每拍落点 $(x_i, y_i)$ 与目标时刻 $t_i$，给定恒定重力加速度 $g$（屏幕 $y$ 轴向下为正）与相邻时间间隔 $\Delta t = t_{i+1} - t_i$，唯一闭式解析解直接给出起跳速度：

$$v_x = \frac{x_{i+1} - x_i}{\Delta t}, \qquad v_{y0} = \frac{y_{i+1} - y_i}{\Delta t} - \frac{1}{2} g \Delta t$$

任意时刻 $t \in [t_i, t_{i+1}]$ 只需令 $\tau = t - t_i$，即可 $O(1)$ 纯函数求值：

$$x(t) = x_i + v_x \tau, \qquad y(t) = y_i + v_{y0} \tau + \frac{1}{2} g \tau^2$$

### Step 3 · 入射/出射速度相减自动锁定弹板倾角
无需手工摆放任何一块弹板。在每个撞击点 $i$，由上一段末速度 $\vec{v}_i^- = (v_{x,i-1}, v_{y0,i-1} + g \Delta t_{i-1})$ 与下一段初速度 $\vec{v}_i^+ = (v_{x,i}, v_{y0,i})$ 直接求出角平分线法线：

$$\hat{n}_i = \operatorname{norm}(\vec{v}_i^+ - \vec{v}_i^-)$$

同时强制校验入射条件 $\vec{v}_i^- \cdot \hat{n}_i < 0$（确保弹珠永远从弹板正面弹起、绝不背面穿透），切线倾角即为 $\theta_i = \operatorname{atan2}(n_y, n_x) + \frac{\pi}{2}$。

### Step 4 · `240Hz` 加密轨迹走廊扫描根绝帧间穿模
在 `30fps` 或 `60fps` 粗步长下，高速弹珠容易在前一帧位于弹板上方、后一帧直接落到板后造成帧间穿模（Tunneling）。求解期必须按 $\delta\tau = 1/240\text{ s}$ 对每条抛物线进行密集采样，检查全走廊与所有非目标弹板的最小距离满足 `dist >= r + halfW + 16px`，若发生擦碰则自动沿法向或横向外推挡路弹板，保证百珠并发零穿模。

---

## 3. 最小纯函数参考实现（JavaScript / Canvas2D / Three.js 通用）

```javascript
export function solveInverseBallistics(waypoints, g = 3400) {
  const arcs = [];
  for (let i = 0; i < waypoints.length - 1; i++) {
    const a = waypoints[i], b = waypoints[i + 1];
    const dt = Math.max(0.05, b.t - a.t);
    const vx = (b.x - a.x) / dt;
    const vy0 = (b.y - a.y) / dt - 0.5 * g * dt;
    arcs.push({ t0: a.t, t1: b.t, dt, x0: a.x, y0: a.y, vx, vy0, vy1: vy0 + g * dt, g });
  }
  const bumpers = [];
  for (let i = 1; i < waypoints.length - 1; i++) {
    const prev = arcs[i - 1], next = arcs[i];
    const dvx = next.vx - prev.vx;
    const dvy = next.vy0 - prev.vy1;
    const len = Math.hypot(dvx, dvy) || 1;
    let nx = dvx / len, ny = dvy / len;
    if (prev.vx * nx + prev.vy1 * ny > 0) { nx = -nx; ny = -ny; }
    bumpers.push({ x: waypoints[i].x, y: waypoints[i].y, t: waypoints[i].t, nx, ny, angle: Math.atan2(ny, nx) + Math.PI / 2 });
  }
  return { arcs, bumpers };
}
```

---

## 4. 音频母带与确定性渲染落地清单

- **单源音画时钟**：同一份 `score.json` 同时驱动离线 48kHz 真实乐器采样与前端 `renderAt(t)`，彻底消灭视听累积漂移；
- **固定时钟 WebCodecs 渲染**：以无状态 `renderAt(t)` + `mulberry32(seed)` 驱动浏览器页内硬编直出，支持任意冷跳复现；
- **两遍线性响度门禁**：封装 AAC MP4 前经 [`FFmpeg/FFmpeg`](../repos/FFmpeg__FFmpeg.md) 两遍线性 `loudnorm`（显式 `-ar 48000`）规范至 `-14.0 LUFS / <= -1.9 dBTP`，并通过 `freezedetect` 与 POST-AAC `ebur128` 实测放行。
