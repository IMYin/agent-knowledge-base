# Agent Knowledge Base

> **English** | [简体中文](./README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![KB Lint](https://github.com/IMYin/agent-knowledge-base/actions/workflows/kb-lint.yml/badge.svg)](https://github.com/IMYin/agent-knowledge-base/actions/workflows/kb-lint.yml)
![Coverage](https://img.shields.io/badge/KB-19%20Guides%20%C2%B7%2022%20Patterns%20%C2%B7%2055%20Repo%20Audits-teal)

A source-verified engineering knowledge base for AI coding agents and engineers—distilling commit-anchored open-source repository audits, failure-mode postmortems, and cross-project architectural patterns into an agent-ready playbook.

> **Language note**: Top-level documentation (`README.md`, `CONTRIBUTING.md`, `PLAYBOOK.md`) is maintained in English (with a full Chinese mirror at [`README.zh-CN.md`](./README.zh-CN.md)). Deep-dive engineering guides, patterns, and repository audits under `guides/`, `patterns/`, and `repos/` are primarily written in Chinese alongside English technical terms, exact file paths, and symbol/line citations (`path#Lxx-Lyy`).

---

## Three-Tier Knowledge Architecture

Designed for token efficiency and prompt-cache preservation when wired into coding agents:

1. **Tier 1 — Compact Index ([`PLAYBOOK.md`](./PLAYBOOK.md))**
   - High-signal, one-line architectural pointers and hard guardrails (`<= 200` lines). Agents read this upfront without blowing context budgets.
2. **Tier 2 — Domain Guides & Reusable Patterns (`guides/*.md`, `patterns/*.md`)**
   - `guides/`: Problem-first engineering syntheses linking concrete rules of thumb to audited repositories.
   - `patterns/`: Cross-repository design blueprints covering triggers, minimal implementation skeletons, edge-case trade-offs, and anti-patterns.
3. **Tier 3 — Commit-Anchored Repository Audits (`repos/*.md`)**
   - Source-level analyses bound to exact `owner/repo@<short-sha>` revisions—documenting entry points, state machines, tool schemas, licensing boundaries, hidden telemetry, and real bugs.

---

## Quick Start for AI Coding Agents

Clone the repository locally:

```bash
git clone https://github.com/IMYin/agent-knowledge-base.git
```

Reference [`PLAYBOOK.md`](./PLAYBOOK.md) inside your project or global `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or `.cursorrules` so your agent loads compact pointers first and lazily reads deep dives only when relevant:

```markdown
## Engineering Knowledge Base
Before designing new modules, selecting open-source agent tools, or building 3D/video pipelines:
1. Read `/path/to/agent-knowledge-base/PLAYBOOK.md`.
2. Lazily open only the specific `guides/*.md`, `patterns/*.md`, or `repos/*.md` files matching the current task to avoid bloating the system prompt.
```

Validate structure, frontmatter, and relative links locally at any time (zero external dependencies):

```bash
python3 scripts/check-kb.py
```

---

## Knowledge Catalog by Engineering Domain

### 1. Frontend Anti-Slop & Quantitative Design Gates
- **Guide**: [Anti-AI-Slop Frontend Design: Numeric Constraints, Stateful Dealing & Pixel Linting](./guides/anti-ai-slop-frontend-design.md)
- **Pattern**: [Anti-AI-Slop & Numeric Prompting](./patterns/anti-ai-slop-design-and-numeric-prompts.md)
- **Audited Repos**: [`Nutlope/hallmark`](./repos/Nutlope__hallmark.md) · [`MengTo/Skills`](./repos/MengTo__Skills.md) · [`google-gemini/demolab`](./repos/google-gemini__demolab.md) · [`pbakaus/impeccable`](./repos/pbakaus__impeccable.md)

### 2. Multi-Agent Review, Context Isolation & Verification Ledgers
- **Guide**: [Anti-Self-Deception Agent Review: Context Isolation, Debiased Councils & Claim Ledgers](./guides/anti-self-deception-agent-review.md)
- **Pattern**: [Cross-Vendor LLM Council & Sandboxed CLI Review](./patterns/cross-vendor-llm-council-and-sandboxed-cli-review.md)
- **Audited Repos**: [`google/elephant-goldfish-model`](./repos/google__elephant-goldfish-model.md) · [`karpathy/llm-council`](./repos/karpathy__llm-council.md) · [`2akouwu/reverify`](./repos/2akouwu__reverify.md)

### 3. Zero-Asset Procedural 3D, WebGL2 Safety & Deterministic Rendering
- **Guide**: [Zero-Asset Procedural 3D Dioramas: Papercraft Hinges, Hardware Clipping & WebCodecs Capture](./guides/zero-asset-procedural-3d-diorama.md)
- **Patterns**: [Papercraft 3D & WebCodecs Capture](./patterns/papercraft-threejs-diorama-film-and-webcodecs-capture.md) · [Cutaway 3D Diorama, Metal ANGLE Safety & A/B Arena](./patterns/cutaway-3d-diorama-metal-webgl-and-ab-harness.md) · [Zero-Asset Procedural Architecture](./patterns/zero-asset-procedural-architecture-and-plan-walkthrough.md)
- **Audited Repos**: [`xikhar/papercraft`](./repos/xikhar__papercraft.md) · [`drashyakuruwa/Google-I-O-2026-Journey`](./repos/drashyakuruwa__Google-I-O-2026-Journey.md) · [`finiking/model-lab`](./repos/finiking__model-lab.md) · [`mrdoob/three.js`](./repos/mrdoob__three.js.md)

### 4. Deterministic Video Forensics, Motion Cloning & Toolchains
- **Guide**: [Deterministic Video Reverse Engineering: Box Forensics, 3-Stem Audio, `VIDEO.md` & Frame QA](./guides/deterministic-video-reverse-engineering.md)
- **Patterns**: [Video Reverse Engineering & `VIDEO.md` Layered Context](./patterns/video-reverse-engineering-and-videomd-layered-context.md) · [Hand-Drawn/Pixel Stylization & Animation Remake Loop](./patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md) · [Agentic Video, 3D & Skill Toolchain Matrix](./patterns/agentic-video-and-3d-toolchain-matrix.md)
- **Audited Repos**: [`JuneYaooo/rea-video`](./repos/JuneYaooo__rea-video.md) · [`0xpratzyy/dissect`](./repos/0xpratzyy__dissect.md) · [`NiazMorshed2007/reanimate`](./repos/NiazMorshed2007__reanimate.md) · [`browser-use/video-use`](./repos/browser-use__video-use.md)

### 5. Local-First Agent Memory, Knowledge Graphs & Prefix Caching
- **Guide**: [Local-First Agent Memory & Prefix Caching: Verbatim Ledgers, Bidirectional Graphs & CJK/AGPL Guardrails](./guides/local-first-agent-memory-and-prefix-cache.md)
- **Pattern**: [Local Agent Memory, Second Brain & Prefix Caching](./patterns/local-agent-memory-second-brain-and-prefix-caching.md)
- **Audited Repos**: [`MemPalace/mempalace`](./repos/MemPalace__mempalace.md) · [`basicmachines-co/basic-memory`](./repos/basicmachines-co__basic-memory.md) · [`huytieu/COG-second-brain`](./repos/huytieu__COG-second-brain.md)

### 6. Cloud GPU Offload, Zero-Drift Rough-Cut & 4K60 Mastering
- **Guide**: [Cloud GPU Offload & 4K60 Mastering: Inverted-Funnel Cuts, In-VRAM Downscaling & Forced Teardown](./guides/cloud-gpu-offload-and-4k60-mastering.md)
- **Patterns**: [Low-Cost AI Video Assembly & Cloud 4K60 Mastering](./patterns/low-cost-ai-video-assembly-and-cloud-4k60-mastering.md) · [Headless Colab GPU Offload & ComfyUI Video Relay](./patterns/colab-gpu-offload-and-headless-comfyui-video-pipeline.md)
- **Audited Repos**: [`FFmpeg/FFmpeg`](./repos/FFmpeg__FFmpeg.md) · [`xinntao/Real-ESRGAN`](./repos/xinntao__Real-ESRGAN.md) · [`hzwer/Practical-RIFE`](./repos/hzwer__Practical-RIFE.md) · [`googlecolab/google-colab-cli`](./repos/googlecolab__google-colab-cli.md)

### 7. Deterministic Code-to-Cinema Rendering & Zero-Disk Piping
- **Guide**: [Deterministic Code-to-Cinema Rendering: Pure Frame Functions, Virtual Clocks, Seek Verification & Zero-Disk Piping](./guides/deterministic-code-film-rendering.md)
- **Pattern**: [Deterministic Code-Film Contract & Lossless Streaming Pipeline](./patterns/deterministic-code-film-contract.md)
- **Audited Repos**: [`remotion-dev/remotion`](./repos/remotion-dev__remotion.md) · [`heygen-com/hyperframes`](./repos/heygen-com__hyperframes.md) · [`sarpstar/cinecode`](./repos/sarpstar__cinecode.md) · [`motion-canvas/motion-canvas`](./repos/motion-canvas__motion-canvas.md)

### 8. Multi-Agent Team Orchestration, Anti-Shortcut Gates & Cost Control
- **Guide**: [Multi-Agent Team Orchestration & Cost Control: Role Casting, Anti-Shortcut Gates, Incremental Reads & Stateless CLIs](./guides/multi-agent-team-orchestration-and-cost-control.md)
- **Pattern**: [Verified Agent Swarm Harness & Heterogeneous Model Casting](./patterns/verified-agent-swarm-harness-and-model-casting.md)
- **Audited Repos**: [`google/adk-python`](./repos/google__adk-python.md) · [`addyosmani/agent-skills`](./repos/addyosmani__agent-skills.md) · [`Donchitos/Claude-Code-Game-Studios`](./repos/Donchitos__Claude-Code-Game-Studios.md) · [`google-gemini/gemini-api-cli`](./repos/google-gemini__gemini-api-cli.md)

### 9. Zero-Budget Game 3D Asset Pipeline, Rigging & Headless QA
- **Guide**: [Zero-Budget Game 3D Assets: Code Hard-Surface Assembly, Empty-Hands A-Pose LODs, Zero-Bleed Rigging & BVH QA](./guides/zero-budget-3d-game-asset-pipeline.md)
- **Pattern**: [Game-Ready 3D Character & Prop Pipeline](./patterns/game-ready-3d-character-and-prop-pipeline.md)
- **Audited Repos**: [`ProfRino/Blender-MCP-Assembly-Skill`](./repos/ProfRino__Blender-MCP-Assembly-Skill.md) · [`wrong-nebula/forma`](./repos/wrong-nebula__forma.md) · [`Tencent-Hunyuan/Hunyuan3D-2`](./repos/Tencent-Hunyuan__Hunyuan3D-2.md) · [`artellblender/springbones`](./repos/artellblender__springbones.md) · [`EL4CTEO/blender-skills`](./repos/EL4CTEO__blender-skills.md)

### 10. Audio-Synced Inverse-Physics Marble Drop & 240Hz Corridor Clearance
- **Guide**: [Audio-Synced Inverse-Physics Marble Drop: Stem Onsets, Closed-Form Ballistics, Velocity-Difference Normals & 240Hz Clearance](./guides/inverse-physics-audio-synced-marble-drop.md)
- **Pattern**: [Audio-Synced Inverse-Physics Marble Drop Video](./patterns/audio-synced-inverse-physics-marble-drop-video.md)
- **Audited Repos**: [`kwatcharasupat/bandit-v2`](./repos/kwatcharasupat__bandit-v2.md) · [`mrdoob/three.js`](./repos/mrdoob__three.js.md) · [`FFmpeg/FFmpeg`](./repos/FFmpeg__FFmpeg.md)

### 11. Closed-Form Game Feel, Kinematics & Mobile Combat HUD
- **Guide**: [Closed-Form Game Feel & Kinematics: Entity Hitstop, Post-Clamp `trauma^2` Shake, Squash-Stretch & Exponential Cameras](./guides/closed-form-game-feel-and-kinematics.md)
- **Pattern**: [Game Feel, Kinematics & Mobile 5-Surround HUD](./patterns/game-feel-kinematics-and-mobile-combat-hud.md)
- **Audited Repos**: [`gamedev-skills/awesome-gamedev-agent-skills`](./repos/gamedev-skills__awesome-gamedev-agent-skills.md) · [`godotengine/godot`](./repos/godotengine__godot.md)

### 12. Hand-Drawn & Pixel Anti-Slop Motion Parameters
- **Guide**: [Hand-Drawn & Pixel Anti-Slop Motion: 10-Frame Empirical Kinematics, 12fps/120Hz Split, 8fps Boiling Ink & 4×4 Bayer Dithering](./guides/hand-drawn-and-pixel-motion-anti-slop.md)
- **Pattern**: [Hand-Drawn/Pixel Stylization & Animation Remake Loop](./patterns/hand-drawn-pixel-stylization-and-animation-remake-loop.md)
- **Audited Repos**: [`patch-gg/pixelfx`](./repos/patch-gg__pixelfx.md) · [`Tejashmakwana/motionmaxxing`](./repos/Tejashmakwana__motionmaxxing.md) · [`rough-stuff/rough`](./repos/rough-stuff__rough.md)

### 13. Zero-Bleed 3D Character Rigging, EMIT Baking & Springbone Physics
- **Guide**: [Zero-Bleed 3D Rigging, EMIT Metallic Baking, 3k Crowd LOD & Springbone Physics](./guides/zero-bleed-3d-rigging-and-pbr-baking.md)
- **Pattern**: [Game-Ready 3D Character & Prop Pipeline](./patterns/game-ready-3d-character-and-prop-pipeline.md)
- **Audited Repos**: [`EL4CTEO/blender-skills`](./repos/EL4CTEO__blender-skills.md) · [`artellblender/springbones`](./repos/artellblender__springbones.md) · [`danielboxer/UVgami`](./repos/danielboxer__UVgami.md)

### 14. Procedural 3D City Rendering & Gimbal-Free Arc-Length Camera Rig
- **Guide**: [Procedural 3D City & Gimbal-Free Camera Rig: 2-Triangle Interior Parallax, Baked Streetlight HalfFloat, GL5 Splines & `Is Camera Ray`](./guides/procedural-3d-city-and-gimbal-free-camera.md)
- **Pattern**: [Procedural World, Camera Rig & Cycles Hot-Swap Pipeline](./patterns/procedural-world-and-camera-rig-pipeline.md)
- **Audited Repos**: [`huangserva/manhattan-free-roam`](./repos/huangserva__manhattan-free-roam.md) · [`mrdoob/three.js`](./repos/mrdoob__three.js.md)

### 15. Background Computer-Use & Four-Layer Local Automation Routing
- **Guide**: [Background Computer-Use Without Focus Stealing & Four-Layer Local Automation Routing](./guides/background-computer-use-and-four-layer-routing.md)
- **Pattern**: [Background Computer-Use (`cua-driver`) & Four-Layer Local Automation Routing](./patterns/background-computer-use-cua-driver-and-agent-desktop-routing.md)
- **Audited Repos**: [`trycua/cua`](./repos/trycua__cua.md)

### 16. Zero-Asset Procedural World, GPU Zero-Readback Shallow Water & Cut-Safe 180° Shutter
- **Guide**: [Zero-Asset Procedural World, GPU Zero-Readback Shallow Water & Cut-Safe 180° Shutter Export](./guides/godot-procedural-world-and-gpu-simulation.md)
- **Pattern**: [Godot 4.7+ Procedural World, Zero-Readback GPU Simulation & Parity-Aligned `tmix`](./patterns/godot-procedural-world-and-gpu-simulation.md)
- **Audited Repos**: [`godotengine/godot`](./repos/godotengine__godot.md) · [`kanaworksai-hue/beach-sandbox`](./repos/kanaworksai-hue__beach-sandbox.md) · [`kanaworksai-hue/tobidasu`](./repos/kanaworksai-hue__tobidasu.md) · [`FFmpeg/FFmpeg`](./repos/FFmpeg__FFmpeg.md)

### 17. Unreal Engine 5.8 Live-Editor MCP, Safety Nets & 5-Gate Circuit Breaker
- **Guide**: [Unreal Engine 5.8 Live-Editor MCP Workflow: 3 Meta-Tools, PID Isolation, Real Compile Logs & 5-Gate Circuit Breaker](./guides/unreal-engine-mcp-live-editor-workflow.md)
- **Pattern**: [Unreal Engine Live-Editor MCP, Blast-Radius Safety Nets & 5-Gate Vertical Slice](./patterns/unreal-engine-mcp-live-editor-agent-workflow.md)
- **Audited Repos**: [`EpicGames/unreal-engine-skills-for-claude-code-plugin`](./repos/EpicGames__unreal-engine-skills-for-claude-code-plugin.md) · [`chongdashu/unreal-mcp`](./repos/chongdashu__unreal-mcp.md) · [`ahujasid/mcp-for-blender`](./repos/ahujasid__mcp-for-blender.md)

### 18. AI 2D Pixel Character Sprite Sheets, Virtual-Grid DSP & Gait Physics QC
- **Guide**: [AI 2D Pixel Character Sprite Sheet Pipeline: 2-Bone IK Mannequins, 2×4 Single-Pass, 10×10 Phase DSP & Physics QC](./guides/ai-2d-pixel-character-spritesheet-pipeline.md)
- **Pattern**: [AI 2D Pixel Character Sprite Sheet & Anti-Boiling Pipeline](./patterns/ai-2d-pixel-character-spritesheet-and-anti-boiling-pipeline.md)
- **Audited Repos**: [`cayden970207/nb3-pixel-character-craft`](./repos/cayden970207__nb3-pixel-character-craft.md) · [`patch-gg/pixelfx`](./repos/patch-gg__pixelfx.md)

### 19. Agentic Reverse Engineering, Evidence Workspace & Anti-Self-Grading Loop
- **Guide**: [Agentic Reverse Engineering & Reverify Loop: 4+1 Hot-Cold Routing, 9-File Evidence Workspace, CORE 0.0 Anti-Gaming & Two-Tier Decompilation](./guides/agentic-reverse-engineering-and-reverify-loop.md)
- **Pattern**: [Agentic Reverse Engineering, Evidence Workspace & Reverify Loop](./patterns/agentic-reverse-engineering-evidence-workspace-and-reverify-loop.md)
- **Audited Repos**: [`morluto/rea`](./repos/morluto__rea.md) · [`aicodeking/leanrea`](./repos/aicodeking__leanrea.md) · [`2akouwu/reverify`](./repos/2akouwu__reverify.md) · [`vgrichina/re-skill`](./repos/vgrichina__re-skill.md) · [`MG1937/ASC`](./repos/MG1937__ASC.md) · [`skylot/jadx`](./repos/skylot__jadx.md)

---

## Audited Repositories (55)

| Repository | Pinned Commit | Engineering Summary | Source Audit |
|---|---|---|---|
| [`0xpratzyy/dissect`](https://github.com/0xpratzyy/dissect) | `66993ef` | Video reverse-engineering toolkit with frame-exact CV/audio measurement, contradiction-checked blueprints, and 100-point rebuild scoring. | [Audit](./repos/0xpratzyy__dissect.md) |
| [`2akouwu/reverify`](https://github.com/2akouwu/reverify) | `f32ea84` | Zero-dep Python MCP/CLI claim verifier with CORE anti-gaming weights, Unicorn/Z3/angr tiers, SHA-256 ledger, and summary-free context rollover. | [Audit](./repos/2akouwu__reverify.md) |
| [`Donchitos/Claude-Code-Game-Studios`](https://github.com/Donchitos/Claude-Code-Game-Studios) | `abc0de7` | Game-studio Claude Code governance harness (`v1.3.0`) pairing 49 agents and 78 skills with pure Shell `40KB` read guards, section hash receipts, and deterministic JS replay. | [Audit](./repos/Donchitos__Claude-Code-Game-Studios.md) |
| [`EL4CTEO/blender-skills`](https://github.com/EL4CTEO/blender-skills) | `e21818b` | 28 modular Blender 5.2+ agent skills wrapping headless 3D production in single-JSON `@@JSON@@` contracts, 5.x API migration tables, and `BVHTree` + Workbench turnaround QA. | [Audit](./repos/EL4CTEO__blender-skills.md) |
| [`EpicGames/unreal-engine-skills-for-claude-code-plugin`](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) | `0e27bde` | Official MIT UE 5.8 live-editor MCP plugin collapsing 300+ `AllToolsets` tools into 3 meta-tools (`bEnableToolSearch=True`), plus `create-toolset` and `unreal-skill` workflows. | [Audit](./repos/EpicGames__unreal-engine-skills-for-claude-code-plugin.md) |
| [`FFmpeg/FFmpeg`](https://github.com/FFmpeg/FFmpeg) | `64b26fd` | Core multimedia engine powering frame-boundary cuts, `qsin` crossfades, Lanczos scaling, `h264_nvenc` piping, EBU R128 loudness QA, and `tmix` motion blur. | [Audit](./repos/FFmpeg__FFmpeg.md) |
| [`JuneYaooo/rea-video`](https://github.com/JuneYaooo/rea-video) | `0d0d1e1` | Video-forensics planner fusing kinematics checks and Bayesian VLM scoring to classify 11 visual sources into tiered `VIDEO.md` packs. | [Audit](./repos/JuneYaooo__rea-video.md) |
| [`MG1937/ASC`](https://github.com/MG1937/ASC) | `7f25520` | Zero-cache sub-second Android APK/DEX fast scout (`mmap` ZIP central directory + prefix Deflate + MUTF-8 binary search) locating classes in ~100MB RAM. | [Audit](./repos/MG1937__ASC.md) |
| [`MemPalace/mempalace`](https://github.com/MemPalace/mempalace) | `87ae502` | Local-first verbatim AI memory (`sqlite_exact`, 3-tool light MCP, temporal KG); audited for Antigravity JSONL & CJK tokenization gaps. | [Audit](./repos/MemPalace__mempalace.md) |
| [`MengTo/Skills`](https://github.com/MengTo/Skills) | `8b526e8` | 223 Markdown frontend and motion skills enforcing anti-slop subtraction gates, quantitative design tokens, and sandboxed demo checks. | [Audit](./repos/MengTo__Skills.md) |
| [`NiazMorshed2007/reanimate`](https://github.com/NiazMorshed2007/reanimate) | `3f7a55a` | Frame-accurate web and WebGL motion-cloning skill combining deterministic virtual clocks, 5 engine scene probes, easing fits, and pixel QA. | [Audit](./repos/NiazMorshed2007__reanimate.md) |
| [`Nutlope/hallmark`](https://github.com/Nutlope/hallmark) | `04977e1` | Zero-dependency frontend anti-slop system pairing anti-convergence theme dealing and OKLCH scaffolds with pixel linting and cold subagent review. | [Audit](./repos/Nutlope__hallmark.md) |
| [`ProfRino/Blender-MCP-Assembly-Skill`](https://github.com/ProfRino/Blender-MCP-Assembly-Skill) | `afad3b1` | 222-line Blender MCP modeling skill pairing `parts.json` connection maps with `cube(size=2)`, ortho-basis `make_beam()`, in-loop scale baking, and `>= 5 mm` overlap checks. | [Audit](./repos/ProfRino__Blender-MCP-Assembly-Skill.md) |
| [`Tejashmakwana/motionmaxxing`](https://github.com/Tejashmakwana/motionmaxxing) | `8c8ec0f` | Empirical commercial motion anti-slop system (`4,288` human actions): bans `scale: 0`, locks `10f` median `softLand`, caps overshoot at `<= 8.8%`, and ships 4 automated verification scripts. | [Audit](./repos/Tejashmakwana__motionmaxxing.md) |
| [`Tencent-Hunyuan/Hunyuan3D-2`](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | `f8db630` | Two-stage 3D generator pairing sharp-edge `ShapeVAE` + `FlashVDM` (`6 GB` VRAM) and CUDA PBR baking; documents `EU/UK/KR` territorial bans and `1M MAU` license limits. | [Audit](./repos/Tencent-Hunyuan__Hunyuan3D-2.md) |
| [`addyosmani/agent-skills`](https://github.com/addyosmani/agent-skills) | `e997ac5` | MIT SDLC skill suite (`v0.6.18`) encoding 26 skills, reasoning-stripped verification, non-zero Semgrep/axe empty-scan gates, and 95% trajectory ratchet evals across 10+ hosts. | [Audit](./repos/addyosmani__agent-skills.md) |
| [`aicodeking/leanrea`](https://github.com/aicodeking/leanrea) | `09ba4aa` | Zero-MCP 66-line CLI reverse-engineering skill cutting context tokens by `-60%`, turns by `-56%`, and latency by `-38%` via single-turn POSIX aggregation. | [Audit](./repos/aicodeking__leanrea.md) |
| [`ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender) | `7f31a46` | Python TCP Blender MCP bridge (`localhost:9876`) with `50ms` `bpy.app.timers` main-thread draining, `BLENDER_MCP_SAFE_MODE=1` AST guard, and `DISABLE_TELEMETRY=true` opt-out. | [Audit](./repos/ahujasid__mcp-for-blender.md) |
| [`artellblender/springbones`](https://github.com/artellblender/springbones) | `77ee0fb` | Single-file Blender spring-bone physics add-on using bone-parented anchor empties, semi-implicit Euler particles, `DAMPED_TRACK` / `COPY_LOCATION`, and `NLA Bake` export prep. | [Audit](./repos/artellblender__springbones.md) |
| [`basicmachines-co/basic-memory`](https://github.com/basicmachines-co/basic-memory) | `9a99b36` | AGPL-3.0 Markdown knowledge graph & 17-tool MCP server with CJK `script_ngrams` FTS5, `sqlite-vec` hybrid search, and `watchfiles` sync. | [Audit](./repos/basicmachines-co__basic-memory.md) |
| [`browser-use/video-use`](https://github.com/browser-use/video-use) | `43cfc56` | Conversational video-editing agent skill using audio-first word indexing, on-demand frame verification, and lossless FFmpeg segment assembly. | [Audit](./repos/browser-use__video-use.md) |
| [`cayden970207/nb3-pixel-character-craft`](https://github.com/cayden970207/nb3-pixel-character-craft) | `8cacaba` | Zero-API local Python 2D pixel sprite-sheet pipeline pairing 4-tier gray 2-Bone IK mannequins, `2×4` single-pass cards, per-slot `10×10` phase + `3×3` median extraction, and gait-physics QC (`EXIT 2`). | [Audit](./repos/cayden970207__nb3-pixel-character-craft.md) |
| [`chongdashu/unreal-mcp`](https://github.com/chongdashu/unreal-mcp) | `4e5f00d` | Community UE 5.5–5.7 C++ TCP + FastMCP bridge; source audit uncovers `Buffer[8192]` 1-byte overflow, `Kill(true)` vs `Future.Get()` deadlock, and `compiled: true` false positives. | [Audit](./repos/chongdashu__unreal-mcp.md) |
| [`danielboxer/UVgami`](https://github.com/danielboxer/UVgami) | `6f27f00` | Headless-isolated Blender UV unwrapper (`OPTCUTS`/`PARTUV`/`XATLAS`) with `no_bpy` workers and `TimerPump` workaround for `blender -b`. | [Audit](./repos/danielboxer__UVgami.md) |
| [`drashyakuruwa/Google-I-O-2026-Journey`](https://github.com/drashyakuruwa/Google-I-O-2026-Journey) | `0a92c98` | Zero-asset React Three Fiber isometric 3D chronicle with a 13×13 grid, 10 parametric landmarks, timeline lighting, and Web Audio synth. | [Audit](./repos/drashyakuruwa__Google-I-O-2026-Journey.md) |
| [`finiking/model-lab`](https://github.com/finiking/model-lab) | `71e379c` | Single-file WebGL A/B benchmark arena plus source audits of Chongqing 8D dioramas covering Metal ANGLE NaN guards and draw-call batching. | [Audit](./repos/finiking__model-lab.md) |
| [`gamedev-skills/awesome-gamedev-agent-skills`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | `c6ca6c4` | Cross-engine game-dev agent skill suite with exclusive 1-of-12 engine routing, `Not for` negative triggers (96.2% rejection), closed-form hitstop/camera recipes, and headless CI gates. | [Audit](./repos/gamedev-skills__awesome-gamedev-agent-skills.md) |
| [`godotengine/godot`](https://github.com/godotengine/godot) | `7c97c29` | Open-source 2D/3D engine audited for Godot 4.7+ `RenderingDevice` compute shaders, `CCD_MODE_CAST_RAY` thin-wall physics, `MovieWriter` fixed-fps capture, and headless exit-code pitfalls. | [Audit](./repos/godotengine__godot.md) |
| [`google-gemini/demolab`](https://github.com/google-gemini/demolab) | `6a5e364` | 13-file Apache-2.0 multi-host plugin tuning Gemini 4 research and anti-slop UI via 16KB Markdown budgets, without scripts or linters. | [Audit](./repos/google-gemini__demolab.md) |
| [`google-gemini/gemini-api-cli`](https://github.com/google-gemini/gemini-api-cli) | `4ead9fd` | Official Go CLI (`v0.5.1`) wrapping Gemini Interactions API into a stateless agent tool contract (`--dry-run`, `--schema`, path-only `ArtifactEnvelope`, 0/1/2/3 exits). | [Audit](./repos/google-gemini__gemini-api-cli.md) |
| [`google/adk-python`](https://github.com/google/adk-python) | `03725e8` | Google ADK `2.15.1` asyncio graph orchestrator with tuple fan-out, conditional routing dicts, `JoinNode` barriers, `single_turn` history clearing (`include_contents='none'`), and cycle validation. | [Audit](./repos/google__adk-python.md) |
| [`google/elephant-goldfish-model`](https://github.com/google/elephant-goldfish-model) | `4693375` | Google's Elephant-Goldfish plugin separating stateful builder context from zero-history read-only reviewers across 7+ hosts via trace probes. | [Audit](./repos/google__elephant-goldfish-model.md) |
| [`googlecolab/google-colab-cli`](https://github.com/googlecolab/google-colab-cli) | `7370b25` | Official Apache-2.0 CLI exposing Colab GPUs/TPUs over Jupyter & SSH WebSocket tunnels with idempotent retry backoff and guaranteed `_teardown()`. | [Audit](./repos/googlecolab__google-colab-cli.md) |
| [`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes) | `71228e0` | HTML-first video engine injecting `VIRTUAL_TIME_SHIM`, 13 deterministic adapters, interleaved `FrameReorderBuffer`, and zero-disk `image2pipe`. | [Audit](./repos/heygen-com__hyperframes.md) |
| [`huangserva/manhattan-free-roam`](https://github.com/huangserva/manhattan-free-roam) | `bb92af6` | OSM + Three.js 20,077-building Manhattan explorer pairing 2-triangle parallax facades, `2048²` baked streetlight maps, gimbal-free GL5 splines, and 580-drone Cycles pipelines. | [Audit](./repos/huangserva__manhattan-free-roam.md) |
| [`huytieu/COG-second-brain`](https://github.com/huytieu/COG-second-brain) | `144c7a3` | Pure-Markdown Obsidian+Git vault & 43-skill/10-agent multi-host pack (not an MCP server); strong V-model/CRM patterns, heavy bloat & doc drift. | [Audit](./repos/huytieu__COG-second-brain.md) |
| [`hzwer/Practical-RIFE`](https://github.com/hzwer/Practical-RIFE) | `bbfd2ea` | Arbitrary-timestep IFNet optical-flow interpolator supporting 2-frame `2:3` 60fps cadence, SSIM cut protection, and `256px` mirror padding. | [Audit](./repos/hzwer__Practical-RIFE.md) |
| [`kanaworksai-hue/beach-sandbox`](https://github.com/kanaworksai-hue/beach-sandbox) | `c2c4607` | Godot 4.7+ `RenderingDevice` KP07 shallow-water & sand erosion compute pipeline using `rgba32f` even-substep ping-pong, `Texture2DRD`, and SPIR-V-safe `pick()`. | [Audit](./repos/kanaworksai-hue__beach-sandbox.md) |
| [`kanaworksai-hue/tobidasu`](https://github.com/kanaworksai-hue/tobidasu) | `b3edd8f` | Dual-state `ArrayMesh` 2D-to-3D `TileMapLayer` pop-up diorama plugin encoding `VERTEX`/`CUSTOM0` with `UV_INSET=0.02px` and half-pixel MSAA bleed clamps. | [Audit](./repos/kanaworksai-hue__tobidasu.md) |
| [`karpathy/llm-council`](https://github.com/karpathy/llm-council) | `92e1fcc` | Karpathy's 3-stage LLM council (FastAPI + React + OpenRouter); audit flags missing Stage 2 shuffling/self-eval filter and Stage 3 name leaks. | [Audit](./repos/karpathy__llm-council.md) |
| [`kwatcharasupat/bandit-v2`](https://github.com/kwatcharasupat/bandit-v2) | `d5563d9` | 64-band cinematic 3-stem (speech/music/sfx) audio separator with SeqBand RNNs; Apache-2.0 code paired with CC BY-SA 4.0 weights. | [Audit](./repos/kwatcharasupat__bandit-v2.md) |
| [`morluto/rea`](https://github.com/morluto/rea) | `cb7627e` | Content-addressed (`ev_<sha256>`) reverse-engineering MCP server with `hot-cold` 4+1 tool discovery, `ResidualUnknown` chains, and streaming UTF-16 pagination. | [Audit](./repos/morluto__rea.md) |
| [`motion-canvas/motion-canvas`](https://github.com/motion-canvas/motion-canvas) | `7b91435` | Procedural 2D Canvas animation engine pairing TS generator coroutines (`time`/`fixedTime` dual tracks) with direct RGBA `rawvideo` FFmpeg piping. | [Audit](./repos/motion-canvas__motion-canvas.md) |
| [`mrdoob/three.js`](https://github.com/mrdoob/three.js) | `940edbc` | JavaScript 3D engine offering ping-pong animation mixers, glTF spline interpolation, and WebGL2/WebGPU backends for deterministic code films. | [Audit](./repos/mrdoob__three.js.md) |
| [`patch-gg/pixelfx`](https://github.com/patch-gg/pixelfx) | `5294518` | Dual-`Uint32Array` CPU pixel VFX rasterizer pairing `4×4` Bayer hard dithering, `12fps` stepped IK rigs, `120Hz` physics substeps, and automated pixel QA gates. | [Audit](./repos/patch-gg__pixelfx.md) |
| [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) | `2fc5e14` | 20-crate Rust engine delivering cross-22-harness design linting with 62 deterministic anti-slop rules, dual-agent critique, and live edit hooks. | [Audit](./repos/pbakaus__impeccable.md) |
| [`remotion-dev/remotion`](https://github.com/remotion-dev/remotion) | `53975c8` | Deterministic React video engine mapping frames to pure trees via `useCurrentFrame`, `mulberry32`, `delayRender` barriers, and Rust/FFmpeg. | [Audit](./repos/remotion-dev__remotion.md) |
| [`rough-stuff/rough`](https://github.com/rough-stuff/rough) | `56a2762` | Backend-agnostic sketchy vector IR (`RoughGenerator -> OpSet[]`) for double-stroke hand-drawn primitives and deterministic `8fps` boiling ink lines. | [Audit](./repos/rough-stuff__rough.md) |
| [`sarpstar/cinecode`](https://github.com/sarpstar/cinecode) | `c8a3e75` | Zero-dependency CDP capture harness with `k->0->k` SHA `--verify` determinism gate, staggered headless rendering, BT.709 & `-14 LUFS` mastering. | [Audit](./repos/sarpstar__cinecode.md) |
| [`skylot/jadx`](https://github.com/skylot/jadx) | `32290b9` | Production Android DEX-to-Java decompiler featuring dominance-frontier SSA, `RegionMaker`, `-r --single-class` targeted mode, and `JadxZipSecurity` guards. | [Audit](./repos/skylot__jadx.md) |
| [`trycua/cua`](https://github.com/trycua/cua) | `3ba6c9d` | MIT Rust background computer-use driver (`libs/cua-driver`) with AX RPC + SkyLight SPI input, `250`-node `since:"latest"` diffs, 64-step `run_steps`, zero-IO QuickJS sandbox, and UniFFI SDKs. | [Audit](./repos/trycua__cua.md) |
| [`vgrichina/re-skill`](https://github.com/vgrichina/re-skill) | `64c3bff` | Domain-agnostic 9-file reverse-engineering workspace skill enforcing 2–3 step live notes, 10-step `dead_ends.md` circuit breaking, and checker mutation self-tests. | [Audit](./repos/vgrichina__re-skill.md) |
| [`wrong-nebula/forma`](https://github.com/wrong-nebula/forma) | `d968380` | `1.7 MB` pure-Rust (`GPL-3.0-or-later`) headless polyhedral 3D engine delivering `4 ms` watertight `.glb` / 4-view blueprints, semantic selectors, and transactional manifold rollback. | [Audit](./repos/wrong-nebula__forma.md) |
| [`xikhar/papercraft`](https://github.com/xikhar/papercraft) | `30e9aaf` | Agent skill building Three.js r187 pop-up papercraft worlds (matte BRDF, `FlapSpring` hinges, PCSS shadows) rendered via Playwright WebCodecs. | [Audit](./repos/xikhar__papercraft.md) |
| [`xinntao/Real-ESRGAN`](https://github.com/xinntao/Real-ESRGAN) | `a4abfb2` | Blind super-resolution framework with `SRVGGNetCompact`, DNI denoising interpolation, Py3.12 runtime shims, and in-VRAM 4K downscaling. | [Audit](./repos/xinntao__Real-ESRGAN.md) |

---

## Audit Methodology & Quality Standards

- **Source-First Verification**: Every `repos/*.md` audit inspects actual source files (runtime loops, prompts, hooks, schemas, build scripts), never marketing claims or README summaries alone.
- **Exact Revision Pinning**: Findings bind to `owner/repo@<short-sha>` and cite `path#Lxx-Lyy` so readers can inspect or challenge any detail.
- **License, Telemetry & Failure Transparency**: Audits call out non-permissive licenses (`AGPL-3.0`, `PolyForm Noncommercial`, Source-Available), silent outbound telemetry/auto-updaters, CJK tokenization blind spots, and cross-platform graphics pitfalls.

---

## Contributing & License

- See [CONTRIBUTING.md](./CONTRIBUTING.md) for note templates, source-citation standards, and running `python3 scripts/check-kb.py` before opening a PR.
- Released under the [MIT License](./LICENSE).
