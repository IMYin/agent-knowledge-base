---
title: "AI 2D 像素角色精灵表、虚拟块格提取与步态物理门禁模式（AI 2D Pixel Character Sprite Sheet & Anti-Boiling Pipeline）"
date: "2026-12-14"
tags:
  - pattern
  - pixel-art
  - sprite-sheet
  - 2-bone-ik
  - mannequin-reference
  - chroma-key
  - gait-qc
  - nano-banana-3
  - zero-api
sources:
  - "../repos/cayden970207__nb3-pixel-character-craft.md"
  - "../repos/patch-gg__pixelfx.md"
  - "../patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md"
  - "../patterns/game-ready-3d-character-and-prop-pipeline.md"
summary: "用「风格母版 + 4 阶中性灰左右色码 2-Bone IK 白模」结构先验约束图像模型，单次 4:3 2×4 出整周期 8 帧，再以分槽 10×10 相位搜索 + 3×3 核心中值 + 安全色键做确定性提取，并用 floatingFootAlert / neckShearSpanPx / minFootSpanPx / headPixelBoilPct 物理 QC 退出码 2 门禁；落地前必须打 7 项源码补丁，且仅走零 API 网页接力 + Pilot Gate。"
domain: "multimodal"
verdict: "白模锁步态，块格DSP提取，物理QC门禁"
summary_en: "Pin image models with gray IK mannequins, emit 2x4 full cycles, extract via per-slot grid DSP, gate on gait-physics QC; web relay only."
visibility: "public"
---

# AI 2D 像素角色精灵表、虚拟块格提取与步态物理门禁模式（AI 2D Pixel Character Sprite Sheet & Anti-Boiling Pipeline）

## 触发场景（When to Use）

- **什么时候应当采用本模式**：
  - 需要为复古像素 RPG / 俯视冒险批量产出**人形**角色的 `iso8`（8 向等距）或 `topdown4`（4 向俯视）Walk / Run / Idle 与 4 帧 NPC 日常动作精灵表，目标引擎为 Godot 4 / Unity / Phaser 3 / RPG Maker（`nb3-pixel-character-craft@8cacaba`，`references/engine-import-guide.md#L7-L82`）。
  - 目标体型落在 `chibi_32` / `cozy_48` / `studio_64`（`56–59px`）三档，角色轮廓基本左右对称，主要变化在服饰、发型、配色而非肢体结构。
  - 只有订阅 / 网页生图池（Gemini Web、Google Flow、AI Studio 网页），**不允许**消耗 GCP 赠金或付费 `GEMINI_API_KEY`。
- **什么时候不该用（过度设计信号）**：
  - 只要 1–3 张静态立绘或等距场景摆件：直接走单图生成 + 角标色度抠图（`Remix-of-Banana-World`），无需白模与步态 QC。
  - 角色只在 UI 中静止展示，或项目没有引擎侧精灵表导入需求。
  - 需要的是刀光、爆炸、法阵等像素 VFX：走纯代码软光栅（[`patch-gg/pixelfx`](../repos/patch-gg__pixelfx.md)），不要让图像模型画特效帧。
- **范式边界**：见下节，命中任意一条即跳出本模式。

## 范式边界（何时必须跳出本模式）

本模式的物理上限来自三点：白模只编码**人形 2-Bone 腿 + FK 摆臂**；单张 `2×4` 卡只装得下**一个 8 帧周期**；提取器假设**固定虚拟块格**且**角色可水平镜像**。超出即跳出：

| 跳出信号 | 失效原因（技术瓶颈） | 替代路线 |
|---|---|---|
| 大幅挥砍、武器弧线、连段攻击、受击击飞 | 武器/特效扫出槽位边界被切缝剪枝（`< max(40, 0.12*max_area)` 残片清除）；白模无武器骨骼 | Flow I2V + 帧重定时（`flow-colab-game-pipeline`），刀光叠 [`pixelfx`](../repos/patch-gg__pixelfx.md) |
| 四足兽、多肢 Boss、蛇形/飞行生物 | `solve_2bone_ik_yz` 只解矢状面双腿，色码只区分左/右两侧（`build_mannequin_library.py#L368-L397`） | 2D 骨骼动画（Spine / DragonBones，库外未入库，需自建评估）或 3D 绑定（[`game-ready-3d`](game-ready-3d-character-and-prop-pipeline.md)） |
| 夸张挤压拉伸（squash & stretch）、卡通弹性 | 恒定骨长 IK（`L1=0.535·L_rest`、`L2=0.495·L_rest`）物理上禁止拉伸 | 手绘逐帧 + 确定性寻帧（[`hand-drawn-remake`](hand-drawn-pixel-stylization-and-animation-remake-loop.md)）或骨骼网格变形 |
| 单手持剑、眼罩、偏分、单肩甲等不可镜像主角 | `flip_strip_cells_h` 整格翻转（`assemble_sheet.py#L111-L118`）会颠倒语义 | 仍可用本模式但关闭镜像、全向原生生成（`iso8` 5→8 次生成），否则改骨骼 2D |
| `heroic_128` 级厚涂细节 | 实测漏色 `3.66–3.75%`（`samples/matrix/MATRIX_META.json#L95,L127`）超 `2.5%` 告警线，块格中值合成伪色 | 3D 绑定 + 卡通/像素着色渲染（库外，需自建像素对齐相机与描边门禁）或手绘 |
| 运行时动态换装/分层装备（头盔、武器、披风可组合） | 本模式产出是「整体烘焙」精灵，换一件装备 = 重抽全部朝向 | Spine 槽位换皮 / 分层 paper-doll 精灵，或 3D 绑定实时换装 |

## 问题本质

- **概率模型不擅长的维度被外置为确定性信号**：步态与左右（易「顺拐/换头」）→ 白模 + 4 阶灰度色码；像素网格（易混像素 Mixel / 糊边）→ `>=10×` 虚拟块格 + 相位搜索 + 中值采样；帧间沸腾 → 物理 QC 量化后门禁。模型只负责「穿衣服」。
- **把语义约束降维成像素可检测约束**：「左腿在前」不可机检，「亮银色块在前」可机检；`#FF00FF` 色键与色码都服务于后续自动化 QC，而非提示词描述。
- **把 `h0+h1` 两次生成的漂移变成一次前向**：旧版前后半周期分两次调用，身高、脚底基线与色温在 F4→F5 跳变；V5 单次 `4:3 2×4` 卡把 8 帧放进同一次采样（`SKILL.md#L18,L56-L61`），漂移源头被物理消除，调用次数同时减半。
- **反视觉自欺**：只压 1px 头部抖动会制造「脚离地」或「鸡头」错位；物理指标强制同时看脚、颈、底边跨度，阻断反向优化。

## 标准解法与最小实现骨架

### 1. 四段式架构

```mermaid
flowchart LR
  A["Style Starter (Image 1, 512px magenta card)"] --> C["Image model via web relay (Mode B)"]
  B["4-tier gray L/R color-coded 2-Bone IK mannequin, 4:3 2x4 card (Image 2)"] --> C
  C --> D["Deterministic DSP extraction: per-slot 10x10 phase + 3x3 core median + safe chroma key"]
  D --> E["Honest physics QC CLI: floatingFoot / neckShear / minFootSpan / headBoil"]
  E -->|"exit 0"| F["Mirror (symmetric only) + engine sheet + meta.json"]
  E -->|"exit 2"| G["Re-pilot or re-roll slot"]
```

1. **结构先验**：12 套风格母版（4 体型 × 3 题材）提供线条/块面/眼睛工艺；白模由解析式射线-椭球 Z-Buffer 光栅器（`PixelZCanvas`，`build_mannequin_library.py#L225-L365`）渲染，亮银=右肢、深灰=左肢、中灰=头腰、炭黑=1px 闭合描边与遮挡折痕。分辨率感知五官预算：`32/48px` 仅 `1×2` 竖点眼零嘴，`studio_64` 用 `2×3` 宝石眼，背面 `ZERO eyes`。
2. **单次整周期生成**：`iso8` 只生成 `S/SE/E/NE/N` 5 个规范方向（省 37.5%），`topdown4` 只生成 `S/E/N`（省 25%），每方向 1 张 `2×4` 卡出 8 帧；`propScope` 规定纯肢体动作零家具、手持动作只画杯/碗/小吃，遮挡交给引擎 Y-Sort。
3. **确定性 DSP 提取**：`2×4` 路径对 8 个槽位各自做 10×10 亚像素相位搜索（`shifts=-0.45..+0.45`，`extract_nb3_strip.py#L296-L331`），每虚拟格取 3×3 核心点逐通道 `np.median`；前景格 9 点平均偏差 `>18.0` 的占比即 `leak_pct`；直接虚拟格映射（`L421-L422`）保留原生头颈肩联动，不重新居中。
4. **诚实物理 QC 门禁**：`measure_strip_qc`（`stabilize_strip.py#L47-L136`）输出 `headPixelBoilPct`、`floatingFootAlert`（F4→F5 / F8→F1 落地脚反向上浮）、`bobSpanPx`、`neckShearSpanPx`（`torso_cx - head_cx` 极差）、`minFootSpanPx`（底 4 行跨度，抓长袍吞腿）；`assemble_sheet.py` 在 `clips>0`、`empty>0`、`max_wobble>2.0` 或存在 `floatingFootRows` 时以退出码 `2` 失败（`L306,L383-L384`）。

### 2. 生产加固补丁（采用前必须先打）

源码审计（`8cacaba`）确认以下缺陷；不修即入产线等于静默接受破洞、回绕与比例断层：

| # | 缺陷（源码锚点） | 后果 | 加固做法 |
|---|---|---|---|
| a | `remove_magenta_and_defringe` 无条件 `bg \|= strong`（`extract_nb3_strip.py#L143`） | 紫/粉/霓虹品红服饰被抠成透明洞 | 仅保留边界 BFS 泛洪背景；内部 `strong` 连通域只在面积 `<=` 阈值时视为腿缝/腋下镂空；阈值按体型档设定，可用白模卡同槽负空间做先验白名单（库外增强，未实测） |
| b | `np.roll` 形态学膨胀（`L146-L148,L159-L162,L368`） | 触顶/底边精灵跨边污染 | 改 `np.pad(..., constant_values=False)` 后切片 |
| c | `os.makedirs("")`（`L282`）、死参数 `--ref2`（`L256-L261`）、硬编码 `STHeiti Medium.ttc`（`build_mannequin_library.py#L687-L688`） | 裸文件名输出崩溃、参数误导、Linux/Windows 抛 `OSError` | `os.path.dirname(os.path.abspath(out))`；删除或实现 `--ref2`；字体 `try/except` 回落 `ImageFont.load_default()`；生成器输出改到工作区而非技能目录（`L25-L29`） |
| d | v1.3.1 `studio_64` 走路 `56–59px` vs `mannequins/actions/*` 仍 `42–48px` | 走路与日常动作混用时角色缩水约 25% | 合图前按体型档校验实测身高（偏差 `>2px` 即退出 2）；动作骨架用扩展后的 `PixelZCanvas` 重新生成，禁非整数倍缩放补救 |
| e | `flip_strip_cells_h` 无条件整格翻转（`assemble_sheet.py#L111-L118`） | 武器手、偏分、眼罩左右颠倒 | 角色规格加 `asymmetric: true`，命中则关镜像、全向原生生成 |
| f | `--lock-head` 刚性头锁 | `64/128px` 出现「鸡头」颈部剪切，冻结发梢/帽檐次级运动 | 保持默认 OFF（`assemble_sheet.py#L310-L313`）；仅 `32/48px` 刚性大帽抖动时开启，开启后必须看 `neckShearSpanPx` 不劣化 |
| g | `LICENSE#L8,L24` 未覆盖 `starters/` 与 `*.json`，文件头 `CC0` 与 MIT 冲突 | 商用母版的授权文本存在缺口 | 商用前以仓库作者书面确认或只用可复现的程序化白模；母版仅作风格参考，自建 `ref1` |

可选增强：网格拟合只搜相位不搜尺度，图像模型输出 1% 缩放漂移时中值会合成伪色（repo 坑点 4）；可在每槽相位搜索外层加 `sx∈[0.98,1.02]` 尺度扫描并以 `leak_pct` 选优。

### 3. 最小骨架（补丁 a/b/e 的参考实现）

```python
import numpy as np
from collections import deque

def dilate4(m):  # patch b: no wrap-around
    p = np.pad(m, 1, constant_values=False)
    return m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]

def components(mask):  # 4-connected, pure numpy + deque (repo deps: pillow + numpy only)
    seen = np.zeros_like(mask); H, W = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]: continue
        comp, q = [], deque([(y0, x0)]); seen[y0, x0] = True
        while q:
            y, x = q.popleft(); comp.append((y, x))
            for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True; q.append((ny, nx))
        yield comp

def safe_background(strong, soft, max_hole_px):  # patch a: replaces `bg |= strong`
    cand = strong | soft
    edge = np.zeros_like(cand); edge[[0, -1], :] = True; edge[:, [0, -1]] = True
    bg = cand & edge
    while True:  # boundary flood fill
        nxt = dilate4(bg) & cand
        if (nxt == bg).all(): break
        bg = nxt
    for comp in components(strong & ~bg):  # enclosed magenta: small = leg gap, large = costume
        if len(comp) <= max_hole_px:
            ys, xs = zip(*comp); bg[list(ys), list(xs)] = True
    return bg

def mirror_rows(sheet_rows, spec):  # patch e
    if spec.get("asymmetric"):
        raise SystemExit("asymmetric design: generate NW/W/SW natively, mirroring disabled")
    ...
```

QC 门禁调用约定（与引擎导入解耦，CI 中只看退出码；具体参数以 `assemble_sheet.py --help` 为准）：

```bash
python tools/assemble_sheet.py <args per --help> \
  || { echo "QC exit $? -> re-pilot or re-roll offending slot"; exit 2; }
```

### 4. 零 GCP API 通道与 Pilot Gate

- **只走 Mode B（Zero-API Web Relay）**：Agent 输出 `Image 1`/`Image 2` 本地路径与可粘贴 Prompt，经隔离桌面 Chrome Beta 静默 CDP（`agent-chrome ensure`）或 `gflow-batch --manifest ... --resume` 投递到 Gemini Web / Google Flow / AI Studio 网页，产物落 `./pixel_chars/<char_id>/raw/` 后本地脚本提取合图。源码 `tools/*.py` 零网络 / SDK / `subprocess` 调用（repo 审计），Mode A 不得为其配置付费 `GEMINI_API_KEY` 或 GCP 凭据。
- **Pilot Gate 四步**：4 问定需求（视角 → 体型档 → 母版换装 vs 自带 `ref1` → 动作范围）→ 人工批准 `ref1` 定妆 → 只跑 1 个规范朝向（`iso8` 用 `SE`、`topdown4` 用 `S`）并过 QC 退出码 0 + 主代理自检 + 用户肉眼拍板 → 才批量铺开其余朝向。
- **工具接缝与路由**：

| 需求 | 路由 | 本模式的角色 |
|---|---|---|
| 人形步行/待机/日常 NPC 精灵表 | **本模式** | 主管线 |
| 格斗/动作帧、I2V 动画重定时 | `flow-colab-game-pipeline` | 只复用 `measure_strip_qc` 做回归门禁（不依赖生成器） |
| 像素 VFX、IK 演武特效 | [`patch-gg/pixelfx`](../repos/patch-gg__pixelfx.md) | 特效层叠加，不进图像模型 |
| 等距静态摆件 / 场景物件 | `Remix-of-Banana-World` | 共享「色键色必须剔出角色调色板」规则 |
| 3D 绑定角色、实时换装 | [`game-ready-3d`](game-ready-3d-character-and-prop-pipeline.md) | 不适用 |
| 引擎侧换皮与无头试玩验收 | `dsh-game-studio` | 下游消费者 |

## 反模式与常见踩坑

- **把作者展示样例当基线**：仓内主打样例 `cyber_hacker_walk_SE_8f.png` 本地复算即 `headPixelBoilPct=24.9%` 且 `floatingFootAlert=true`（`footPlantF8toF1Px=-2`）；`28.38%→2.96%` 未硬编码于仓库。一律用同一脚本本地复算再定阈值。
- **为压抖动全局开 `--lock-head` / `--sym-bob`**：前者制造鸡头剪切，后者正是抬脚缺陷来源；v1.3+ 默认均关闭。
- **角色调色板含色键色**：霓虹品红与 `#FF00FF` 背景串色；补丁 a 之外，设计阶段就该改用如 `#00F0FF` / `#FF8C24` 的替代色。
- **跨体型档混用资产**：`studio_64` 走路 + 旧 `42–48px` 动作骨架、`footY:51` 旧样例 + `foot_y=58` 新白模，均会在引擎内跳高度或错脚线。
- **非整数倍放大白模卡**：`chibi_32` 的 `2560/96=26.67×` 产生不均匀格宽；只用 V5 整数倍 `2×4` 卡（`scale2=max(8, round(2160/gw2))`）。
- **在只读技能目录执行生成器**：`build_mannequin_library.py` 以 `__file__` 推导 `OUT_ROOT`，会覆写仓库内白模并建 `scratch_qc/`。
- **viewer 改造为加载外部目录**：多处 `.innerHTML` 模板拼接，接入用户自定义 JSON 前需转义。
- **用成功路径计数估产能**：「3 次生图」「每方向 1 次」均为成功样例；极端造型、背面朝向需预留重抽预算并记录失败率。

## 源码锚点与参考

- 源码实例：[`cayden970207/nb3-pixel-character-craft@8cacaba`](../repos/cayden970207__nb3-pixel-character-craft.md)（v1.3.1，2026-12-13 提交，2026-12-14 审计）
- 交叉引用：`drashyakuruwa/Remix-of-Banana-World@15dce9a` · [`patch-gg/pixelfx@5294518`](../repos/patch-gg__pixelfx.md) · [手绘像素风格化与寻帧闭环](hand-drawn-pixel-stylization-and-animation-remake-loop.md) · [游戏可用 3D 角色与道具管线](game-ready-3d-character-and-prop-pipeline.md)
