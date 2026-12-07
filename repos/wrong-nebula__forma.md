---
title: "wrong-nebula/forma"
date: 2026-12-04
repo: "wrong-nebula/forma"
commit: "d968380"
tags:
  - rust
  - wasm
  - 3d-modeling
  - csg
  - cad
  - mcp
  - gbnf
  - headless-rendering
summary: "面向 AI Agent 设计的纯 Rust 无头多面体 3D 建模引擎（~1.7 MB native / ~0.8 MB WASM，GPL-3.0-or-later）：以声明式 Forma-Pipe、语义面边选择器、BVH 批处理流形 CSG、CoW 事务回滚、零 GPU 四视图软件渲染与 723-token 四工具 MCP 替代硬表面 bpy 脚本。"
domain: "multimodal"
verdict: "Agent纯Rust硬表面内核，子进程隔GPL3"
summary_en: "Pure-Rust headless polyhedral 3D modeling engine with Forma-Pipe DSL, semantic selectors, BVH CSG, CoW rollback, and 723-token MCP."
visibility: "public"
---

# wrong-nebula/forma

> 仓库地址：https://github.com/wrong-nebula/forma · 审计版本：`wrong-nebula/forma@d968380` · 审计日期：2026-12-04

## 定位与解决的真问题

- **核心定位与目标用户**：为 AI Coding/Modeling Agent（MCP、CLI、WASM Edge、无网沙箱）提供毫秒级、确定性、默认严格水密的**纯代码硬表面多面体 3D 建模内核**，直接产出 `.glb`/`.3mf`/`.stl`/`.obj`/faceted `.step`/`.svg` 工程蓝图与四视图 `.png` 预览。
- **相比常规做法解决的关键痛点**：
  1. **告别重型桌面依赖与 `bpy` 样板膨胀**：用单二进制（native `~1.7–1.8 MB`、static Linux `musl` `~1.3 MB`、`wasm/forma.wasm` `~0.8 MB`）替代 `~953 MB` 的无头 Blender，冷启动从 `~1.3 s` 降至 `~5–17 ms`，12 题基准中位代码量从 `644` token 压缩至 `115` token（`5.60×`）。
  2. **根治拓扑命名脆弱性与非流形破面**：用语义边/面选择器替代脆弱的整数索引，并通过默认 `strict_manifold` 校验 + 事务自动回滚阻断破面流入下游。
  3. **极低 MCP 上下文税**：全部 MCP 接口压缩为 4 个工具（`eval` / `inspect` / `tx` / `export`，总计 `~721–723 o200k tokens`），配合 `inspect(topic=...)` 按需加载专业域文档。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Rust 2021 Workspace（`version = "0.4.3"`，`license = "GPL-3.0-or-later"`，见 `Cargo.toml#L1-L34`）；零运行时外部依赖的 WASM 构建（`forma-3d` npm 包，支持 Cloudflare Workers `workerd`、Edge 与浏览器）；可选 `forma-server` 独立 HTTP/1.1 微服务与 `sandbox/forma.py` 无网沙箱包装器。
- **关键目录树与职责划分**：
  - `crates/forma-core/src/`：核心几何内核（`mesh.rs`、`boolean.rs`、`selector.rs`、`invariants.rs`、`spatial.rs`、`ops.rs`、`primitives.rs`、`render.rs`、`export.rs`、`scene.rs`、`remesh.rs`、`uv.rs`）
  - `crates/forma-lang/src/`：`Forma-Pipe` 词法/语法解析、宏定义 `def`、列表推导与管道求值器（`pipeline.rs`、`compact.rs`）
  - `crates/forma-cli/src/main.rs`：`forma eval / render / draw / spec` 命令行入口
  - `crates/forma-mcp/src/main.rs`：4 工具 stdio JSON-RPC 2.0 MCP 服务器
  - `crates/forma-wasm/src/lib.rs` & `lib/{edge,workerd}.mjs`：零 `node:*` 依赖的 WebAssembly 绑定
  - `grammar/forma_pipe.gbnf` & `SKILL.md`：约束解码 GBNF 语法与内置 Agent Skill

## 核心实现源码级剖析（附文件路径与行号）

1. **BVH 局部化 CSG、坏边四级修复与二分降级批处理**（`crates/forma-core/src/boolean.rs#L924-L1035`、`#L2188-L2270`）：
   - `run_bvh_csg`（`boolean.rs#L924-L994`）先合并双侧材质表与语义 tag，再为 A/B 构建 `TriBvh`；在非 `wasm32` 目标且总三角面 `>= 8,000` 时使用 `std::thread::scope` 双侧并行执行 `process_csg_side`，WASM 下自动退回单线程。
   - `assemble_clean_mesh`（`boolean.rs#L996-L1029`）执行确定性修复流水线：`weld_and_clean(1e-6)` 焊接 → `cancel_opposing_and_dup_tris` 消去反向重叠面 → 若存在坏边则执行 `eliminate_t_junctions(1e-5)` → 若仍存在坏边则调用 `repair_seam_micro_edges` 与 `prune_folded_flaps` → 坏边归零且面数 `> 24` 时运行 `simplify_coplanar_mesh`（`boolean.rs#L1031-L1035`，严格遵守 Edelsbrunner Link Condition `|N(u) ∩ N(v)| == 2` 保体积与流形）。
   - `boolean_batch`（`boolean.rs#L2218-L2270`）把两两 AABB 不相交的刀具按 `MAX_BATCH_TOOLS = 4`、`MAX_BATCH_FACES = 256` 分块打包进一次 BVH CSG；若合批后出现任何坏边或非定向边，`apply_disjoint_group`（`boolean.rs#L2188-L2213`）自动递归二分降级直至顺序单切，防止多孔阵列撕裂大平面。
2. **零 `HashMap` 排序式拓扑不变量与事务自动回滚**（`crates/forma-core/src/invariants.rs#L57-L195`、`crates/forma-core/src/scene.rs#L304-L440`）：
   - `MeshInvariants::compute`（`invariants.rs#L57-L195`）单遍收集有向半边并按 `((u as u64) << 32) | (v as u64)` 原地排序，配合路径压缩并查集（`dsu_find`/`dsu_union`，`invariants.rs#L12-L28`）一次求出水密性、一致绕序、边界边、非流形边、连通分量、有向体积与欧拉亏格 `genus`。
   - `Scene::begin_transaction` / `commit_transaction` / `abort_transaction`（`scene.rs#L304-L343`）同时快照几何部件、标量变量、单位与操作计数（撤销栈上限 64）；`Scene::set_part`（`scene.rs#L397-L440`）先自动纠正负体积绕序，随后在 `strict_manifold == true` 下强制拦截空网格、非流形、NaN 顶点以及体积紧致度低于 `MIN_COMPACTNESS = 1e-9` 的薄片退化体并触发整笔交易回滚。
3. **语义面/边选择器解决拓扑命名问题**（`crates/forma-core/src/selector.rs#L12-L160`）：
   - `FaceSelector`（`selector.rs#L12-L147`）支持方向法向阈值（如 `Top` 对应 `normal.z > 0.7`，`Sides` 对应 `|normal.z| < 0.3`）、包围盒极值（`MaxZ`/`MinZ` 等）、`tag:` 语义标签、`op_id` 血缘、坐标不等式（`z>...`）以及 `And`/`Or`/`Not` 逻辑组合。
   - `EdgeSelector`（`selector.rs#L38-L160`）直接提供 `vertical`、`horizontal`、`top_rim`、`bottom_rim`、`outer_rim`、`sharp`（默认 `35.0°` 二面角）等面向工程语义的边选择，彻底消除 `bpy` 中脆弱的整数索引硬编码。
4. **精确空间查询、零 GPU 四视图软件渲染与导出边界**（`crates/forma-core/src/spatial.rs#L316-L355`、`crates/forma-core/src/render.rs#L455-L508`、`crates/forma-core/src/export.rs#L751-L785`、`#L944-L1033`）：
   - `clearance`（`spatial.rs#L316-L339`）计算两网格精确三角面最小 3D 距离并检测包含型碰撞；`section_z`（`spatial.rs#L342-L355`）使用半开区间 `[z, +inf)` 避免共面水平面重复计数，输出 2D 截面环数、面积与周长。
   - `apply_ssao_and_silhouettes`（`render.rs#L455-L508`）在纯 CPU 软件光栅 `zbuf` 上做 8 邻域深度差检测（`dz > 0.045` 画轮廓线，`dz > 0.0025` 做腔体 SSAO 压暗），再用纯 Rust 手写 Deflate 编码输出 PNG，零 GPU 依赖。
   - `write_step_bytes_with_unit`（`export.rs#L751-L785`）显式声明导出为 `Forma Pure-Rust Faceted Manifold Solid (Planar Faces)`（ISO-10303-21 平面多面体而非 NURBS/解析圆柱）；`write_blend_from_glb_bytes`（`export.rs#L944-L1033`）通过将 `.glb` 写入临时文件再拉起本机 `blender --background --factory-startup --python-expr` 转存 `.blend`。
5. **极简 4 工具 MCP Schema 与按需域文档**（`crates/forma-mcp/src/main.rs#L15-L120`）：
   - `tools_schema`（`main.rs#L15-L66`）将全部 4 个工具（`eval`、`inspect`、`tx`、`export`）连同 `SPEC_PIPE` 内联描述控制在 `~723 o200k tokens`；高级主题（`deform|curves|uv|remesh|scene`）仅在 Agent 调用 `inspect(topic=...)`（`main.rs#L80-L89`）时按需返回。

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - **事务级几何安全网**：`eval(strict=true)` 自动回滚 + 紧凑空间 diff 输出，把 LLM 3D 试错从“盲改崩模”变成“可逆数值闭环”。
  - **批处理布尔自动二分降级**：兼顾多孔板件 1-pass 吞吐与边界擦碰时的 100% 鲁棒性。
  - **自带 `SKILL.md` 的极简工作流设计**：鼓励“单次 `eval` 批量建参 + `_tmp` 局部临时体不污染场景 + 仅末尾渲染一次 `scene: true` 四视图”，大幅削减多轮工具调用浪费。
- **局限、隐含假设与潜在坑点**：
  - **GPL-3.0-or-later 强传染许可**（`Cargo.toml#L21`）：严禁直接静态链接 `forma-core` 或把 `forma.wasm` 打包进闭源商业产品；必须作为独立 CLI / MCP 子进程隔离使用，仅消费导出资产。
  - **非全功能 DCC/CAD**：无骨骼绑定/蒙皮、无动画/NLA、无高到低法线/`EMIT` 贴图烘焙、无复杂着色器节点、无解析曲面 NURBS STEP；`.blend` 导出仍依赖宿主机安装 Blender。
  - **几何容差前提**：通孔切割刀具需比目标厚且拼接实体须重叠约 `0.02` 单位（零厚度贴面易触发共面歧义）；倒角 `bevel(vertical, w)` 必须在 `shell(t)` 之前执行。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - 在硬表面游戏道具、机械配件、建筑灰盒（Blockout）生产中，优先通过 `npx -y forma-3d`（或本机编译 `forma` CLI / `forma-mcp`）快速产出水密 `.glb` + 四视图 `.png` + `clearance`/`section` 校验，再导入 Blender/游戏引擎完成材质深化或烘焙。
  - 将“极简 4 工具 MCP + `inspect(topic)` 渐进展开 + `strict` 事务自动回滚 + `_` 前缀局部临时对象”作为自研 Agent 工具链的标配范式。
- **关联 Pattern**：[游戏可用 3D 角色与道具工程化全链路管线](../patterns/game-ready-3d-character-and-prop-pipeline.md)
