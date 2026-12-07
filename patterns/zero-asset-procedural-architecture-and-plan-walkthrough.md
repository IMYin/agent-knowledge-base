---
title: "零资产程序化建筑重建、多镜头着色器与平面图双向漫游管线（Zero-Asset Procedural Architecture, Multi-Lens Shaders & Plan Walkthrough）"
date: 2026-11-27
tags:
  - pattern
  - procedural-architecture
  - webgl2
  - threejs
  - glsl-shaders
  - antigravity-swarm
  - web-audio
  - aeo-seo
  - isometric-canvas
sources:
  - "../repos/drashyakuruwa__Google-I-O-2026-Journey.md"
  - "../repos/mrdoob__three.js.md"
summary: "面向强模数现代主义建筑与多 Agent /swarm 并发构建的零 .glb/.mp3 WebGL2 工程管线：涵盖交错模数轴网与角色材质注册表解耦、CPU Sobel/AO 派生与 4-Pass Alpha 边缘膨胀、素模擦除/银盐文献/1:100 移轴沙盘三镜头管线、历史图纸 2D↔3D 仿射配准漫游，以及零文件空间 Web Audio 与静态 canvas 四层 AEO/SEO。"
domain: "frontend"
verdict: "模数轴网解耦、三镜头着色器与平面图双向配准的零资产漫游"
summary_en: "Zero-.glb/.mp3 WebGL2 pipeline for modular buildings: role-material registries, 3 lens shaders, 2D-3D affine alignment, and static-canvas AEO."
visibility: "public"
---

# 零资产程序化建筑重建、多镜头着色器与平面图双向漫游管线（Zero-Asset Procedural Architecture, Multi-Lens Shaders & Plan Walkthrough）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要用多 Agent `/swarm` 并发团队基于历史建筑平面图、立剖面图与实景照片，在浏览器内从零重建**双层可步行室内外建筑数字双胞胎**，且要求**零 `.glb` 网格、零外部贴图、零 `.mp3` 音频**以确保跨 Agent 合并无冲突、体积可控与离线确定性复现。
  - 交互展陈需要围绕同一套三维几何在多种叙事视效之间瞬时切换（如真实日光 `Golden Hour` + 白模拆解对比、历史银盐胶片文献态、`1:100` 物理建筑沙盘移轴微缩态），并与历史扫描平面图形成实时雷达定位及点击传送联动。
  - 纯 `<canvas>` WebGL / 2D Canvas 应用需要兼顾空间声场在场感与搜索引擎/大模型可索引性（AEO/SEO）。
- **什么时候不该用（过度设计信号）**：
  - 主角是自由曲面雕塑、写实生物角色或硬表面异形道具（应走 [game-ready-3d-character-and-prop-pipeline](game-ready-3d-character-and-prop-pipeline.md) 的多视图 AI 裸模 + Blender 减面烘焙）。
  - 目标是数万栋城市体块与无人机/车流宏大叙事（应走 procedural-world-and-camera-rig-pipeline 的 OSM 单四边形视差 + AI 地标混合管线）。
  - 仅需开放词汇、免 3D 代码的 2.5D 等距贴纸拼贴或概念草图玩具（可降维采用文末对照的 2D 等距精灵模式）。

## 问题本质

- **二进制资产并发锁死与客户端算力转移**：`.glb` 网格、外部 PBR 贴图与 `.mp3` 音轨在多 Agent `/swarm` 并行协作下会产生不可合并的二进制冲突与坐标系漂移；将一切拆解为纯代码生成即可让结构、内饰、着色器、平面图雷达与声学模块独立并行，但代价是将贴图与混响缓冲生成转移到客户端首屏启动期，以及纯 `<canvas>` 对爬虫和读屏器呈现完全不透明的黑盒。
- **本模式通过四套确定性契约解决上述矛盾**：**Swarm 模数轴网与材质注册表空间分片**、**CPU 确定性 PBR 派生与三镜头 GLSL 后处理链**、**历史图纸 2D↔3D 仿射配准漫游与坐标明信片**、以及**零文件空间 Web Audio + 静态四层 AEO/SEO**。

## 标准解法与最小实现骨架

### 1. Swarm 模数轴网空间分片契约与三维生成范式选型

1. **交错模数轴网、统一高程栈与声明式 Bay 拓扑表**（拆解自 `index-DKgz7SDf.js` `L25–L569`, `L4795–L5350`, `L12046–L12067`）：
   - **单一空间真值契约**：在派生 `/swarm` 子任务之前，先锁定全局平面轴网（如 `13×10` 跨、跨距 `Je = 7.5 m`、原点 `(ss = 7, is = 4)` 对齐中央 `15 m × 15 m` 镜池、十字砖柱臂宽 `cn = 1.35 m`、净跨 `Va = 6.15 m`、砖墙厚 `Nt = 0.34 m`）以及全局垂向标高字典（池底 `-0.75 m` → 水面 `-0.15 m` → 自然地坪 `0.00 m` → 草坪 `+0.35 m` → 首层完成面 `se = +0.45 m` → 首层井字梁底 `ia = +3.05 m` / 楼板 `+3.60 m` → 二层完成面 `Wt = +3.85 m` → 礼堂薄壳起拱 `+3.75 m` / 拱冠 `Fs = +4.55 m` → 首层柱顶 `+4.65 m` → 二层井字梁底 `+6.45 m` → 屋顶 `+7.25 m..+8.05 m`）。
   - **跨层无碰撞并行边界**：首层 `_o` 与二层 `Fo` 仅通过单元格索引 `(col, row)` 注册四边枚举（`"open" | "brick" | "louver" | "door" | "relief" | "grille" | "hall-doors" | "kg-gate" | "parapet"`）、`ceiling`、`floorType`、`acousticSurface` 与 `isIndoors`——结构组生成 `InstancedMesh` 十字柱网（遍历 `14×11` 交点并跳过 `(7,4)` 镜池与 `(10,5)` `15×15 m` 无柱双二次曲率薄壳礼堂）及 `3×3` 井字梁，室内组/庭院组/声学组/碰撞组只需消费同一拓扑表即可零穿模拼接；同时彻底避免 [`drashyakuruwa/Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md) 中 `160` 栋建筑各自新建嵌套 `meshStandardMaterial`/`boxGeometry` 引发的高 Draw Call 瓶颈（`src/components/scene/Block.tsx#L71-L185`）。
   - **角色化材质交换注册表 `El.register`**：所有网格创建时不写死孤立材质副本，而是向中央注册表登记 `(mesh, role, overrides)`，从而支撑 `Golden Hour`（真实 PBR）、`Clay Wipe`（`clayDefault`/`clayWarm`/`clayDark`）与 `1:100` 沙盘（`modelBasswood`/`modelWalnut`/`modelPaperWhite`/`modelBrassWire`/`modelWaterAcrylic`）的三态 O(1) 热切换。
   - **主线程帧切片加载**：由于启动期需生成 ~50 张程序化贴图与卷积脉冲，装配器 `Qc()` 必须在每个重阶段间执行 `await requestAnimationFrame`（`Jo()`）让出渲染帧以防假死。

```typescript
// Swarm 共享空间基准与材质注册表最小骨架（提炼自 index-DKgz7SDf.js 与 Google-I-O-2026-Journey）
export const GRID = { cols: 13, rows: 10, pitch: 7.5, originCol: 7, originRow: 4, pierArm: 1.35, wallThick: 0.34 } as const;
export const DATUM = {
  poolBed: -0.75, water: -0.15, site: 0.0, lawn: 0.35,
  gfFloor: 0.45, gfCofferSoffit: 3.05, ffSlabTop: 3.6,
  hallSpring: 3.75, ffFloor: 3.85, hallCrown: 4.55,
  gfPierTop: 4.65, ffCofferSoffit: 6.45, roof: 7.25, copingTop: 8.05,
} as const;

export const gridCornerToWorld = (col: number, row: number): [number, number] => [
  (col - GRID.originCol) * GRID.pitch,
  (row - GRID.originRow) * GRID.pitch,
];

export type EdgeKind = "open" | "brick" | "louver" | "door" | "relief" | "grille" | "hall-doors" | "kg-gate" | "parapet";
export interface BaySpec {
  col: number; row: number; floor: 0 | 1;
  edges: Record<"n" | "s" | "e" | "w", EdgeKind>;
  floorType: "kota" | "concrete" | "paved" | "lawn";
  acousticSurface: "kota" | "concrete" | "paved" | "lawn";
  isIndoors: boolean;
}

export class MaterialSwapRegistry {
  private entries: Array<{ mesh: THREE.Object3D; role: string; photoreal: THREE.Material }> = [];
  register(mesh: THREE.Object3D & { material: THREE.Material }, role: string) {
    this.entries.push({ mesh, role, photoreal: mesh.material });
  }
  applyMode(mode: "photoreal" | "clay" | "scale-model", palette: Record<string, THREE.Material>) {
    for (const item of this.entries) {
      const target = mode === "photoreal" ? item.photoreal : (palette[`${mode}:${item.role}`] ?? item.photoreal);
      (item.mesh as THREE.Mesh).material = target;
    }
  }
}
```

2. **三大网页三维/伪三维建造范式选型对照**：

| 选型维度 | 纯代码解析式建筑重建（Loyola Hall） | OSM + AI 地标混合管线（Manhattan） | 2.5D AI 等距精灵沙盒（`Remix-of-Banana-World@15dce9a`） |
|---|---|---|---|
| **核心载体与依赖** | Three.js `r187` 零 `.glb`、`591 KB` JS + 3 张扫描参考图 | OSM 几何 + 单边形立面视差 + QEM 减面 `.glb`（详见 procedural-world） | HTML5 2D `<canvas>` + Gemini 2.5 Flash Image（无 Three.js/真体素） |
| **空间能力与精度** | 真 6-DOF 室内外双层步行、楼梯碰撞、准确建筑尺量与图纸配准 | 广域城市天际线 60fps 自由飞越 + Cycles 2K 离线光追成片 | 固定 30° 等距正交 2D 拼贴（不可旋转视角、无真实纵深排序） |
| **资产确定性** | `Math.imul` 种子 100% 确定性复现，零云端推理依赖 | 种子城建确定性 + AI 地标 `.far.glb` 包围盒锁死 | 强依赖云端生成 API，耗时数秒且非幂等 |
| **典型适用场景** | 历史建筑复原、展馆/校园数字孪生、多 Agent `/swarm` 无资产协作 | 数千至数万栋城市片区与电影级宣传片双轨交付 | 开放词汇概念草图板、快速多模态 Remix 拼贴玩具 |
| **必须规避的陷阱** | 主线程同步生成 50+ 张 `1024²` 贴图卡死；移动端多 Pass 触发 `webglcontextlost` | 未减面 `TripoSG` 爆百万面与湿路过曝 | 全局色度 `< 20` 抠穿白高光（应改四角 BFS 泛洪）、水平翻转未镜像 `contentBounds` 拾取、无鉴权 `50mb` 代理与 `vite.config.ts` `define` 泄漏密钥 |

---

### 2. 零外部贴图确定性 PBR 派生与三镜头着色器管线

1. **确定性 CPU PBR 贴图派生态与 4-Pass Alpha 边缘膨胀**（`index-DKgz7SDf.js` `L883–L1868`, `L1309–L1342`, `L2106–L2139`）：
   - **单源派生三图**：使用 `Math.imul` 确定性伪随机 `fo(seed)`（避开 [`Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md) 用 `Math.random()` 导致刷新布局不可复现的缺陷）搭配周期性无缝平铺噪声在 Canvas2D 绘制基色图（红砖 `196601`、木模板混凝土 `196602`、Kota 石 `196603`、苦楝树叶 `196608` 等，桌面端最高 `1024²`、移动端限 `512²`）；随后直接在 CPU 高度场运行 **`3×3` Sobel 卷积 `qo()`** 输出切线空间 `NormalMap`，运行**双环邻域均值差 `wn()`** 生成微孔洞 `AoMap`。
   - **4-Pass Alpha RGB 边缘膨胀防黑边**：树叶等带透明镂空的 Canvas 贴图在 GPU 生成 Mipmap 时，透明区默认的 `(0, 0, 0, 0)` 会与边缘绿色像素双线性混合出黑边晕圈。生成 Alpha 后必须对 `alpha === 0` 且邻域存在 `alpha > 0` 的像素连续执行 **4 遍邻域有效 RGB 均值回填（保持 `alpha = 0` 不变）**。
2. **`onBeforeCompile` 世界空间风化与半分辨率斜裁剪反射**（`L1938–L2189`, `L6908–L6934`）：
   - 通过 `Ro(material, kind)` 在顶点着色器注入兼容 `InstancedMesh`/`BatchedMesh` 的世界坐标 `vArchWorldPos`：砖墙叠加窑温色偏（`±7%`）、地表 `0–0.95 m` 与二层底脚 `3.74–4.55 m` 毛细返潮暗带以及檐口滴水阴影；混凝土叠加 `72` 道垂直雨痕；树叶 `yn()` 注入双频正弦风阵（`1.45 Hz` + `3.15 Hz`）与背光次表面散射 `vec3(1.15, 1.32, 0.52)`。
   - **Kota 石地板 & 镜池平面反射**：走廊地面采样半分辨率（`≤ 768×432`）斜裁剪平面反射目标 `uKotaReflectMap`，做 `roughnessFactor * 0.0065` 调制的 5-Tap 交叉模糊与 Schlick Fresnel（`F0 = 0.04`，上限 `0.58`）；中央镜池仅在玩家距池心平方 `distSq <= 1156`（`34 m` 内）渲染，并在反射 Pass 临时隐藏体积光束以防伪影。
3. **三镜头后处理着色器管线与色调映射时序**（`H0` 8-Pass `EffectComposer`, `L8469–L9602`；遵循 [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md) `EffectComposer` 约束）：
   - 桌面端按线性 HDR → `OutputPass`（ACES Filmic 色调映射 + sRGB 转码）→ 风格化 LDR → `FXAAShader` 排列：`GtaoEntryPass`（半分辨率 GTAO + `bounceStrength = 0.24`）→ `UnrealBloomPass` → `GodRaysShader`（24-Tap 交错梯度噪声）→ `ClayWipeShader` (`B0`) → `OutputPass` → `ArchivalFilmShader` (`C0`) → `TiltShiftShader` (`I0`) → `FXAAShader`。
   - **镜头 A · Golden Hour + 对角线素模擦除（`ClayWipeShader` `B0`）**：太阳轨迹曲线 `Gs(t)`（高度角 `10°–62°`、方位角 `234°–152°`）配阴影视锥纹素对齐防抖 `vt()`；拖动拆解滑块（`uWipe > 0.0005`）时离屏渲染素模目标 `renderClayTarget()`，在片元中以 `diag = ((1.0 - vUv.x) + vUv.y) * 0.5` 做对角切分，并对素模半侧运行 **8-Tap 双环感知亮度微缝 AO（`1.35 px` 与 `3.0 px`）** 强化边缘锐度，分界线叠加 HDR 高斯白线 `vec3(1.55, 1.58, 1.66) * exp(-dCore²)`。
   - **镜头 B · Archival 1966 单色银盐文献态（`ArchivalFilmShader` `C0`）**：关闭 Bloom/GodRays/反弹光（`aoStrength = 0.55`），使用黄橙滤镜全色权重 `dot(c, vec3(0.36, 0.52, 0.12))` → **8-Tap 径向晕光（Halation）** → Grade-3 纤维相纸 S 曲线（`[0.020, 0.968]`）→ **`18 fps` 量化银盐颗粒**（中间调 `4 * lum * (1 - lum)` 峰值）→ **`6 fps` 3 条间歇垂直划痕**与硒银双色调分离。
   - **镜头 C · `1:100` 建筑沙盘微缩态（`TiltShiftShader` `I0`）**：切材质至 `modelBasswood` / `modelWalnut` / `modelPaperWhite` / `modelBrassWire` / `modelWaterAcrylic` 并显示软木展台与铜丝树；水平焦平面带 `uFocusY = 0.54` 经 `smoothstep(0.11, 0.48, dist)` 转为弥散圆 `coc^1.15`，采用 **24-Tap Vogel 黄金角圆盘散景（`GOLDEN_ANGLE = 2.39996323`）** 并按 `1.0 + lum³ * 1.45` 提亮亚克力水面高光。
   - **移动端降级与断路器**：手机端切换 `directMobile` 前向直通管线；检测 `/PowerVR|Imagination/i` GPU 自动关闭实时阴影；监听 `webglcontextlost` 并向 `sessionStorage` 写入持久降级标记防循环崩页。

```glsl
// ① 4-Pass Alpha RGB 边缘膨胀（JS 逻辑对应）与 ② 素模 8-Tap 双环微缝 AO / 24-Tap Vogel 散景核心 GLSL
// GLSL A: ClayWipeShader (B0) 8-Tap 双环感知亮度微缝 AO（采样半径 1.35px & 3.0px）
float clayLuma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
vec3 enhanceClayCrevices(sampler2D tClay, vec2 uv, vec2 texel) {
  vec3 center = texture2D(tClay, uv).rgb;
  float l0 = clayLuma(center), ring1 = 0.0, ring2 = 0.0;
  const vec2 dirs[4] = vec24, vec2(-1.0, 0.0), vec2(0.0, 1.0), vec2(0.0, -1.0));
  const vec2 diag[4] = vec24, vec2(-0.7071, 0.7071), vec2(0.7071, -0.7071), vec2(-0.7071, -0.7071));
  for (int i = 0; i < 4; i++) {
    ring1 += clayLuma(texture2D(tClay, uv + dirs[i] * texel * 1.35).rgb);
    ring2 += clayLuma(texture2D(tClay, uv + diag[i] * texel * 3.00).rgb);
  }
  float occ = clamp((ring1 * 0.25 + ring2 * 0.25) * 0.5 - l0, 0.0, 0.35);
  return center * (1.0 - occ * 1.65);
}

// GLSL B: TiltShiftShader (I0) 24-Tap Vogel 黄金角圆盘散景
const float GOLDEN_ANGLE = 2.39996323;
vec3 sampleTiltShiftBokeh(sampler2D tDiffuse, vec2 uv, vec2 texel, float uFocusY, float maxRadius) {
  float dist = abs(uv.y - uFocusY);
  float coc = pow(smoothstep(0.11, 0.48, dist), 1.15) * maxRadius;
  vec3 acc = vec3(0.0); float wSum = 0.0;
  for (int i = 0; i < 24; i++) {
    float r = sqrt((float(i) + 0.5) / 24.0) * coc;
    float a = float(i) * GOLDEN_ANGLE;
    vec3 s = texture2D(tDiffuse, uv + vec2(cos(a), sin(a)) * r * texel).rgb;
    float lum = dot(s, vec3(0.2126, 0.7152, 0.0722));
    float w = 1.0 + lum * lum * lum * 1.45;
    acc += s * w; wSum += w;
  }
  return acc / max(wSum, 1e-4);
}
```

```javascript
// CPU 4-Pass Alpha RGB 边缘膨胀（消除树叶 Mipmap 黑边，源自 pl() L1309-L1342）
export function dilateAlphaEdges(imgData, width, height, passes = 4) {
  const d = imgData.data;
  const copy = new Uint8ClampedArray(d.length);
  for (let pass = 0; pass < passes; pass++) {
    copy.set(d);
    for (let y = 0; y < height; y++) {
      for (let x = 0; x < width; x++) {
        const idx = (y * width + x) * 4;
        if (copy[idx + 3] > 0) continue;
        let r = 0, g = 0, b = 0, n = 0;
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            const nx = x + dx, ny = y + dy;
            if (nx < 0 || nx >= width || ny < 0 || ny >= height) continue;
            const ni = (ny * width + nx) * 4;
            if (copy[ni + 3] > 16) { r += copy[ni]; g += copy[ni + 1]; b += copy[ni + 2]; n++; }
          }
        }
        if (n > 0) { d[idx] = r / n; d[idx + 1] = g / n; d[idx + 2] = b / n; }
      }
    }
  }
}
```

---

### 3. 历史平立剖图纸 2D↔3D 仿射配准、多层漫游与无 HUD 坐标快照

1. **扫描平面图 ↔ 3D 世界坐标仿射配准与死区防抖雷达**（`cr()`, `Gc`, `L37–L45`, `L11566–L11755`）：
   - 一张多图并排的历史档案扫描底图（如 `1920×888` 并排收录首层 Plan A 与二层 Plan B），只需为每层平面图标定像素原点与单跨步长（Plan A：`origin=(293.5, 120.0), pitch=(43.33, 43.33)`；Plan B：`origin=(1050.2, 117.5), pitch=(43.42, 43.45)`），即可将连续世界坐标 `(x, z, floor)` 逆推为模数跨格并仿射映射到归一化图纸 UV `[0.005, 0.995]`；同时在图纸上注册跨层可点击传送锚点（`19` 个：`GF 1–13` + `FF 1–6`）。
   - **雷达防抖**：实时刷新 HUD/图纸上的视锥朝向箭头 `atan2(forwardX, -forwardZ) * 180 / π` 时，强制施加 **`3e-4` UV 位移与 `0.4°` 航向角双死区**，避免微抖触发高频 DOM 重排；玩家所在楼层与当前浏览图纸楼层不一致时，呈现跨层提示徽章（`"Camera on 1F"` / `"Camera on GF"`）。
2. **双层楼梯高度场步行碰撞、触控摇杆与无 HUD 坐标快照**（`jr`, `Z0`, `Y0`, `k()`, `L576–L804`, `L9606–L9876`, `L11974–L12000`）：
   - **多层步行碰撞**：由模数结构直接导出可行走平面 `Qr`、楼梯斜坡高度场 `Jr` 与实体墙柱盒 `el`；水平推进以最大子步 `O0 = 0.16 m` 细分，在玩家当前脚底切片 `[feetY + 0.25, feetY + 1.65]` 内做双遍圆-AABB 推离（半径 `0.36 m`）实现贴墙单轴滑动，再由 `Xo()` 沿斜坡高度场平滑抬升眼高（`1.58 m`）。
   - **双端交互适配**：桌面提供 `WASD` Walk（`3.4 m/s` / 冲刺 `6.2 m/s`）、8 镜 `64s` 向心 Catmull-Rom 导演巡游与 `1.0×–4.0×` Orbit 光学变焦；移动端启用半透明左摇杆 `touchPadEl`（外圈 `0.85` 触发冲刺、右侧 `0.0042 rad/px` 拖视、竖屏 FOV 扩至 `64°`）——可与 `AMDVAAD-RUNNER@a898f37` 的 2D 横版竖屏 CSS `rotate(90deg)` 自适应方案按项目维度互补选用。
   - **无 HUD 明信片坐标快照**：导出时直接调用渲染画布 `canvas.toBlob("image/png")`（无需关闭 HTML 浮层即可避开 HUD 遮挡；若采用 [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md) 且未开启 `preserveDrawingBuffer: true`，须在同步渲染一帧后立即抓取），并将标定楼层与取整三维坐标写死进下载文件名，形成可追溯空间坐标的明信片。

```typescript
// 2D 历史平面图仿射配准 + 死区雷达更新 + 无 HUD 坐标快照骨架
const PLATE = { w: 1920, h: 888 };
const CALIB = {
  GF: { originX: 293.5, originY: 120.0, pitchX: 43.33, pitchY: 43.33 },
  FF: { originX: 1050.2, originY: 117.5, pitchX: 43.42, pitchY: 43.45 },
} as const;

export function worldToPlanUV(x: number, z: number, floor: "GF" | "FF") {
  const c = CALIB[floor];
  const col = x / GRID.pitch + GRID.originCol;
  const row = z / GRID.pitch + GRID.originRow;
  const u = Math.min(0.995, Math.max(0.005, (c.originX + col * c.pitchX) / PLATE.w));
  const v = Math.min(0.995, Math.max(0.005, (c.originY + row * c.pitchY) / PLATE.h));
  return { u, v };
}

export function shouldUpdateRadar(prev: { u: number; v: number; deg: number }, next: { u: number; v: number; deg: number }) {
  return Math.hypot(next.u - prev.u, next.v - prev.v) > 3e-4 || Math.abs(next.deg - prev.deg) > 0.4;
}

export function exportCoordinatePostcard(canvas: HTMLCanvasElement, floor: "GF" | "FF", x: number, z: number) {
  canvas.toBlob((blob) => {
    if (!blob) return;
    const url = URL.createObjectURL(blob);
    const a = Object.assign(document.createElement("a"), {
      href: url,
      download: `loyola-hall-${floor}-x${Math.round(x)}-z${Math.round(z)}.png`,
    });
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }, "image/png");
}
```

---

### 4. 零音频文件空间声景合成与 `<canvas>` 静态 AEO/SEO 双保险

1. **零文件空间 Web Audio 架构**（综合 Loyola Hall `pc` `L10286–L10980`、Patang `Ac`、[`Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md) `src/utils/audio.ts#L1-L118` 与 `AMDVAAD-RUNNER@a898f37` `AudioEngine`）：
   - **单次分配短噪声缓冲 + 程序化卷积混响**：首次用户手势惰性解锁 `AudioContext` 后，仅生成 3 块无缝交叉淡入循环 `AudioBuffer`（白噪声、Paul Kellet 7 阶粉红噪声、褐噪声）并全局复用（切忌每触发一次瞬态就 `createBuffer()` 引发音频线程 GC，参见 `AMDVAAD-RUNNER` `playWhoosh()` 教训）；用代码生成指数衰减噪声 + 早期反射抽头（如 `1.25 s`、`11.5–78.5 ms` 7 抽头 Kota 石走廊脉冲响应）送入 `ConvolverNode` 与 `DynamicsCompressorNode`。
   - **空间遮蔽低通滑频与严格复音回收**：依据玩家所在网格的 `isIndoors`、材质面与镜头尺度，通过 `BiquadFilterNode.frequency.setTargetAtTime(targetHz, now, tau)` 顺滑切换截止频率——如 **Loyola 室内外 `1,450 Hz ↔ 14,500 Hz`**、**`1:100` 沙盘微缩态 `1,220 Hz ↔ 18,000 Hz`**、**Patang 内倾雨窗玻璃 `860 Hz ↔ 16,800 Hz`（`0.45 s` 指数扫频）**；同时硬限制全局并发复音上限（`Wo = 22`）并挂载 `scheduleCleanup` 在包络结束后显式 `disconnect()` 所有瞬态节点（彻底修复 `Google-I-O-2026-Journey` `playClickSound()` 遗留已结束节点引用的缺陷）。若需附加节拍音乐，采用 `AMDVAAD-RUNNER` 的 `setTimeout(25 ms)` + `currentTime + 0.1 s` 双时钟前瞻音序器。

```typescript
// 零文件空间 Web Audio：复音上限、节点回收与室内/玻璃/缩尺遮蔽滤波骨架
export class SpatialZeroAssetAudio {
  private activeVoices = 0;
  private readonly maxVoices = 22; // 对应 Loyola Hall Wo = 22
  constructor(private ctx: AudioContext, private occlusionFilter: BiquadFilterNode) {}

  setAcousticEnvironment(mode: "outdoor" | "indoor" | "glass" | "scale-model") {
    const now = this.ctx.currentTime;
    const cutoff = mode === "glass" ? 860 : mode === "scale-model" ? 1220 : mode === "indoor" ? 1450 : 14500;
    this.occlusionFilter.frequency.setTargetAtTime(cutoff, now, 0.12);
  }

  scheduleCleanup(nodes: AudioNode[], stopAt: number) {
    const delayMs = Math.max(20, (stopAt - this.ctx.currentTime) * 1000 + 30);
    setTimeout(() => {
      for (const n of nodes) { try { n.disconnect(); } catch {} }
      this.activeVoices = Math.max(0, this.activeVoices - 1);
    }, delayMs);
  }

  spawnTransient(freqStart: number, freqEnd: number, dur = 0.12): boolean {
    if (this.activeVoices >= this.maxVoices) return false;
    this.activeVoices++;
    const t = this.ctx.currentTime;
    const osc = this.ctx.createOscillator(), gain = this.ctx.createGain();
    osc.frequency.setValueAtTime(freqStart, t);
    osc.frequency.exponentialRampToValueAtTime(freqEnd, t + dur);
    gain.gain.setValueAtTime(0.18, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + dur);
    osc.connect(gain).connect(this.occlusionFilter);
    osc.start(t); osc.stop(t + dur);
    this.scheduleCleanup([osc, gain], t + dur);
    return true;
  }
}
```

2. **纯 `<canvas>` WebGL 站点的四层静态 AEO / SEO 交付模板**（`loyola.html:777-866`, `llms.txt`, `sitemap.xml`）：
   - 任何以全屏 `<canvas>` 为核心的产品展示、数字孪生或互动叙事站点，必须在静态 HTML 阶段提供完整可读的语义外壳：
     1. **`<head>` 显式声明 `llms.txt`**：`<link rel="alternate" type="text/plain" title="LLMs Context" href="./llms.txt" />`，在根目录/子路径交付结构化纯文本建筑背景、地标索引与致谢；
     2. **Schema.org JSON-LD `@graph`**：组合 `WebApplication`、`ArchitecturalStructure`（或领域实体）、`BreadcrumbList` 与直击核心问题的 `FAQPage`；
     3. **视觉隐藏语义正文 `<article class="sr-only">` + `<noscript>` 降级卡**：完整铺陈空间列表、历史年份与操作指南，确保无 JS 爬虫与读屏器零丢失索引；
     4. **内联首屏加载 CSS + 带 `image:image` 标签的 `sitemap.xml`**：消除首屏 CSS 阻塞并向图像搜索暴露渲染预览图。

```html
<head>
  <link rel="alternate" type="text/plain" title="LLMs Context" href="./llms.txt" />
  <style>#app-loader{position:fixed;inset:0;display:grid;place-items:center;background:#141210;color:#efe6d8}</style>
  <script type="application/ld+json">
  { "@context": "https://schema.org", "@graph": [
    { "@type": "WebApplication", "name": "Loyola Hall 1966", "applicationCategory": "MultimediaApplication" },
    { "@type": "ArchitecturalStructure", "name": "St. Xavier's Primary School", "foundingDate": "1966" },
    { "@type": "FAQPage", "mainEntity": [{ "@type": "Question", "name": "What assets are loaded?", "acceptedAnswer": { "@type": "Answer", "text": "Zero .glb/.mp3 files; 100% procedural WebGL2." } }] }
  ] }
  </script>
</head>
<body>
  <div id="app-loader">Loading architectural bay matrix...</div>
  <canvas id="scene" aria-label="Interactive 3D architectural walkthrough"></canvas>
  <article class="sr-only"><h1>Spatial Index (19 Teleports)</h1><!-- 语义空间与史料正文 --></article>
  <noscript><p>Enable WebGL2 to explore the interactive 3D campus.</p></noscript>
</body>
```

## 反模式与常见踩坑

- **只靠全局色度阈值抠 AI 精灵图（`Remix-of-Banana-World@15dce9a`）**：`processImageForTransparency`（`App.tsx#L88-L107`）仅凭左上角 `(0,0)` 欧氏距离 `< 20` 全局置零 Alpha，生成雪人、白色建筑或高光眼珠时会直接抠成透明镂空洞；必须改为**四角采样 + 边界连通 BFS Flood Fill**，且当精灵执行水平翻转 `ctx.scale(-1, 1)` 时同步镜像 `contentBounds.x` 再做拾取。
- **前端 `define` 注入密钥、无鉴权开放代理与串行阻塞主图（`Remix-of-Banana-World@15dce9a` · [`Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md)）**：AI Studio 模板常在 `vite.config.ts` 用 `define` 把 `process.env.GEMINI_API_KEY` 写入前端构建或暴露无鉴权 `50mb` `POST` 代理；同时把非关键推荐流（如 `getRemixSuggestions`）放在 `setImages` 之前 `await` 会拖慢主画布出图，应剥离前端密钥、加服务端鉴权与后置异步回填。
- **无 `OutputPass` 错排后处理链与阻塞主线程生成 PBR（[`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md)）**：忘记在 HDR 特效与 LDR 抗锯齿之间放 `OutputPass` 会导致色调映射丢失、画面发灰或高光截断；同步绘制 50+ 张 `1024²` Canvas 纹理与法线图且不做移动端 `directMobile`/`512px` 降级与 `webglcontextlost` 熔断，必然在低端设备上触发标签页崩溃。
- **2D 像素画布跨尺寸重置状态与超宽屏视差穿帮（`AMDVAAD-RUNNER@a898f37`）**：更新 `<canvas width>` 会悄悄把 `ctx.imageSmoothingEnabled` 重置为 `true` 导致像素画变糊；写死 `repeat < 2`（`1600 px`）视差平铺在 `21:9` 超宽屏必出现右侧断层，必须按 `Math.ceil(canvasWidth / tileWidth) + 1` 动态平铺，并将高频可变状态移出过期 `useEffect` 闭包。

## 源码锚点与参考

- 源码实例：[`drashyakuruwa/Google-I-O-2026-Journey@0a92c98`](../repos/drashyakuruwa__Google-I-O-2026-Journey.md) · `drashyakuruwa/AMDVAAD-RUNNER@a898f37` · `drashyakuruwa/Remix-of-Banana-World@15dce9a` · [`mrdoob/three.js@940edbc`](../repos/mrdoob__three.js.md) · `huangserva/3DCellForge@df56957`
- 相关模式：procedural-world-and-camera-rig-pipeline · [deterministic-code-film-contract](deterministic-code-film-contract.md) · [game-ready-3d-character-and-prop-pipeline](game-ready-3d-character-and-prop-pipeline.md)
