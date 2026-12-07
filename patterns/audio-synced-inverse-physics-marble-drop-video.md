---
title: "音频驱动逆向抛物线弹珠下落视频合成模式（Audio-Synced Inverse-Physics Marble Drop）"
date: 2026-11-30
tags:
  - pattern
  - marble-drop
  - inverse-physics
  - music-visualizer
  - audio-sync
  - threejs
  - webcodecs
  - code-rendered-video
summary: "以人声伴奏分离抽瞬态与恒定重力闭式逆向弹道求解取代试错刚体模拟，结合走廊净空防穿模、视口防遮挡排版、Three.js r187 纯函数与 本地 Metal WebCodecs 60fps 直出，高效合成音推纯曲与 ASMR 双模音乐弹珠短片。"
domain: "multimodal"
verdict: "逆向弹道求解与视口避障批量生成零穿模音乐弹珠片"
summary_en: "Solves inverse ballistic marble paths from audio onsets with anti-overlap layout and Three.js WebCodecs 60fps capture for music promo shorts."
visibility: "public"
---

# 音频驱动逆向抛物线弹珠下落视频合成模式（Audio-Synced Inverse-Physics Marble Drop）

> 基线：2026-11-30 对《晴天_小球坠落_v4.mp4》（`1080×1920@60fps`、`271.95s` / `16,317` 帧一镜到底）的逐帧 AV 取证、运动学反演与去痛复刻架构提炼。

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - **抖音音推（Audio Promo）纯曲视觉承载**：需要保留 100% 纯净原曲母带（零额外碰撞音效干扰歌曲识别与音推挂载），仅靠 `<= 20 ms`（约 `0.8–1.2` 帧 @ 60fps）的亚帧视觉碰撞触发人脑“麦格克式幻觉通感（McGurk-style Phantom Synesthesia）”，让观众“听见”弹珠敲出旋律。
  - **ASMR 解压 / 情绪向歌词可视化短片**：一镜到底连续下坠（`scdet = 0`、`freezedetect = 0`），用 3D 程序化语义弹板（花朵、书本、雨伞、太阳等）与交叉渐变色板实时外化歌词意象。
  - **低资产成本批量自动化生产**：不依赖重型 `.glb` 美术建模或逐镜 AI 视频抽卡，由「音频分轨瞬态 + LLM 语义分镜 JSON + 代码渲染」稳定直出高潮 Hook 短片（`35–45s`）或整曲长片。
- **什么时候不该用（过度设计信号）**：
  - 口播科普、IDE 代码演示或真人分镜短剧：优先走 code-rendered-ide-twin-and-expressive-explainer-voice 或 ai-short-drama-storyboard-and-veo-continuity。
  - 需要玩家实时按键干预物理碰撞的互动小游戏：改走实时物理引擎与输入缓冲架构（见 [game-feel-kinematics-and-mobile-combat-hud](game-feel-kinematics-and-mobile-combat-hud.md)），而非预解算的闭式轨道。
  - 试图将“272 秒零变焦纯平移”原封不动铺量投放小红书或抖音：极易遭遇完播衰退与平台同质化违规/限流，必须叠加高潮切片、动态 FOV 变焦与定制材质皮肤。

## 问题本质

- **前向刚体物理模拟（Forward Rigid-Body Simulation）的结构性失效**：
  - 真实流行乐（以周杰伦《晴天》`68.5 BPM` 为例）在前奏呈现规整的八分音符网格（`0.417–0.450s`），进入主歌与副歌后则紧跟不规则的人声字头切分（`0.23–0.72s`）。若靠正向物理引擎（逐帧积分 `pos += vel * dt` + 恢复系数 $e$）去“凑”拍点，任意单次微调都会引发后续几十屏下坠轨迹的级联雪崩漂移，且跨帧积分天然破坏 [deterministic-code-film-contract](deterministic-code-film-contract.md) 的 `renderAt(t)` 冷跳转一致性。
  - 实测母本之所以能在累计下坠 `85,549 px`（`44.56` 个 `1920px` 屏高）、横跨 `13.53` 个屏宽（`[-12,984, +1,632] px`）且零左右硬边框反弹的前提下，保持前奏 `20.1 ms`、主歌 `16.7 ms`、副歌 `13.0 ms`（最优达 `-4/-5 ms`）的亚帧同步精度，靠的是**单一恒定重力场（$g \approx 4150\text{ px/s}^2 \approx 2.16$ 屏高/s²）下的逆向弹道反推（Inverse Ballistic Placement）**。
- **因果倒置的闭式求解思路**：
  - **锁定结果反推条件**：先由音轨分离获得零漂移的撞击时刻序列 $\{t_i\}$ 与舒适的视觉路径落点 $\{(x_i, y_i)\}$，再用解析抛物线方程反向唯一确定撞击前入射速度 $\vec{v}_i^-$、撞击后出射速度 $\vec{v}_i^+$ 以及弹板朝向法线 $\hat{n}_i$。设计期撞击时差为严格 `0 ms`（仅受 60fps 帧量化 `±8.3 ms` 约束），且任意时刻 $t$ 均可 $O(1)$ 纯函数求值，彻底支持多进程冷跳与重排捕获。
- **三维与排版层的隐蔽破绽**：
  - 即使物理层精确卡点，母本仍暴露出 6 项实测缺陷（世界歌词右缘裁字、歌词与 3D 弹板/轨迹叠压、随机贴纸压进前景弹板背面、片尾残余歌词与风筝挤占裁切、272s 零变焦疲劳、`-10.9 LUFS / -0.0 dBFS` 二压削波风险）。本模式将这些缺陷转化为求解期的硬约束。

## 标准解法与最小实现骨架

### 1. 六阶段闭环管线架构

```mermaid
flowchart LR
  S1["1. Demucs / MDX 分轨抽瞬态<br/>分离 vocals/drums/other 生成 onset_t[]"] --> S2["2. LLM 语义分镜生成<br/>输出 segments[] 映射 3D 基元/色板/贴纸"]
  S2 --> S3["3. 闭式逆向弹道求解器<br/>恒定重力 g 反推速度法线 + 走廊净空扫描"]
  S3 --> S4["4. 防遮挡排版求解器<br/>歌词 clamp 钳位 + 轨迹禁区 + 泊松盘贴纸"]
  S4 --> S5["5. Three.js r187 renderAt(t)<br/>本地 Metal WebCodecs 60fps + 4 大升级"]
  S5 --> S6["6. 双模音频母带与 QA 门禁<br/>音推纯曲 / ASMR 拟音 @ -14 LUFS + freezedetect"]
```

1. **阶段 1 · Demucs / MDX 分轨与 `< 5 ms` 瞬态主时钟**：
   - 将原曲拆分为 `vocals`、`drums`、`other`（参照 [video-reverse-engineering-and-videomd-layered-context](video-reverse-engineering-and-videomd-layered-context.md) 预分离规范），消除伴奏混响对人声起音的干扰。
   - 按曲式结构在「器乐音符网格（前奏/间奏）」与「人声字头瞬态（主歌/副歌）」间切换提取 `onset_t[]`，相邻撞击间隔受物理可观性钳位（建议 `[0.18s, 1.15s]`，对应原片 `0.23–0.72s` 舒适区间；过密音符自动归并为主拍）。
2. **阶段 2 · LLM 语义分镜配置（`storyboard.json`）**：
   - 将 LRC 歌词时间戳与 `onset_t[]` 对齐，输出声明式 `segments[]`：定义各乐句绑定的程序化 3D 弹板基元（如原片 13 类：曲轨闸门、木琴键、鼓垫、黄色小花、书本、8 面雨伞、云朵、爱心、扬声器锥盆、微笑太阳、五角星、陶瓷收尾碗等）、背景 6 组平滑交叉渐变 HEX 色板（如 `#E9E4D6` → `#DFEDE1` → `#CBD4DD` → `#ECDDD8` → `#ECE2CA` → `#DDE8ED`）、对应粒子特效及无碰撞模切贴纸池。
3. **阶段 3 · 闭式逆向弹道求解与防穿模净空校验**：
   - 在 $y$ 轴向下为正的屏幕像素坐标系（1080×1920，恒定重力 $g = 4150\text{ px/s}^2$）中，给定任意相邻航点 $(x_{i-1}, y_{i-1}, t_{i-1}) \to (x_i, y_i, t_i) \to (x_{i+1}, y_{i+1}, t_{i+1})$，令 $\Delta t_{prev} = t_i - t_{i-1}$、$\Delta t_{next} = t_{i+1} - t_i$：
     - 撞击前入射速度：$$v_{x,i}^- = \frac{x_i - x_{i-1}}{\Delta t_{prev}}, \quad v_{y,i}^- = \frac{y_i - y_{i-1}}{\Delta t_{prev}} + \frac{1}{2} g \Delta t_{prev}$$
     - 撞击后出射速度：$$v_{x,i}^+ = \frac{x_{i+1} - x_i}{\Delta t_{next}}, \quad v_{y,i}^+ = \frac{y_{i+1} - y_i}{\Delta t_{next}} - \frac{1}{2} g \Delta t_{next}$$
     - 弹板法线朝向：$$\hat{n}_i = \operatorname{norm}(\vec{v}_i^+ - \vec{v}_i^-)$$
   - 若为纯被动弹性弹板（无额外冲量），需额外满足 $(\vec{v}_i^+ \cdot \hat{n}_i) = -e (\vec{v}_i^- \cdot \hat{n}_i)$ 与切向连续约束；若采用语义弹板受击微弹冲量补偿（如鼓垫/木琴键受击回弹），以 $\hat{n}_i$ 对齐弹板视觉倾斜角并保证入射角条件 $\vec{v}_i^- \cdot \hat{n}_i < 0$（禁止弹珠从弹板背面穿出）。
   - **轨迹走廊净空扫描（Anti-Tunneling & Corridor Clearance）**：按 $\delta\tau = 1/240\text{ s}$ 加密采样每段抛物线包络，检查弹珠半径 $r$（原片 `r ≈ 38 px`，直径占屏宽 `~7%`）与非目标弹板包围盒的最小距离必须 `>= r + safetyMargin`（如 `16 px`），一旦发生提前擦碰则自动横向外推非目标弹板或重排之字形转向角。
4. **阶段 4 · 防遮挡排版与空间排斥求解器（Anti-Overlap Layout Solver）**：
   - **视口横坐标硬钳位**：计算手写体歌词包围盒真实像素宽 `w`，强制水平锚点满足 `x in [120 + w/2, 960 - w/2]`（1080 屏宽左右各留 `120 px` 安全区），根绝 `02:45.0`/`04:15.0` 右缘裁字。
   - **弹道走廊高优禁区**：将每段抛物线扫掠走廊（半径 `r + 48 px`）及全部 3D 弹板投影框写入空间占用网格，歌词仅允许落位在走廊两侧净空区，根绝 `01:32.0`/`04:24.0` 歌词压板压轨。
   - **泊松盘（Poisson-disk）墙面贴纸采样**：全部确定性随机统一使用 **`mulberry32(seed)`**（严禁原生 `Math.random()`），结合泊松盘最小间距与弹板/歌词矩形排斥，根绝 `00:07.5`/`04:05.0` 贴纸与弹板重叠。
   - **终局清场协议**：在进入陶瓷收尾碗指数减速段前 `1.5s`，强制淡出前句残留歌词，居中锁定片尾标题并校验左右装饰物完整位于 `[120, 960]` 视口内。
5. **阶段 5 · Three.js r187 纯函数 `renderAt(t)` + 页内 WebCodecs 60fps 捕获 + 四项抗同质化升级**：
   - **三层 Z 轴空间与真实 3D 自转**：墙面贴纸与世界歌词层（`z ≈ 0.02–0.05`）← 带细暗色安装销钉（mounting pins）的 3D 程序化语义弹板层（`z ≈ 1.0–1.5`，单左上方向光 + PCF 软阴影）← 碰撞瞬态粒子层；蓝白旋涡玻璃弹珠按各段角速度 $\vec{\omega}_k$ 闭式积分旋转（不可静态贴图平移）。
   - **相机黄金区锁定**：垂直跟随将弹珠稳锁于竖屏 **`44%–52%` 屏幕高度**（避开抖音/视频号底部文案与交互栏遮挡），以指数平滑消除高速跳变，同时保留 `window.__hook = { restart, step, ready }` 与 `renderAt(t)` 契约，在 无头 `Google Chrome Beta`（`--use-angle=metal`）跑通页内 WebCodecs 60fps 硬编直出（详参 [papercraft-threejs-diorama-film-and-webcodecs-capture](papercraft-threejs-diorama-film-and-webcodecs-capture.md)）。
   - **4 项反同质化升级**：① **拍点同步 FOV 呼吸/景别微推拉**（副歌推进、间奏拉远，打破 272s 单一平视疲劳）；② **副歌双弹珠分裂与合流协奏**（和声段一分为二分别击打主旋律与低音部弹板，尾声汇入同一陶瓷碗）；③ **抖音音推 `35–45s` 高潮 Hook 极速切片**（直切前奏进歌或副歌高潮保前 3 秒留存）；④ **「传统国风 / 手工铜版凹印」材质皮肤一键切换**（铜版线刻、宣纸纤维底纹与云纹/回纹取代通用粉彩，避开小红书模板雷同判定）。
6. **阶段 6 · 双模音频母带与自动化 QA 门禁**：
   - **模式 A（音推纯曲版）**：零撞击音效，依靠亚帧碰撞触发麦格克通感；**模式 B（ASMR 解压版）**：在 `onset_t[i]`（或遵循 `+1 帧` 视觉确认偏移 `impact_t + 1/60`）叠入种子选型的轻木/陶瓷敲击拟音。
   - 两版均通过 `ffmpeg` 两遍线性 `loudnorm`（显式附加 `-ar 48000` 防止 LRA 超限回退 `192 kHz` 动态限幅）规范化至 **`-14.0 LUFS`（音推纯曲峰值 `<= -1.5 dBTP`，ASMR 版 `<= -2.0 dBTP`）**，并在封装 AAC MP4 后按 automated-motion-and-loudness-qa 跑全量 `freezedetect`（含 EOF 闭合）、`scdet` 与 POST-AAC `ebur128` 门禁。

### 2. 最小骨架示例（闭式逆向求解 + 净空避障 + 确定性 `renderAt(t)`）

```javascript
// inverse-marble-engine.mjs —— 无状态闭式弹道求解、防遮挡排版与 renderAt(t) 契约
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// 1) 闭式逆向抛物线求解（屏幕像素坐标：y 向下为正，g ≈ 4150 px/s²）
export function solveInverseBallistics(waypoints, g = 4150) {
  const arcs = [];
  for (let i = 0; i < waypoints.length - 1; i++) {
    const a = waypoints[i], b = waypoints[i + 1];
    const dt = b.t - a.t;
    if (dt <= 0) throw new Error(`Non-monotonic onset at index ${i}`);
    const vx = (b.x - a.x) / dt;
    const vy0 = (b.y - a.y) / dt - 0.5 * g * dt;
    const vy1 = vy0 + g * dt;
    arcs.push({ t0: a.t, t1: b.t, dt, x0: a.x, y0: a.y, vx, vy0, vy1, g });
  }
  const bumpers = [];
  for (let i = 1; i < waypoints.length - 1; i++) {
    const prev = arcs[i - 1], next = arcs[i];
    const dvx = next.vx - prev.vx, dvy = next.vy0 - prev.vy1;
    const len = Math.hypot(dvx, dvy) || 1;
    const nx = dvx / len, ny = dvy / len;
    if (prev.vx * nx + prev.vy1 * ny >= 0) {
      throw new Error(`Backface tunneling risk at bumper ${i}`);
    }
    bumpers.push({ x: waypoints[i].x, y: waypoints[i].y, t: waypoints[i].t, nx, ny });
  }
  return { arcs, bumpers };
}

// 2) 全弧段走廊净空扫描（防止飞行中途误撞非目标弹板）
export function verifyCorridorClearance(arcs, bumpers, radius = 38, margin = 16) {
  const minDist = radius + margin;
  for (let i = 0; i < arcs.length; i++) {
    const arc = arcs[i];
    const steps = Math.max(8, Math.ceil(arc.dt * 240));
    for (let s = 1; s < steps; s++) {
      const tau = (arc.dt * s) / steps;
      const mx = arc.x0 + arc.vx * tau;
      const my = arc.y0 + arc.vy0 * tau + 0.5 * arc.g * tau * tau;
      for (let j = 0; j < bumpers.length; j++) {
        if (j === i - 1 || j === i) continue; // 仅跳过本段起止目标弹板
        const b = bumpers[j];
        if (Math.hypot(mx - b.x, my - b.y) < minDist + (b.halfW ?? 44)) {
          return { ok: false, arcIndex: i, collidedBumper: j, mx, my };
        }
      }
    }
  }
  return { ok: true };
}

// 3) 防遮挡排版（视口安全钳位 + 走廊避让 + Mulberry32 泊松盘贴纸）
export function placeLyricSafely(idealX, y, textW, blockedBoxes, screenW = 1080, pad = 120) {
  const half = textW / 2;
  const clampedX = Math.max(pad + half, Math.min(screenW - pad - half, idealX));
  const collides = (cx) => blockedBoxes.some((b) =>
    Math.abs(cx - b.cx) < half + b.hw + 24 && Math.abs(y - b.cy) < 36 + b.hh
  );
  if (!collides(clampedX)) return { x: clampedX, y };
  for (const offset of [-180, 180, -280, 280]) {
    const cand = Math.max(pad + half, Math.min(screenW - pad - half, clampedX + offset));
    if (!collides(cand)) return { x: cand, y };
  }
  return { x: clampedX, y: y - 96 }; // 纵向让行避开弹板走廊
}

// 4) 纯函数状态求值（保证 seek(300) 与连续步进逐像素等价）
export function evalMarbleAt(arcs, t) {
  const raw = arcs.findIndex((a) => t <= a.t1);
  const i = raw < 0 ? arcs.length - 1 : raw;
  const a = arcs[i];
  const tau = Math.max(0, Math.min(a.dt, t - a.t0));
  return {
    x: a.x0 + a.vx * tau,
    y: a.y0 + a.vy0 * tau + 0.5 * a.g * tau * tau,
    spinAngle: (i * 1.73 + tau * (Math.hypot(a.vx, a.vy0) / 38)),
  };
}

// 5) 浏览器确定性渲染与 WebCodecs 固定时钟契约
// window.__hook = { ready: true, restart: () => renderAt(0), step: (sec) => renderAt(sec) };
```

## 反模式与常见踩坑

- **手写世界坐标歌词不做视口钳位**：直接按弹板旁偏移放字，必现原片 `02:45.0`（「消失的下雨[天]」）与 `04:15.0`（「等到放晴[的那天]/也许我会比[较好一点]」）右侧字形硬截断，必须在求解器内对所有歌词中心横坐标强执行 `[120 + w/2, 960 - w/2]` 钳位。
- **忽视抛物线走廊与 3D 弹板碰撞盒重叠**：歌词随意落位会像原片 `01:32.0`、`04:24.0` 一样压盖雨伞/太阳与弹珠飞行路线；必须将 `240 Hz` 离散采样扫掠出的轨迹走廊标记为高优排版禁区。
- **用无种子 `Math.random()` 撒墙面贴纸**：不仅导致并发渲染 Worker 贴纸闪烁错位，还会重演原片 `00:07.5` 木琴遮挡 iPod/黑胶/键盘与 `04:05.0` 雨伞压切雨窗的问题；必须改用 `mulberry32(seed)` + 泊松盘采样排斥全部弹板与歌词区。
- **片尾终局未做歌词提前清场**：进入陶瓷碗收尾停泊段时若不提前淡出前句歌词并重置两侧贴纸安全区，就会重现原片 `04:29.5–04:31.0` 左上角残留旧词、右上角标题拥挤、左侧风筝半截出画的杂乱终幕。
- **272 秒零变焦平铺直叙与盲目批量铺小红书**：原片作者实测证实纯平动长片在抖音涨粉明显放缓，而高度同质化的批量模板在小红书更会触发“基本篇篇提示违规/同质化限流”。必须启用 `35–45s` 高潮 Hook 切片、拍点 FOV 呼吸、双珠分合与铜版/国风皮肤差异化；同时面向**抖音音推**商业变现时，必须走官方授权曲库与干净原曲挂载合规通道，严禁私自篡改版权音频或用强撞击音效污染音推识别轨。
- **`-10.9 LUFS / -0.0 dBFS` 过热母带直出与未闭环质检**：峰顶紧贴 `0 dBFS` 在社交平台 AAC 二压下极易爆发采样间峰值削波失真；生产必须锁定两遍线性 `loudnorm`（显式 `-ar 48000`）至 `-14.0 LUFS / <= -1.5 dBTP`（ASMR 版 `<= -2.0 dBTP`），并经 `freezedetect` EOF 闭合与 POST-AAC `ebur128` 实测放行。
- **依赖跨帧积分 `pos += vel * dt` 做物理动画**：多 Tab / WebCodecs 分片渲染或 `seek(t)` 跳帧审核时会产生弹珠脱轨穿模，全片物理与自转必须写成无状态闭式 `renderAt(t)`。

## 源码锚点与参考

- 源码实例：无独立开源仓（本轮分流 `github_repos = 0`，物理参数与管线契约源自原片 `晴天_小球坠落_v4.mp4` 逐帧取证与工程重构）
- 相关模式：[deterministic-code-film-contract](deterministic-code-film-contract.md)（`renderAt(t)` 纯时间函数、`Mulberry32` 与 `+1` 帧音画确认律） · [papercraft-threejs-diorama-film-and-webcodecs-capture](papercraft-threejs-diorama-film-and-webcodecs-capture.md)（Three.js r187 + 无头 Chrome Beta `--use-angle=metal` 页内 WebCodecs 硬编与帧 0 色块校准） · automated-motion-and-loudness-qa（`freezedetect` EOF 闭合、`-ar 48000` 两遍线性 `-14 LUFS` 与 POST-AAC 真峰值门禁） · [video-reverse-engineering-and-videomd-layered-context](video-reverse-engineering-and-videomd-layered-context.md)（音轨预分离与参考视频运动学取证方法论）
