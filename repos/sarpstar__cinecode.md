---
title: "sarpstar/cinecode"
date: 2026-11-27
repo: "sarpstar/cinecode"
commit: "c8a3e75"
tags:
  - code-rendered-film
  - deterministic-render
  - claude-code-skill
  - claude-code-hooks
  - threejs
  - webgl2
  - web-audio
  - ffmpeg
  - loudness
  - agent-guardrails
summary: "MIT 协议的重型 Claude Code Skill（约 45k 行，3.1k star）：用 SKILL.md 加 30 篇 reference 编排「Quick 单 HTML / Film 六道门」两种代码出片流程，Claude Code hooks（guard.py）强制门禁与上下文预算；零依赖 capture.mjs 直连 CDP，多 Chrome 交错渲染并按序送 ffmpeg（BT.709），自带 --verify 确定性自检和断点续渲；make.py 把捕获、混音、-14 LUFS 双遍母带、QC 小样表收成一条命令。"
domain: "frontend"
verdict: "Hooks守六门配断点续渲，多开浏览器交错出母带"
summary_en: "Heavy 45k-LOC Claude Code film skill enforcing 6 gates via guard.py hooks, staggered headless CDP capture, resumable BT.709 encode, and -14 LUFS."
visibility: "public"
---

# sarpstar/cinecode

> 仓库地址：https://github.com/sarpstar/cinecode · 审计版本：`sarpstar/cinecode@c8a3e75` · 审计日期：2026-11-27

## 定位与解决的真问题

- **核心定位与目标用户**：面向 Claude Code（兼容 Cursor 等）的「和用户一起用代码拍短片 / 广告 / MV」Skill。母语设计是土耳其语：触发词和示例问句都以土语为主，并要求「用用户的语言回复」（`SKILL.md#L1-L4`、`#L42`、`#L59`）。
  - 先问两个问题：模式和目的（`SKILL.md#L91-L102`）。
  - **Quick 模式**：一个 HTML 文件，声音用 Web Audio，约 3 次确认，约 3 分钟以内。
  - **Film 模式**：六道门，依次是访谈、路线图、剧本、风格帧与字体、animatic、草剪，最后出成片（`SKILL.md#L4`、`#L104-L110`）。
  - 另有专门路线：MV（先出节拍网格）、仿参考片、剪用户自己的素材（`SKILL.md#L79-L89`）。
- **相比常规做法解决的关键痛点**：
  1. **把「好片子」的手艺规则写成可执行门禁**，不只是提示词。例如：钩子要求前 2 秒第 1 帧就在动，每拍只放一个动作，台词禁用破折号，不准有 AI 惯用意象（灯塔、霓虹、气球），从版本 1 起就要有声音（`SKILL.md#L120-L134`）。这些规则由 `make.py`、`words_check.py` 和 Claude Code hooks 里的 `guard.py` 机械执行（`SKILL.md#L40`、`scripts/guard.py#L1-L15`）。
  2. **控制上下文成本**：每步一次调用（`make.py stills|draft|final`），日志重定向，只读 reference 的指定小节，图片限制在百万像素以下。guard 在 160K / 260K token 时提醒换新会话；帮手（helper）超过 25 次工具调用时强制停下（`SKILL.md#L150-L160`、`scripts/guard.py#L27-L30`）。
  3. **「用户的品味做决定」**：配乐来源、旁白音色、收尾效果都必须由用户亲耳挑选，Agent 不得代选（`SKILL.md#L53`、`#L142`）。

## 技术栈与核心目录结构

- **语言 / 运行时 / 关键依赖**：Node 22+（`capture.mjs` 零 npm 依赖，自己实现 CDP WebSocket 客户端）、Python 3（只用标准库）、ffmpeg、Chrome（`SKILL.md#L167`）。
  - 画面：Film 模式的 starter 用 Three.js `0.186.1`（CDN importmap，`starter/scene.html#L7-L9`、`#L27-L49`），或单个 WebGL2 片段着色器、无库（`starter/index.html#L35`）；Quick 模式用 Canvas 2D 单文件（`templates/quick/film.html`）。
  - 旁白 TTS：默认 Gemini（`gemini-3.8-flash-tts`），可选 ElevenLabs（`scripts/tts.py#L1-L25`）。
- **规模与成熟度**：约 45k 行（其中 `tests/test_context.py` 3.6k 行，`references/type-library.json` 9.2k 行）；**3,102 star / 519 fork，但只有约 9 个 commit**；创建于 2026-11-03，最后推送 2026-11-12（GitHub API）。CI 在 Windows 和 Ubuntu 上跑 pytest（`.github/workflows/tests.yml#L1-L30`）。
- **许可**：MIT（`LICENSE#L1-L3`，© Sarp Yıldız）。`styles/` 下 58 套风格里有 51 套来自 **lemomo-ai/lemo-opuscar**（MIT，固定到某个 commit，`styles/LICENSE-lemo-opuscar`、`README.md#L288`、`#L352`），与 Lemo-Opuscar 开源风格配方同源。
- **关键目录**：
  - `SKILL.md`：核心编排，frontmatter 里注册 3 类 hooks。
  - `references/`：30 篇规则文档，含 `engine.md` 帧契约、`film-mode.md`、`quick-mode.md`、`sound.md`、`camera-moves.md`、`writer-prompt.md` 等。
  - `scripts/`：约 40 个工具，由 `init_film.py` 复制进每部片的 `tools/`。
  - `starter/`：Three.js 和 GLSL 两套引擎，以及 `camera.mjs` / `looks.mjs` / `type.mjs`。
  - `templates/`：`STATE.md`、`SCRIPT.md`、`HANDOFF.md`、`quick/film.html`。
  - `styles/`：风格配方加 `index.json`。

## 核心实现源码级剖析（附文件路径与行号）

1. **帧契约**（`references/engine.md#L5-L22`）：页面暴露三样东西：
   - `window.READY`：一个 Promise，resolve 出 `{frames,fps,width,height,renderer}`；
   - `window.renderFrame(i)`：t 由 `i/fps` 得出，帧间不带状态；
   - `window.captureFrame(i,type,quality)`：渲染第 i 帧并返回 dataURL。

   声音由可选的 `window.renderAudio()` 返回 `Promise<AudioBuffer>`，用 OfflineAudioContext 离线渲染（`templates/quick/film.html#L19-L25`、`#L1533-L1534`）。
   - WebGL2 starter：每帧把 `uTime=frame/FPS`、`uFrame`、`uSeed` 写入 uniform，然后 `gl.finish()`（`starter/index.html#L241-L251`）。
   - Three.js starter：通过 `setTime(t, frame)` 驱动整个场景（`starter/scene.html#L61-L66`）。角色可以「一拍二」，即按 `floor(frame/hold)` 取整时间（`starter/looks.mjs#L168-L172`）。
   - 运动模糊：在快门角内渲染多个子帧再叠加（`starter/scene.html#L88-L117`）。
2. **零依赖确定性捕获器**（`scripts/capture.mjs`）：
   - 自己 spawn `--headless=new --remote-debugging-port=0`，用临时 user-data-dir，加 `--enable-gpu --ignore-gpu-blocklist`；macOS 上额外加 `--use-angle=metal`（`#L374-L383`）。
   - `READY` 返回值做严格校验（`#L108-L111`）。renderer 名命中 `swiftshader|llvmpipe` 时告警为软件渲染（`#L116-L118`）。
   - 页面加载期抛异常后 8 秒内快速失败，不等满 180 秒的帧超时（`#L50-L52`、`#L482-L492`）。
   - **`--verify`**：先渲染第 k 帧，再渲染第 0 帧，再渲染第 k 帧，比较两次第 k 帧的 SHA；不一致就退出码 1，并提示检查「帧间状态、Date/performance.now、Math.random」（`#L153-L163`）。
   - **并行**：N 个 Chrome 交错取帧（`k % n === w`），让完成顺序接近原序。`--video` 模式下有重排缓冲，持有 `list[next]` 的 worker 永远不等，其余 worker 最多领先 `4n` 帧（`#L200-L203`、`#L237-L250`）。
   - **断点续渲**：以页面加 params 加实际加载的本地文件的内容哈希作 stamp，变化时才清旧帧（`#L186-L198`、`#L335`）。帧文件先写 `.part` 再 rename，保证原子性（`#L245-L247`）。
   - **编码**：直接管道送 ffmpeg，libx264 slow crf17，GOP=2fps，显式写 BT.709 primaries/trc/matrix 并限定 tv range，`-maxrate 10M`（草稿 4M），`+faststart`（`#L268-L286`）。
   - **音频**：页内把 AudioBuffer 打包成 32-bit float WAV，按块 base64 传回，避开 CDP 消息大小限制；静音时告警（`#L288-L331`）。
   - **进度**：每 5 秒原子写一次 `--status` JSON，含 `eta_s`，供后台任务查询（`#L73-L86`、`#L361-L367`）。
3. **一条命令出片**（`scripts/make.py#L1475-L1647` `render()`）：
   - 草稿按半尺寸渲染，关闭快门 / weave / tone，限速 4M；成片前先跑 `capture.mjs --verify`（`#L1508-L1518`）。
   - 然后依次：捕获画面和页内音轨（`#L1529`）→ `mix.py` 按混音计划叠加旁白 / 采样 / 音效（`#L1537`）→ `master_audio.py` 做 loudnorm 双遍：线性模式，-14 LUFS，有视频时 TP 目标 -2 dBTP（AAC 会抬高峰值），复测超过 ±1 LU 判 FAIL（`#L1541`；`scripts/master_audio.py#L6-L11`、`#L59`、`#L126-L134`）→ `qc.py all` 出小样表和报告（钩子 PASS/FAIL、静帧、过暗、AI 配色）（`#L1549`）。
   - 有社交平台封面需求时，用 `scale2ref` 把海报叠到第 0 帧（`#L1629`）。
   - 门禁：上一版草稿用户还没看过、`notes/` 里也没有新反馈时，拒绝再渲染（`#L1479-L1484`）。
4. **Claude Code hooks 门禁**（`SKILL.md#L5-L33`、`scripts/hook.cjs#L1-L15`、`scripts/guard.py#L1-L15`）：
   - frontmatter 注册了 `UserPromptSubmit` / `Stop` / `PreToolUse(*)` 三类 hook。一段 `node -e` 查找器在 `~/.claude/skills` 和项目 `.claude/skills` 里找到 `hook.cjs`，由它启动 `guard.py`。
   - guard 只在含 `STATE.md` 和 `tools/qc.py` 的片目录内生效。它自身出错时退出码 0，不阻塞工作（`guard.py#L11-L14`）。
   - 拦截内容：超过 1.2MP 的图进入对话、帮手超过 25 次调用、问用户没看过的东西、读密钥文件、未做预测测试就提创意、草稿交付后的回合不以提问结束等（`guard.py#L4-L10`、`#L732`、`#L1260`）。
   - README 自认「是安全带不是沙箱」（`SKILL.md#L145`）。
5. **相机词汇库**（`starter/camera.mjs#L1-L128`）：所有函数都是无状态的「缓动进度 e 或时间 t → 数值」映射，包括 dolly / truck / crane / orbit / dollyZoom / fpv。`handheld` 用种子值噪声低通到 0.3–1.2 Hz，不用逐帧随机抖动（`#L95-L108`）。`retime` 做变速 / 定格（`#L113-L126`）。

## 种子文章声明核验

| 文章说法 | 源码结论 |
|---|---|
| 讲出想法 → Claude 写剧本 → 编码场景 → 做镜头运动和声音 → 导出 MP4 | **基本成立，但简化过度**。流程确实贯穿剧本、画面、声音、母带、MP4（`make.py#L1475-L1647`）。但它刻意**不是一键全自动**：Quick 模式约 3 道确认；Film 模式六道门，默认还要用户亲耳挑配乐和旁白音色（`SKILL.md#L53`、`#L97`、`#L142`），guard 还会拦截跳门行为。 |
| 能用 Three.js 做 3D 场景 | **成立**。Film 模式 starter 是 Three.js r186 加阴影和 look 预设（`starter/scene.html#L27-L49`）。另一个 starter 是纯 GLSL；Quick 模式默认走 Canvas 2D，不是 Three.js。 |
| 隐含「不花视频额度」 | **大体成立**。画面全部由代码渲染，生成式图 / 视频只在用户主动要求时作为最后手段（`SKILL.md#L144`）。但旁白默认调用付费的 Gemini / ElevenLabs TTS API（`scripts/tts.py#L20-L25`），需要 key，且须先征得用户同意（`SKILL.md#L145`）。 |

## 亮点设计 vs 局限/坑点

- **值得借鉴的设计**：
  - `--verify` 用「第 k 帧 → 第 0 帧 → 第 k 帧」的哈希比较做确定性回归测试，成本低、能直接定位问题。
  - 交错分配加有界重排缓冲：多 Chrome 并行，同时直接管道编码，不落中间帧。
  - 内容哈希 stamp 支持断点续渲；`.part` 写完再 rename，保证原子性。
  - ffmpeg 显式写 BT.709 标签，避免播放器色偏。
  - loudnorm 走双遍线性模式，有视频时 TP 留 -2 dB 余量给 AAC。
  - 用 hooks 把「流程纪律」从提示词下沉为机械门禁，并用 token 阈值触发 `STATE.md` 交接。
- **局限、隐含假设与潜在坑点**：
  1. **体量与锁定**：约 45k 行，强绑定 Claude Code（`AskUserQuestion`、`SendUserFile`、`wrap_up`、`mcp__ccd_session__start_session`，见 `SKILL.md#L46`、`#L58-L60`、`#L160`），在其他 Agent 上只能部分使用。星多但 commit 只有个位数，历史可能被压缩，难以追溯演进。
  2. 与 every-frame-is-code 的性能规则相反：运动模糊每帧会用 `getImageData` 在 64px 探针上比较首尾子帧（`starter/scene.html#L95-L99`）。虽然只读极小画布，但可能触发 Canvas 退回 CPU。
  3. `findChrome()` 在 macOS 上优先硬编码 `/Applications/Google Chrome.app`（`capture.mjs#L502-L511`）。本机必须设置 `CHROME_PATH` 指向 Chrome Beta 或 Chromium，避免调用桌面 1 的 Chrome。
  4. Three.js / postprocessing 从 CDN 加载；远程资源变化不会使续渲 stamp 失效，需要手动加 `--fresh`（`capture.mjs#L29-L30`）。
  5. guard 状态写在 `tempfile.gettempdir()/cinecode-guard` 和 `~/.cinecode/`（`guard.py#L31-L32`），在本机受 `TMPDIR` 影响。
  6. 默认土耳其语交互：示例问句、文件夹名「Filmler」、按钮文案都写死为土语示例，换语言依赖模型自行翻译（`SKILL.md#L59`、`#L67-L75`）。

## 可复用的模块或设计模式

- **如何迁移到未来项目**：
  - `scripts/capture.mjs`（557 行、零依赖）可直接替换 HTML→MP4 渲染器。最值得抄的是 `--verify`、`--status` 加 `eta_s`、续渲 stamp、BT.709 编码参数，以及分块传回 float WAV。页面一侧只需实现 `READY/renderFrame/captureFrame/renderAudio` 四个接口。
  - `master_audio.py` 的双遍 loudnorm（线性模式）加复测判定，可作为成片响度闸门。
  - `camera.mjs` 的无状态镜头词汇可移植到任何 Three.js 代码片。
  - 「门禁 hook + 上下文预算 + STATE.md 交接」模式适用于长流程创作类 Skill。
- **关联 Pattern**：`../patterns/deterministic-code-film-contract.md`（帧契约与 verify 自检）、`../patterns/automated-motion-and-loudness-qa.md`（qc 小样表、-14 LUFS 母带）、`../patterns/agentic-video-and-3d-toolchain-matrix.md`。（由 `synthesizer` 补全）
