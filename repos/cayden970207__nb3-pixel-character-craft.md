---
title: "cayden970207/nb3-pixel-character-craft"
date: "2026-12-14"
repo: "cayden970207/nb3-pixel-character-craft"
commit: "8cacaba"
tags:
  - pixel-art
  - sprite-sheet
  - inverse-kinematics
  - nano-banana
  - agent-skill
  - game-assets
summary: "面向 Nano Banana 3 的纯本地 2D 像素角色精灵表技能包：结合程序化 2-Bone IK 灰阶白模、单次 2×4/1×4 虚拟网格无损提取、步态物理 QC 与自动镜像合图，零 API 依赖即可打通引擎导入闭环。"
domain: "multimodal"
verdict: "IK白模+虚拟格无损提取闭环，零API但存在版本与协议漂移"
summary_en: "Clean-room 2-Bone IK mannequins, virtual-grid pixel extractor & auto-mirror sheet assembler for Nano Banana 3; zero-API local Python pipeline."
visibility: "public"
---

# cayden970207/nb3-pixel-character-craft

> 仓库地址：https://github.com/cayden970207/nb3-pixel-character-craft · 审计版本：`cayden970207/nb3-pixel-character-craft@8cacaba`（2026-12-13） · 审计日期：2026-12-14

## 定位与解决的真问题

- **核心定位与目标用户**：面向独立游戏开发者与多模态 Agent（Antigravity / Claude Code / Cursor / Codex）的开源 **Agent Skill + 本地离线图像处理工具链**，用于把 Nano Banana 3（NB3）生成的 2K 像素图批量收敛为可直接导入 Godot 4 / Unity / Phaser 3 / RPG Maker 的标准 8 向等距（`iso8`）或 4 向俯视（`topdown4`）精灵表。
- **解决的关键痛点**：
  1. **抗混像素（Mixel）与抗锯齿污染**：AI 图像模型直接输出 `32–64px` 精灵必然模糊；仓库以「`>=10×` 真实像素每虚拟格」的粗格 `#FF00FF` 姿卡约束生成，再通过 10×10 相位对齐 + 3×3 内核中值采样无损还原 1:1 像素网格（`SKILL.md#L67`、`tools/extract_nb3_strip.py#L57-L111`）。
  2. **跨方向步态一致与左右肢体混淆**：用 3D 解析法 2-Bone IK 渲染 4 色阶灰阶白模（亮银=右肢、深灰=左肢、中灰=头腰、炭黑=1px 闭合描边与遮挡折痕），把 NB3 限制在「给确定骨架换装」而非自由编排步态（`tools/build_mannequin_library.py#L31-L35,L368-L584`）。
  3. **降低生图成本与消除半周期漂移**：利用水平镜像省去对称朝向（`iso8` 仅生 5/8 向省 37.5%、`topdown4` 仅生 3/4 向省 25%），并在 V5（`8cacaba`）引入单次 `4:3 2×4` 姿卡一次性输出全部 8 帧，规避旧版 `h0+h1` 两次调用之间的身高/脚底基线漂移（`SKILL.md#L18,L56-L61`）。

## 仓库资产盘点、许可证与外链审计

### 精确文件布局与体量（`8cacaba`）

全仓共 **480 个受控文件**，工作树实测 **12.54 MB**（含 `.git` 为 22 MB，`README.md#L10` 标注 `~11 MB`）。全部源码/配置仅 **19 个文本文件（5,101 行）**，其余 **461 个为二进制资产（456 PNG + 5 GIF）**，外部 Python 依赖仅 `pillow` + `numpy`，零第三方 GitHub 仓库依赖、零外部 CDN/字体。

| 目录 / 模块 | 文件组成与实测统计 | 说明与核验结果 |
|---|---|---|
| `SKILL.md` & `references/` | `SKILL.md`（141 行）、`prompt-templates.md`（182 行）、`engine-import-guide.md`（82 行） | Agent 协议、6 套 Prompt 模板、4 大引擎导入参数 |
| `tools/` | 4 个 Python 脚本共 1,964 行：`build_mannequin_library.py`（766）、`extract_nb3_strip.py`（469）、`stabilize_strip.py`（341）、`assemble_sheet.py`（388） | 纯离线标准库 + `numpy` + `PIL`，无网络/SDK 调用 |
| `starters/` | 12 组核心风格母版（4 体型 × 3 画风，各含 1:1 透明图 + `512×512` `#FF00FF` 卡）+ 2 组 `studio_64` 仙侠 bonus + 1 总览图 + `STARTER_CATALOG.json` | 含 **1 个未入目游离文件**：`starters/heroic_128/cn_xianxia_walk_SE_h0.png`（`512×128`） |
| `mannequins/` | 24 张程序化运动精灵表（12 张 `iso8` 8向×8帧=768 帧 + 12 张 `topdown4` 4向×8帧=384 帧，合计精确 **1,152 帧**）+ 192 张 `16:9` `h0/h1` 卡（`2560×1440`）+ 72 张 V5 `4:3` `2×4` 卡 + `MANNEQUIN_CATALOG.json` | 程序遍历核验 1,152 帧 **0 裁切（`clips=0`）**；`heroic_128` 无 `2×4` 卡 |
| `mannequins/actions/` | 14 套日常 NPC 动作骨架表（8 套 2 向 `256×128` + 6 套 4 向 `256×256`）+ 20 张 `2560×1440` `ref2` 卡 + `ACTIONS_CATALOG.json` | **仓库未附带动作骨架生成脚本**；骨架仍停留在旧版 `42–48px` 身高 |
| `samples/` | 5 个展示 GIF + 104 张实测精灵/海报 PNG + 5 份 `*_META.json` | 覆盖 `matrix`、`modern_boy`、`restyle_case_cyberpunk`、`styles`、`topdown4`、`xianxia_showcase` |
| `viewer/index.html` | 单文件 1,681 行（零外部依赖 HTML+CSS+Vanilla JS） | 8 标签页整数倍像素检视台 + WASD 俯视 4 向庭院沙盒 |

### 许可证与溯源审计（源码实证差异）

全仓仅有一份根级 `LICENSE`（47 行，无独立 `LICENSE-ASSETS`），声称采用 **CC0-1.0（资产）+ MIT（代码）双许可**，但源码核查发现三处明确不一致：

1. **`LICENSE` 遗漏 `starters/` 目录**：`LICENSE#L8` 仅将 `(mannequins/, samples/)` 列入 Part 1（CC0-1.0），`LICENSE#L24` 仅将 `(tools/, viewer/, *.md)` 列入 Part 2（MIT），既未覆盖 `starters/` 也未覆盖 `*.json`；而 `README.md#L14,L175,L200` 与 `starters/STARTER_CATALOG.json#L3` 均宣称 `starters/` 为 CC0-1.0。商用前应留意该许可证文本缺口。
2. **源码文件头与 `LICENSE` 冲突**：`tools/build_mannequin_library.py#L2`、`tools/extract_nb3_strip.py#L2`、`tools/assemble_sheet.py#L2` 与 `viewer/index.html#L6` 均在文件头标注 `(CC0)`，`tools/stabilize_strip.py#L2` 标注 `(CC0 / MIT)`，与 `LICENSE#L24` 声明 `tools/` 和 `viewer/` 适用 MIT 不一致。
3. **资产干净室溯源**：24 张 locomotion 白模可由 `tools/build_mannequin_library.py` 确定性复现（确为 100% 程序化原创）；但 `starters/` 与 `samples/` 属 NB3 AI 生成提取物（`STARTER_CATALOG.json` 带有 `leakPct` 实测值），且 `mannequins/actions/` 缺失源码生成脚本。未发现任何第三方商用素材或非 CC0 版权声明残留。

### 外部 URL 与外部工具清点

全仓文本中仅出现 **4 条 URL**，无任何第三方 GitHub 仓库依赖：
- `https://github.com/cayden970207/nb3-pixel-character-craft.git`（仓库自身，`README.md#L126,L129`）
- `https://creativecommons.org/publicdomain/zero/1.0/legalcode`（CC0 全文，`LICENSE#L21`）
- `https://docs.astral.sh/uv/`（Python 运行器 `uv`，`README.md#L136`）
- `http://127.0.0.1:8899/viewer/`（本地预览地址，`README.md#L162`、`SKILL.md#L139`）

非 URL 外部生态提及：Godot 4、Unity、Phaser 3、RPG Maker MZ/MV（含 `VisuStella` / `Galv Character Frames` 插件建议，`references/engine-import-guide.md#L82`）、`uv`、`pillow`、`numpy` 以及 Google Nano Banana 3 / Gemini / Flow / AI Studio。

## 核心实现源码级剖析（附文件路径与行号）

### 1. Skill 协议、双通道执行与安全/成本核查（`SKILL.md`、`references/*`）

- **4 问引导与防浪费闸门（`SKILL.md#L28-L34`）**：禁止在需求模糊时直接批量生图，强制先确认「视角（`iso8` 5 次 vs `topdown4` 3 次）→ 体型档位 → 起点（12 母版换装 vs 自带 `ref1`）→ 动作范围」；并设 **Pilot Gate**，必须先由用户肉眼确认 `ref1` + 单个规范朝向（`iso8` 为 `SE`、`topdown4` 为 `S`）的提取条带，才允许批量生成其余朝向（`SKILL.md#L34,L90-L103`）。
- **双通道与零 API 成本合规（`SKILL.md#L35-L37`）**：
  - **Mode A**（Agent 调图像工具/API）：`4:3 2K` 出 `2×4`、`16:9 2K` 出 `heroic_128` `h0/h1` 或 4 帧日常动作、`1:1 1K` 出 `ref1`。
  - **Mode B（Zero-API Web Relay）**：Agent 输出 `Image 1`/`Image 2` 本地路径与可直接粘贴的 Prompt，由用户在 **Gemini Web / Google Flow / AI Studio 网页端**生成并保存到 `./pixel_chars/<char_id>/raw/`，随后本地脚本全自动提取与合图。
  - **API 与安全实证**：`tools/*.py` 仅导入 `os`/`sys`/`json`/`math`/`argparse`/`numpy`/`PIL`，**零 `GEMINI_API_KEY`、零 `google-genai`、零 `requests`/`urllib`、零 `subprocess`/`os.system`/`eval`/`exec`**。完全符合「严禁消耗 GCP 额度调 Gemini API」红线——只需始终走 Mode B（或订阅网页池 / Flow），切勿为 Mode A 配置付费 API Key。
  - **工作区写入注意**：`SKILL.md#L33` 要求绝不向 `<SKILL_DIR>` 写入用户产物；但 `tools/build_mannequin_library.py#L25-L29,L679-L762` 直接以 `__file__` 上两级为 `OUT_ROOT` 覆写 `mannequins/` 并创建 `scratch_qc/`，若在只读技能目录误执行该脚本会直接改写仓库内白模。
- **分辨率感知面部预算与 `propScope`（`SKILL.md#L68-L76,L125-L130`、`references/prompt-templates.md#L49-L57,L146-L165`）**：
  - `chibi_32` / `cozy_48`：限定 `1×2` 竖点眼（禁眼白、禁眉毛、禁嘴）；`studio_64` 升级为 `56–59px` 档配 `2×3` 彩色宝石眼 + `1px` 白色高光点（仍禁卡通嘴线）；`heroic_128` 放开完整高清五官；所有背面朝向（`N/NE/NW`）硬约束 `BACK VIEW ONLY — ZERO eyes`。
  - 日常动作模板（Template D）严格区分 `propScope: "none"`（11 个动作，禁画任何桌椅床垫，便于与游戏场景 Y-Sort 家具自然遮挡）与 `propScope: "handheld"`（仅 3 个动作：`uni_toast_tea`/`uni_eat_bowl`/`uni_snack`，只允许手持杯/碗/小吃）。
- **引擎导入真源（`references/engine-import-guide.md#L7-L82`）**：给出四档精确 `foot_y`（`27 / 40 / 58 / 110`）与推荐帧率（Walk `9 FPS`、Run `12 FPS`、Idle `5–7 FPS`、Action `4–6 FPS`），以及 Godot 4 `Offset Y = -(foot_y - cell/2)`、Unity `Pivot Y = (cell - foot_y)/cell`（`Point` + `Compression: None`）、Phaser 3 `setOrigin(0.5, foot_y/cell)` 与 RPG Maker MZ/MV 抽帧 `[F1, F3, F5]` + 行重排 `[0, 3, 1, 2]`。

### 2. 解析法 3D 软光栅 + 2-Bone IK 白模生成器（`tools/build_mannequin_library.py`）

- **正交射线-椭球解析 Z-Buffer 光栅器（`PixelZCanvas`，`tools/build_mannequin_library.py#L225-L365`）**：
  - 视角俯仰角：`iso8` 取 `pitch_sin = 0.4472`（真 2:1 等距 `26.565°`，`L50`），`topdown4` 取 `pitch_sin = 0.50`（`30°` 斜俯视，`L65`）。投影公式为 `sx = cx + wx`、`sy = foot_y - wy*pcos + wz*psin`、`depth = wz*pcos + wy*psin`（`L237-L241`）。
  - `draw_ellipsoid`（`L243-L285`）用向量化 NumPy 在局部坐标系中对每个候选像素解析求解射线-椭球二次方程 $At^2 + Bt + C = 0$，取近端交点 $t_{\text{hit}} = (-B + \sqrt{\Delta}) / (2A)$ 更新 float32 `zbuf`、部位 ID `pbuf`（`PID_HEAD..PID_L_LEG`，`L37-L45`）与 `cbuf`。`draw_capsule`（`L287-L294`）沿线段插值 15 个球体（`steps=14`）。
  - `finalize_pixel_art`（`L296-L365`）执行 4 步像素化后处理：① 剔除 4 邻域 `nb <= 1` 的 1px 孤立毛刺；② 生成 4 邻域 1px 闭合外轮廓 `outer_ring`；③ 基于相邻部位 ID 差异 + 深度跳变阈值 `z_nb > zbuf + crease_dz`（胸腰/颈胸接缝除外；下巴单独用 `dz > 1.0`）绘制内部遮挡折痕并清理孤点；④ 按头心投影坐标写入确定性像素眼（仅朝向 `0/1/2/6/7`，背面 `3/4/5` 严格无眼，`L351-L363`）。
- **矢状面 2-Bone 腿部 IK 与前向运动学手臂（`tools/build_mannequin_library.py#L368-L397,L513-L549`）**：
  - 腿部恒定骨长：`L_rest = max(4.0, hip_y_base - ankle_y0)`，大腿 `L1_thigh = 0.535 * L_rest`，小腿 `L2_shin = 0.495 * L_rest`（总长 `1.03 * L_rest` 保持站立微屈膝不绷直，`L514-L516`）。
  - `solve_2bone_ik_yz`（`L368-L397`）在矢状面 $(Y, Z)$ 用余弦定理 $\cos\alpha = (L_1^2 + d^2 - L_2^2)/(2 L_1 d)$ 求膝关节，目标距 $d$ 钳位在 $[|L_1-L_2|+0.5,\ (L_1+L_2)\cdot 0.996]$，垂直方向强制朝前 $p_z \ge 0$（`L391-L393`），横向取中点 $k_x = 0.5(\text{hip}_x + \text{ankle}_x)$。
  - **源码事实修正**：手臂（`build_arm`，`L539-L545`）实际采用 **前向运动学（FK）** 而非 IK，通过 `0.75` 帧相位滞后的余弦函数模拟前臂钟摆随动（`L469-L473`）。
- **Richard Williams 8 帧步态表与四档体型（`tools/build_mannequin_library.py#L77-L205,L400-L501`）**：
  - Walk 周期直接编码 8 相离散查找表（`L403-L406`：`WALK_FWD_TABLE`、`WALK_LIFT_TABLE`、`WALK_PITCH_TABLE`、`WALK_BOB_TABLE`），左腿偏移半周期 `pl = (f_idx + 4) % 8`，叠加内收步迹 `walk_foot_x_scale`（`0.72–0.78`）、正背面步幅透视压缩（`front_stride_scale`/`front_lift_scale`）、骨盆横摆 `hip_sway`、躯干前倾 `lean_deg` 与扭转 `twist_deg`。Run 周期改用连续三角曲线 + 腾空增益 `air_boost` 与 `62°–76°` 屈肘（`L476-L500`）；Idle 仅做余弦呼吸起伏与微错脚（`L435-L443`）。
  - 四档实测身高（程序遍历 `walk.png` 全帧验证）：`chibi_32`（`32×32`，实高 `22–25px`，`1×4: 96×54`，`2×4: 104×78`）、`cozy_48`（`48×48`，实高 `31–35px`，`1×4: 128×72`，`2×4: 140×105`）、`studio_64`（`64×64`，`8cacaba` 升级至 `54–59px` 均高 `57.0px`，`1×4: 160×90`，`2×4: 180×135`）、`heroic_128`（`128×128`，实高 `79–87px`，仅 `1×4: 256×144`）。
- **姿卡导出差异（`export_nb3_cards`，`tools/build_mannequin_library.py#L587-L639`）**：
  - 旧版 `1×4` `h0/h1` 卡以包围盒中心水平放置（`centers[k] - fw/2.0`，`L612`），摆臂不对称时会引入微弱 X 偏移；且强行最近邻放大至固定 `2560×1440`（`chibi_32` 的 `2560/96 = 26.67` 为**非整数倍**，产生 `26px`/`27px` 不均匀格宽）。
  - V5 `2×4` 卡保留原始 cell 锚点偏移（`cx2[c_f] - cell//2 + xs.min()`、`rby2[r_f] - foot_cell + ys.min()`，`L634-L635`），并按整数倍 `scale2 = max(8, round(2160/gw2))` 放大输出（`2184×1638` / `2100×1575` / `2160×1620`，`L637-L638`）。

### 3. 虚拟网格无损提取器（`tools/extract_nb3_strip.py`）

- **自动布局识别与分槽 10×10 相位搜索（`L30-L42,L57-L83,L296-L331,L452-L459`）**：
  - `--layout auto` 在宽高比 `< 1.50` 且体型支持 `ARCH_GRID_2X4` 时走 `2×4`，否则走 `1×4`。
  - `1×4`（`find_best_grid_offset`，`L57-L83`）做**全图单次** 10×10 亚像素相位网格搜索（`shifts = -0.45..+0.45` 步长 `0.10`），取每格内部四角 `(0.35, 0.65)` 计算对角 L1 差均值 `mean(|a-b| + |c-d|)` 最小化（`var_score`）。
  - `2×4`（`sample_slot_virtual_grid`，`L296-L331`）升级为 **8 槽各自独立 10×10 相位搜索**（采样角 `(0.38, 0.62)`），有效消除整张 2K 大图跨行/跨列的微弱相位漂移。
- **3×3 内核中值采样与混像素漏色率（`L95-L111,L319-L331`）**：
  - 每虚拟格取 3×3 内核点（`1×4` 为 `0.36/0.50/0.64`，`2×4` 为 `0.40/0.50/0.60`）做逐通道 `np.median` 过滤边缘抗锯齿与 JPEG 振铃；前景格中 9 点相对中值的通道平均绝对偏差 `> 18.0` 的占比定义为 `leak_pct`。
- **`#FF00FF` 抠图、双遍去紫边与连通域剪枝（`L45-L54,L114-L168,L207-L240,L364-L409`）**：
  - 品红阈值分两级：`strong`（`R>155 & B>145 & G<min(R,B)-48`）与 `soft`（`R>135 & B>125 & G<min(R,B)-30 & |R-B|<75`）。先从四条画布边界 BFS 泛洪擦除连通的 `strong|soft` 背景，再**无条件执行 `bg |= strong`**（`L143`，用于挖空双腿/腋下闭合镂空），接着对 1px 轮廓边缘执行 `fringe` 去粉边（`R>105 & B>95 & G<min(R,B)-22 & |R-B|<75`，`L154`）和 4 邻域孤立噪点剔除（`L158-L163`）；`2×4` 路径额外加做第二遍 `pink_speck` 边缘剥离（`R>95 & B>95 & G<min(R,B)-26 & |R-B|<65`，`L373-L374`）。
  - 槽内 8 连通纯 Python BFS 剔除触碰切缝且面积 `< max(45, 0.12*max_area)`（`1×4`）或 `< max(40, 0.12*max_area)` 及 `<=2px` 尘点（`2×4`）的邻帧披风残片。
- **对齐策略演进（`L254-L277` vs `L420-L426`）**：
  - `1×4` 路径已从早期「顶 30% 头轴」改为 **面胸核心带 `38%..70%`** 的中位数 X 居中（`L263-L273`，避免巫师大帽/长发簪劫持水平中心），垂直直接用 `ty = y_min + (foot_y - base_y)`。
  - `2×4` 路径放弃重新居中，改用**直接虚拟格映射** `tx = (vx0 + x_min) - centers[c] + cell//2`、`ty = (vy0 + y_min) - row_base_y[r] + foot_y`（`L421-L422`），完整保留 NB3 生成的原生头颈肩联动。

### 4. 去沸腾稳定器、步态物理 QC 与自动镜像合图（`tools/stabilize_strip.py`、`tools/assemble_sheet.py`）

- **1D 水平核心带模板对齐（`find_core_dx`，`tools/stabilize_strip.py#L152-L189`）**：虽注释称「2D Core-Band Template Alignment」（`L16`），实则仅做 `dy = 0` 的 **1D 水平整数位移搜索**（`dx ∈ [-2, +2]`），截取 `35%..72%` 高度带（注释 `L17` 写 `38%..72%`，代码 `L156-L157` 为 `0.35..0.72`），最小化 `(xor_alpha * 140.0 + sum_overlap_RGB_L1) / union_area + 0.15 * |dx|`。
- **沸腾率与步态物理 QC 公式（`measure_strip_qc`，`tools/stabilize_strip.py#L47-L136`）**：
  - `headPixelBoilPct`（`L89-L107,L135`）：以各帧 `y0` 对齐垂直起伏，截取顶部高度 `round(h0 * neck_rel)`（`ARCH_HEAD_RATIO = {32: 0.50, 48: 0.52, 64: 0.36, 128: 0.30}`，`L39-L44`），与 Frame 1 逐像素比较，在 alpha 并集内凡透明状态变化或 RGB 均值 L1 差 `> 16` 即记为变动像素，取各帧占比均值。文中提到的「`28.38% → 2.96%`」并未硬编码于仓库（属作者外部用例测值）；对仓内主打示例 `samples/restyle_case_cyberpunk/cyber_hacker_walk_SE_8f.png` 实跑 `measure_strip_qc` 得 `headPixelBoilPct = 24.9%`、`hatTipWobblePx = 1.0px`，且 `y0PerFrame = [7,8,6,5,7,8,6,5]`、`y1PerFrame = [60,61,59,57,62,62,60,62]`，触发了 **`floatingFootAlert: true`（`footPlantF8toF1Px = -2`）**——恰是旧版 `--sym-bob` 抬脚缺陷的直接物证。
  - 同步输出 4 项物理指标：`floatingFootAlert`（检测 F4→F5 或 F8→F1 脚跟落地反向上浮）、`bobSpanPx`、`neckShearSpanPx`（`torso_cx - head_cx` 全周期极差，专抓「鸡头锁死」错位）、`minFootSpanPx`（底 4 行跨度，专抓长袍吞腿）。
- **颈部切分与刚性头锁（`--lock-head`，`stabilize_strip.py#L192-L221,L277-L293`、`assemble_sheet.py#L189-L203`）**：
  - `auto_detect_neck_y` 在 `[default_ratio - 0.10, default_ratio + 0.08]`（钳位 `0.24..0.58`）内寻宽窄收缩极小值 `pinch + 0.45 * |y - target_y|`，提取 Frame 1 `0..neck_y` 区域并按每帧 `bob = y0[i] - y0_ref` 垂直贴回。
  - **关键版本转向（v1.3+）**：代码已将 `--lock-head` 与 `--sym-bob` **默认全部关闭**，`assemble_sheet.py#L310-L313` 明确提示仅在 `32/48px` 大帽明显抖动时按需开启 `--lock-head`，严禁在 `studio_64/heroic_128` 滥用以免制造僵硬的「鸡头」断层。
- **自动镜像合图与门禁退出码（`tools/assemble_sheet.py#L65-L118,L217-L384`）**：优先加载 `*_2x4.png`（8 帧），回退 `*_h0.png + *_h1.png`；通过 `flip_strip_cells_h` 逐格水平翻转生成镜像行（`iso8`: `NW←NE, W←E, SW←SE`；`topdown4`: `W←E`；`action2/4`: `SW←SE, NW←NE`）；可输出引擎侧 `.meta.json`，QC 不通过（`clips > 0`、`empty > 0`、`max_wobble > 2.0` 或存在 `floatingFootRows`）时以退出码 `2` 失败（`L306,L383-L384`）。

### 5. 本地交互检视台（`viewer/index.html`）

- **纯零依赖单文件架构**：1,681 行内联 CSS + 原生 JS，启动 `python3 -m http.server 8899` 后异步拉取 7 份本地相对路径 JSON（`L1503-L1511`，`file://` 直开会因 CORS 失败），所有 Canvas 强制 `imageSmoothingEnabled = false` + `image-rendering: pixelated` 整数倍缩放。
- **8 标签与 WASD 俯视沙盒（`L276-L285,L1168-L1260`）**：涵盖母版库（含一键复制 Prompt）、Top-Down 4 向庭院沙盒（`192×160` 逻辑瓦片地图，支持自动巡逻、WASD/方向键与触屏十字键切换 `S/E/N/W` 并在停止时停靠第 3 帧过渡态）、12 格画风×体型全景、64px 3 画风横评、4 体型现代男主实测、4 体型白模对比、8 向/4 向罗盘精检与 14 套日常动作预览。

## 可借鉴模式

1. **「粗格白模约束 + 分槽相位对齐 + 3×3 内核中值」无损像素提取范式**：把 AI 像素图最大的痛点（抗锯齿/混像素/缩放偏移）转化为确定性数字信号处理问题——强制 `>=10×` 虚拟像素块密度，在每个槽位独立做亚像素相位寻优后只采样中心核中值，无需训练 LoRA 即可稳定获得 `0.00%–0.42%` 极低漏色的 1:1 像素精灵（`tools/extract_nb3_strip.py#L296-L331`）。
2. **4 色阶语义编码白模解决 AI 左右肢体歧义**：不用彩绘骨架而用高对比中性灰阶（亮银右肢 / 深灰左肢 / 中灰头腰 / 炭黑深度折痕），既避免色相污染换装结果，又让图像模型在侧面/背面/半周期交替中精确区分左右腿前后关系（`tools/build_mannequin_library.py#L31-L35,L320-L335`）。
3. **单次 `4:3 2×4` 全周期生成替代 `h0+h1` 拼接**：把 8 帧步态塞进单次 2K 前向传播，一举消除两次生成之间的身高漂移、色温漂移与 F4→F5 循环跳变，同时直接减半生成成本（`SKILL.md#L18`、`tools/build_mannequin_library.py#L619-L639`）。
4. **「诚实物理指标 QC」防止视觉自欺**：不止看单帧轮廓或像素沸腾率，而是把 `floatingFootAlert`（脚跟落地 `Δy1 >= 0`）、`neckShearSpanPx`（头胸水平剪切）与 `minFootSpanPx`（长袍遮腿）全部自动化量化并在 CLI 以退出码门禁，直接暴露「为了消灭 1px 抖动反而把脚抬离地面或把头冻僵」的反向优化（`tools/stabilize_strip.py#L47-L136`、`tools/assemble_sheet.py#L306-L314`）。
5. **Pilot Gate + 双通道 Web Relay 技能设计**：通过 4 问收口 + 单朝向试跑闸门 + Mode B 无 API 路径，把高方差多模态生图工作流改造成可中断、可人工审图、跨 Agent 工具与免费网页池通用的稳健 Skill（`SKILL.md#L28-L37`）。

## 坑点与风险（源码实证）

1. **v1.3.1 升级高度不完整，引发跨模块 25% 身高断层**：`8cacaba` 仅把 `mannequins/studio_64/{iso8,topdown4}` 升至 `56–59px`（`foot_y=58`），但 **14 套 `mannequins/actions/*_skeleton.png` 仍停留在旧版 `42–48px`**（如 `uni_chat_skeleton.png` 实测 `43px`，`prompt-templates.md#L149,L156` 仍写 `128×72` 网格），且 `bonusStarters`（`45/47px`）、`samples/{matrix,topdown4,styles,modern_boy}`（`footY: 51`）与 `STARTER_CATALOG.json`（仍指向 `_h0.png` 而非 `_2x4.png`）全部未同步。游戏中若混用 `studio_64` 走路与日常动作，角色会瞬间缩水约 25%。
2. **许可证与文件头存在法律文本错位**：根 `LICENSE#L8,L24` 漏写 `starters/` 与 `*.json`，而 `tools/*.py` 和 `viewer/index.html` 文件头写 `CC0` / `CC0 / MIT`，与 `LICENSE` 声明的 MIT 冲突；`mannequins/actions/` 无生成脚本可复现。
3. **`tools/build_mannequin_library.py` 跨平台必崩、口径混用且会覆写技能目录**：`L687-L688` 硬编码 macOS 字体 `/System/Library/Fonts/STHeiti Medium.ttc`，在 Linux/Windows 上运行必抛 `OSError`；`L25-L29` 直接把输出与 `scratch_qc/` 写回脚本所在仓库根目录；`L384-L385` 的 `min_d` 钳位未同步缩放 `(dy, dz)` 导致 `uy, uz` 非单位化；`L596,L615` 将 `chibi_32` 的 `96×54` 强行拉至 `2560×1440`（`26.67×` 非整数倍）；此外「`>=10×` 实像素/格」口径在源码注释中混用了三种输出宽度分子（`chibi_32` 按导出卡 `2560/96=26.7×`（`L87`）、`studio_64` 与 `heroic_128` 按 NB3 16:9 2K 输出 `2720/160=17.0×` 与 `2720/256=10.6×`（`L149,L182`，实际导出卡 `2560/256` 为 `10.0×`）、`2×4` 按 4:3 2K 宽 `2304` 算而实际导出卡宽为 `2184/2100/2160`（`L90,L121,L152,L637`））。
4. **`tools/extract_nb3_strip.py` 多处边界失效模式与死代码**：
   - **`--ref2` 参数为死代码**：`extract_4_frames#L256-L261` 算出 `ref_boxes` 后直接 `pass`，`extract_8_frames_2x4` 完全未读取 `ref2_path`。
   - **紫色/品红服装被强行挖洞**：`remove_magenta_and_defringe#L143` 无条件执行 `bg |= strong`，任何角色内部 `R>155, B>145, G<min(R,B)-48` 的紫/粉/霓虹像素会被直接抠成透明空洞；双遍去粉边（`L154,L373`）在低对比度轮廓或 JPEG 振铃较重时会啃掉 1px 外描边。
   - **边缘回绕与路径 Bug**：`L146-L148,L159-L162,L368` 使用 `np.roll` 做形态学膨胀，精灵触及画布顶/底边时会跨边污染；`extract_4_frames#L282` 未用 `os.path.abspath`，传裸文件名如 `out.png` 会触发 `os.makedirs("")` 崩溃。
   - **网格尺度敏感与非对称偏移**：假定整图或槽内 `sx = W/gw` 绝对精确，若 NB3 输出出现 1% 缩放漂移或高密度（实测 `samples/matrix/MATRIX_META.json#L95,L127` 中 `heroic_128` 漏色达 `3.66%–3.75%`，已超 `2.5%` 告警线），逐通道中值会合成伪色；`1×4` 路径若角色带极宽单侧武器/披风横跨 `38%..70%` 带，中位数 X 仍会偏心。
5. **`--lock-head` 刚性锁头与自动镜像的艺术限制**：
   - 刚性贴回 Frame 1 头部会冻结自然的转头、帽檐呼吸与长发/马尾摆动，发尾越过 `neck_y` 时会产生明显水平剪切断层；且 `stabilize_strip.py#L288-L292` 清空 `[:neck_y + bob]` 而模板含 `[:neck_y + 1]`，存在 1 行交界重叠/漏缝风险。
   - `assemble_sheet.py#L111-L118` 水平镜像翻转整个 cell，对眼罩、偏分发型、左右手武器/盾牌、非对称披风会直接左右颠倒；`assemble_sheet.py#L363` 的 `--stabilize` 帮助文本仍残存已移除的 `& symmetric bob` 描述。
6. **`viewer/index.html` 的多处陈旧硬编码与 DOM XSS 隐患**：
   - `L570` 的 `NB3_PX_NOTE.studio_64` 仍硬编码旧值 `20.0×`（实际 `160×90` 在 `2560px` 为 `16.0×`）；`L826-L829` 仅预览 `h0/h1` 而不展示 V5 `2×4` 卡；`L1627` 用新 `footY=58` 绘制旧版 `footY=51` 的 `modern_boy` 样例导致红线偏离 7px；`L1608` 在 `styles` 页硬编码 `51` 与旁侧 `58` 白模错位；`L1278` 忽略 `bonusStarters`。
   - 所有卡片渲染均直接拼接模板字符串写入 `.innerHTML`（`L712,L816,L852,L897,L945,L1025,L1069,L1128,L1291,L1318`），虽在纯本地静态 JSON 场景无即时风险，若改造为加载外部/用户自定义目录存在存储型 XSS 风险。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - **衔接 `flow-colab-game-pipeline`**：本仓库的 **Mode B（Web Relay）+ `tools/extract_nb3_strip.py` + `tools/assemble_sheet.py`** 可直接与本地 Google Flow 批量管线对接（零 GCP Gemini API 费用），尤其适合像素 RPG NPC/主角 4 向/8 向行走与待机生产；提取前建议给 `extract_nb3_strip.py` 打两个小补丁（用 `np.pad` 替换 `np.roll`、将 `bg |= strong` 改为仅擦除内部小连通洞以保护紫/品红服饰）。
  - **自定义体型白模**：复用 `tools/build_mannequin_library.py` 的 `PixelZCanvas` + `solve_2bone_ik_yz` 仅需扩展 `ARCHETYPES` 字典并替换 macOS 硬编码字体（改用 `ImageFont.load_default()` 兜底），即可为任意新分辨率/头身比生成零版权 2-Bone IK 白模与 `2×4` 姿卡。
  - **步态物理 QC 独立复用**：`tools/stabilize_strip.py` 中的 `measure_strip_qc()` 不依赖 NB3，可直接作为任何 2D 精灵表生产管线（含 I2V/像素化管线）的自动化回归门禁，检测裁切、抬脚漂移与头颈剪切。
- **关联 Pattern**：[AI 2D 像素角色精灵表、虚拟块格提取与步态物理门禁模式](../patterns/ai-2d-pixel-character-spritesheet-and-anti-boiling-pipeline.md)
