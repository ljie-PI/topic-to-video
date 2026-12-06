# 模块原视频来源与落点总表（`modules/source-scene.md`）

本文件集中记录从 8 支高质量讲解视频（5 支 rednote 视频 `v1–v5` + 3 支 bilibili 视频 `GLM` / `QW` / `MM`）提炼并合入主目录 `modules/` 的全部模块来源、原视频对应场景与合并后目标路径。

**用途**：追溯**视觉机制、版面几何、动效节奏与适用场景**，绝不复刻来源视频中的品牌事实、文案或实测数据。

- `≈` 表示人工抽帧得到的约值；未加 `≈` 的 `v1–v5` 时刻表示已做逐帧差分或像素测量。
- `GLM-Sxx` / `QW-Sxx` / `MM-Sxx` 对应文末第 4 节的 bilibili 全片 73 段场景索引。
- 所有 `components`（含由原模板还原的 `scene-blueprints`）、`motions`、`designs`、`layouts` 均为纯文本或 JSON 规格；只有 `modules/widgets/`（3 个全片常驻件）与 `modules/transitions/`（9 个全屏/局部转场）固化为可执行 HTML/MJS。

---

## 1. 原片目录（8 支源视频）

| 代号 | 原片标题 | 本地参考路径 | 画布 / 时长 |
| --- | --- | --- | --- |
| `v1` | DeepSeek 提出新的 Agent 形态 Super-agent | `/home/ljie/Downloads/videos/rednote/DeepSeek提出新的Agent形态Super-agent 11-1-2026 11-34-26 AM 奥森木.mp4` | 1920×1080 / 242.158 s |
| `v2` | MiniMax 推出 M4：24 小时从零写出浏览器 | `/home/ljie/Downloads/videos/rednote/MiniMax推出M4：24小时从零写出浏览器 2026-12-4 12-56-50 奥森木.mp4` | 1920×1080 / 286.467 s |
| `v3` | Obsidian 推出新图表渲染器 Pele | `/home/ljie/Downloads/videos/rednote/Obsidian推出新图表渲染器Pele 2026-10-18 15-19-18 奥森木.mp4` | 1920×1080 / 147.733 s |
| `v4` | Claude 官方：搭建常驻智能体背后的原理 | `/home/ljie/Downloads/videos/rednote/claude官方：搭建常驻智能体背后的原理 2026-11-14 17-47-53 奥森木.mp4` | 1920×1080 / 256.588 s |
| `v5` | 人人都能做自己的 app 应用：Claude 新功能 | `/home/ljie/Downloads/videos/rednote/人人都能做自己的app应用：Claude新功能 2026-11-25 08-10-26 奥森木.mp4` | 1920×1080 / 153.164 s |
| `GLM` | 智谱推出 GLM-5.4：首个 Loop Transformer | `/home/ljie/Downloads/videos/bilibili/智谱推出GLM-5.4：首个Loop Transformer 2026-11-23 19-26-04 奥森木.mp4` | 1920×1080 / 212.390 s |
| `QW` | 【小的来了】Qwen-4 35b-a3b 前端表现速览 | `/home/ljie/Downloads/videos/bilibili/【小的来了】Qwen-4 35b-a3b前端表现速览.mp4` | 1280×720 / 168.341 s |
| `MM` | MiniMax M4：算力约束下的智能前沿 | `/home/ljie/Downloads/videos/bilibili/MiniMax M4_ 算力约束下的智能前沿.mp4` | 1280×720 / 395.477 s |

---

## 2. Designs 与 Layouts 合并映射

### 2.1 Designs（新增 13 个，合入 `modules/designs/`）

| 原来源 | 原名 | 合并后路径 | 原视频场景与适用范围 |
| --- | --- | --- | --- |
| rednote | `paper-blue` | `modules/designs/paper-blue/paper-blue.md` | `v1` 全片：白底 + 40 px 网格 + 蓝紫强调，适合偏架构与概念解析的轻技术讲解 |
| rednote | `brand-gradient` | `modules/designs/brand-gradient/brand-gradient.md` | `v2` 全片：粉—橙暖色渐变，适合产品亮点封面与带品牌情绪的叙事页 |
| rednote | `blueprint-navy` | `modules/designs/blueprint-sketch/blueprint-sketch.md` | `v2` 技术章节：深蓝讲义蓝图 + 浅蓝线框（与 GLM 蓝图区分命名） |
| rednote | `dark-dev` | `modules/designs/dark-dev/dark-dev.md` | `v3` 全片：深灰开发者界面 + 紫/橙强调，适合开发工具、代码、编辑器主题 |
| rednote | `cream-orange` | `modules/designs/cream-orange/cream-orange.md` | `v4` 全片：暖米纸底 + 衬线标题 + 橙色强调，适合长文原理拆解与思想实验 |
| rednote | `chalkboard-green` | `modules/designs/chalkboard-green/chalkboard-green.md` | `v4` 权限章节：深绿黑板板书页，适合安全规则、制度清单、教学板书段 |
| rednote | `clay-serif` | `modules/designs/clay-serif/clay-serif.md` | `v5` 全片：陶土红底 + 白色衬线标题，适合消费级/创作类新功能发布 |
| rednote | `pastel-chapter` | `modules/designs/pastel-chapter/pastel-chapter.md` | `v1` / `v4` 章节内浅蓝、粉、黄、紫换底页（非独立章节分隔页） |
| bilibili | `signal-white` | `modules/designs/signal-white/signal-white.md` | `GLM` 白底段（S01–S08、S11–S15、S17–S18、S20–S24），极高对比工程白底 |
| bilibili | `blueprint-navy` | `modules/designs/blueprint-grid/blueprint-grid.md` | `GLM` 深蓝段（S09–S10、S16、S19），细网格深蓝工程结构与硬件/缓存细节 |
| bilibili | `editorial-paper` | `modules/designs/editorial-paper/editorial-paper.md` | `QW` 全片（S01–S12），暖色纸本 + 暗红标尺，适合审美品评与横评榜单 |
| bilibili | `neon-plum` | `modules/designs/neon-plum/neon-plum.md` | `MM` 全片暗紫主视觉，适合大模型发布会深度技术拆解 |
| bilibili | `circuit-teal` | `modules/designs/circuit-teal/circuit-teal.md` | `MM` 芯片/电路细节段（S19–S22），深青硬件走线与算力底层剖析 |

### 2.2 Layouts（新增 6 个，合入 `modules/layouts/`）

| 原来源 | 合并后路径 | 原视频场景与适用范围 |
| --- | --- | --- |
| rednote | `modules/layouts/landscape-deck.json` + `.md` | `v1–v5` 1920×1080 讲义式横屏：左上眉标/标题 + 中央单论点舞台 + 底部胶囊字幕 |
| rednote | `modules/layouts/landscape-chapter.json` + `.md` | `v4 t=59.0–61.0` 强留白章节分隔页（仅在有清晰章节休止时使用） |
| bilibili | `modules/layouts/landscape-editorial.json` + `.md` | `GLM` 白底深度讲解：顶栏章节头 + 宽敞机制舞台 + 底部字幕 |
| bilibili | `modules/layouts/landscape-split-diagram.json` + `.md` | `GLM` 深蓝工程细节段：顶栏 + 细网格高密度机制舞台 + 底部字幕 |
| bilibili | `modules/layouts/landscape-demo-review.json` + `.md` | `QW` 评测布局：顶部章节标记 + 中央实机演示 / 左演示右评分 / 总榜回顾 |
| bilibili | `modules/layouts/landscape-tall-stage.json` + `.md` | `MM` 暗紫发布布局：主舞台 + 底部纯文本字幕 + 底部章节进度条区 |

---

## 3. Components、Motions 与 Transitions 合并映射（全量 67 条 components + 22 条 motions + 8 条 transitions）

### 3.1 `rednote` 34 条组件/模式/模板场景 → `modules/components/`

| 原类别 | 原名 | 原视频出处 | 合并后主库落点（纯文本方案） |
| --- | --- | --- | --- |
| component | `caption-pill` | `v1–v5` 全片字幕（圆角/字号由 `v1 t=30.5` 扫描） | `modules/components/chrome/caption-and-progress.md`（方案 A） |
| component | `section-label` | `v1 t=6/30/60`；`v2 t=6/100`；`v3 t=6`；`v4 t=6/100/180`；`v5 t=6/40/140` | `modules/components/chrome/section-heading.md`（方案 A） |
| component | `title-block` | `v4 t=3.4–6.0`；`v1 t=4.8–7.4`；`v5 t=0–2.8` | `modules/components/chrome/section-heading.md`（方案 B） |
| component | `step-tabs` | `v1 t≈60–75/100`；`v2 t≈36`；`v4 t≈51`；`v5 t≈15` | `modules/components/info/process-flow/process-flow.md`（方案 C） |
| component | `platform-chips` | `v5 t≈3–6/100–110`；`v1 t≈6` | `modules/components/info/product-card.md`（方案 B） |
| component | `window-frame` | `v3 t≈6/40/90`；`v5 t≈3–6/100` | `modules/components/media/media-first.md`（方案 B） |
| component | `kpi-card` | `v2 t≈6–12`；`v5 t≈130`；`v1 t≈100` | `modules/components/info/big-number.md`（方案 C） |
| component | `versus-card` | `v3 t≈40–60`；`v1 t≈100`；`v4 t≈60` | `modules/components/info/comparison-matrix.md`（方案 B） |
| component | `check-list` | `v2 t≈100–110`；`v1 t≈60–75`；`v4 t≈75–90` | `modules/components/info/comparison-matrix.md`（方案 C） |
| component | `source-card` | `v1 t≈236–241`；`v2 t≈280–285`；`v3 t≈139–147`；`v4 t≈252–256`；`v5 t≈151` | `modules/components/chrome/source-credits.md`（方案 A） |
| component | `pixel-diorama` | `v2 t≈30–36`；`v3 t≈95–105`；`v4 t≈51–60`；`v5 t≈90–100` | `modules/components/media/pixel-scene.md` |
| info pattern | `big-number` | `v1 t≈120`；`v2 t≈6–12`；`v4 t≈55–65`；`v5 t≈120` | `modules/components/info/big-number.md`（方案 B） |
| info pattern | `card-grid` | `v4 t≈180–195`；`v1 t≈4.3–5.1`；`v2 t≈180–190` | `modules/components/info/list-grid.md`（方案 B） |
| info pattern | `chart-build` | `v1 t≈200–215`；`v4 t≈150–170`；`v2 t≈200–215` | `modules/components/info/chart/chart.md`（方案 B） |
| info pattern | `checklist-compare` | `v1 t≈60–75`；`v2 t≈35–40`；`v4 t≈75–90` | `modules/components/info/comparison-matrix.md`（方案 C） |
| info pattern | `code-terminal` | `v1 t≈160–175`；`v3 t≈85–100`；`v2 t≈100–110` | `modules/components/info/code-terminal.md`（方案 B） |
| info pattern | `flow-diagram` | `v1 t≈0–6/60–75`；`v4 t≈30–45`；`v5 t≈15` | `modules/components/info/process-flow/process-flow.md`（方案 B） |
| info pattern | `focus-cycle` | `v1 t≈4.3–5.1/30–42/120–135`；`v4 t≈180–195`；`v2 t≈100–110` | `modules/components/info/list-grid.md`（方案 C） |
| info pattern | `metric-bars` | `v1 t≈229–235`；`v4 t≈55–65`；`v2 t≈200–215` | `modules/components/info/chart/chart.md`（方案 C） |
| info pattern | `source-credits` | `v1 t≈236–241`；`v2 t≈280–285`；`v3 t≈139–147`；`v4 t≈252–256`；`v5 t≈151` | `modules/components/chrome/source-credits.md`（方案 A） |
| info pattern | `step-walkthrough` | `v1 t≈60–75`；`v3 t≈100–115`；`v5 t≈100–115` | `modules/components/info/process-flow/process-flow.md`（方案 C） |
| info pattern | `timeline-queue` | `v1 t≈75–90`；`v4 t≈120–150`；`v2 t≈35–40` | `modules/components/info/process-flow/process-flow.md`（方案 D） |
| info pattern | `versus-columns` | `v3 t≈40–60`；`v2 t≈35–40`；`v1 t≈100` | `modules/components/info/comparison-matrix.md`（方案 B） |
| media pattern | `illustration-scene` | `v1 t≈150–160`；`v2 t≈110–160`；`v3 t≈95–105` | `modules/components/media/illustration-scene.md` |
| media pattern | `logo-lockup` | `v1 t≈6–9`；`v2 t≈0–12`；`v5 t≈0–6`；`v3 t≈143` | `modules/components/media/logo-lockup.md` |
| media pattern | `pixel-scene` | `v2 t≈30–40`；`v4 t≈51–60`；`v5 t≈90–100`；`v3 t≈95–105` | `modules/components/media/pixel-scene.md` |
| media pattern | `screenshot-window` | `v3 t≈6/40/90`；`v5 t≈3–6/100`；`v2 t≈40–50` | `modules/components/media/media-first.md`（方案 B） |
| template scene | `explainer-deck/title-slide` | `v4 t=0–4.4`；`v1 t=0–5.9`；`v5 t=0–7.2` | `modules/components/scene-blueprints/explainer-title-slide.md` |
| template scene | `explainer-deck/chapter-divider` | `v4 t=59.0–61.0` | `modules/components/scene-blueprints/explainer-chapter-divider.md` |
| template scene | `explainer-deck/diagram-slide` | `v1 t≈0–6/60–75`；`v3 t≈80`；`v4 t≈30–45/99`；`v5 t≈15` | `modules/components/scene-blueprints/explainer-diagram-slide.md` |
| template scene | `explainer-deck/chart-slide` | `v1 t≈197/200–215`；`v4 t≈150–170`；`v2 t≈200–215/264` | `modules/components/scene-blueprints/explainer-chart-slide.md` |
| template scene | `explainer-deck/terminal-slide` | `v1 t≈160–175`；`v3 t≈55/85–100`；`v2 t≈100–110` | `modules/components/scene-blueprints/explainer-terminal-slide.md` |
| template scene | `explainer-deck/compare-slide` | `v1 t≈22/197`；`v4 t≈131/137`；`v5 t≈48.5` | `modules/components/scene-blueprints/explainer-compare-slide.md` |
| template scene | `explainer-deck/source-slide` | `v1–v5` 片尾出处页 | `modules/components/scene-blueprints/explainer-source-slide.md` |

### 3.2 `bilibili` 33 条组件/模式/模板场景 → `modules/components/`

| 原类别 | 原名 | 原视频出处 | 合并后主库落点（纯文本方案） |
| --- | --- | --- | --- |
| component | `section-header` | `GLM` 全片白底/蓝图段 | `modules/components/chrome/section-heading.md`（方案 C） |
| component | `chapter-marker` | `QW` S01–S12 | `modules/components/chrome/section-heading.md`（方案 D） |
| component | `caption-pill` | `GLM` 胶囊；`MM` 暗底纯文本 | `modules/components/chrome/caption-and-progress.md`（方案 B） |
| component | `browser-frame` | `QW` S03/S06/S09；`GLM` S17 | `modules/components/media/media-first.md`（方案 C） |
| component | `score-panel` | `QW` S04/S07/S10/S11 | `modules/components/info/leaderboard.md`（方案 C） |
| component | `progress-footer` | `MM` S01–S36 底部章节条 | `modules/components/chrome/caption-and-progress.md`（方案 C） |
| component | `metric-lockup` | `GLM` S05/S15/S20；`MM` S09/S20/S34 | `modules/components/info/big-number.md`（方案 D） |
| component | `source-card` | `GLM` S24；`MM` S37 | `modules/components/chrome/source-credits.md`（方案 B） |
| info pattern | `benchmark-scoreboard` | `GLM` S14/S15；`MM` S04–S12/S15/S18/S26/S28/S33 | `modules/components/info/leaderboard.md`（方案 B） |
| info pattern | `comparison-evidence` | `GLM` S02/S04/S06/S12/S13/S16；`MM` 多段同尺度对照 | `modules/components/info/comparison-matrix.md`（方案 D）& `chart/chart.md`（方案 D） |
| info pattern | `expert-routing` | `MM` S02 | `modules/components/info/expert-routing.md` |
| info pattern | `fanout-aggregation` | `MM` S23/S30 | `modules/components/info/fanout-aggregation.md` |
| info pattern | `feature-matrix` | `GLM` S03/S05/S17/S19/S21/S22 | `modules/components/info/comparison-matrix.md`（方案 E） |
| info pattern | `mechanism-loop` | `GLM` S01/S06/S08/S15/S23；`MM` S21 | `modules/components/info/mechanism-loop.md` |
| info pattern | `memory-pipeline` | `GLM` S10–S12；`MM` S19/S22–S25 | `modules/components/info/memory-pipeline.md` |
| info pattern | `pricing-lockup` | `MM` S36 | `modules/components/info/list-grid.md`（方案 D） |
| info pattern | `process-timeline` | `GLM` S07/S17；`MM` S27/S28/S32/S33/S35 | `modules/components/info/process-flow/process-flow.md`（方案 E） |
| info pattern | `reasoning-chain` | `GLM` S05/S23 | `modules/components/info/process-flow/process-flow.md`（方案 F） |
| info pattern | `stage-wave` | `MM` S29/S31/S35 | `modules/components/info/process-flow/process-flow.md`（方案 G） |
| media pattern | `document-stack` | `MM` S14/S15/S16 | `modules/components/media/document-stack.md` |
| media pattern | `footage-montage` | `GLM` S18/S21；`MM` S13 | `modules/components/media/video-first.md`（方案 B） |
| media pattern | `framed-demo` | `QW` S03/S06/S09；`GLM` S18–S20；`MM` S13/S21 | `modules/components/media/media-first.md`（方案 C） |
| media pattern | `map-route-evidence` | `MM` S17/S18 | `modules/components/media/detail-callout/detail-callout.md`（方案 B） |
| template scene | `model-release-report/model-hero` | `GLM` S01；`MM` S01 | `modules/components/scene-blueprints/release-model-hero.md` |
| template scene | `model-release-report/mechanism-diagram` | `GLM` S08/S10；`MM` S02/S22/S25/S29 | `modules/components/scene-blueprints/release-mechanism-diagram.md` |
| template scene | `model-release-report/evidence-board` | `GLM` S13/S16；`MM` S05/S08/S20/S34 | `modules/components/scene-blueprints/release-evidence-board.md` |
| template scene | `model-release-report/application-showcase` | `MM` S13/S17/S21 | `modules/components/scene-blueprints/release-application-showcase.md` |
| template scene | `model-release-report/pricing-summary` | `GLM` S22/S24；`MM` S36 | `modules/components/scene-blueprints/release-pricing-summary.md` |
| template scene | `frontend-benchmark-review/review-cover` | `QW` S01 | `modules/components/scene-blueprints/benchmark-review-cover.md` |
| template scene | `frontend-benchmark-review/demo-run` | `QW` S03/S06/S09 | `modules/components/scene-blueprints/benchmark-demo-run.md` |
| template scene | `frontend-benchmark-review/score-review` | `QW` S04/S07/S10 | `modules/components/scene-blueprints/benchmark-score-review.md` |
| template scene | `frontend-benchmark-review/leaderboard` | `QW` S11 | `modules/components/scene-blueprints/benchmark-leaderboard.md` |
| template scene | `frontend-benchmark-review/session-recap` | `QW` S12 | `modules/components/scene-blueprints/benchmark-session-recap.md` |

### 3.3 Motions（22 源条目 → 21 篇独立原语，合入 `modules/motions/`）

| 合并后路径 | 来源 | 原视频测量与出处 |
| --- | --- | --- |
| `modules/motions/rise-fade.md` | rednote `rise-fade` | `v1 t=4.8–5.2`；`v4 t=3.9–4.1`；`v5 t=0–1.2` |
| `modules/motions/stagger-reveal.md` | rednote `stagger` + bilibili `staggered-reveal` | 快档 `v2 t=34.9–37.0`；叙事档 `GLM` S01/S03/S05/S07/S13/S22/S24、`MM` S01/S04/S30/S33/S36 |
| `modules/motions/pop-badge.md` | rednote `pop-badge` | `v1 t≈151–156`；`v2 t≈35–37`；`v4 t≈180–195` |
| `modules/motions/type-on.md` | rednote `type-on` | `v1 t≈160–175`；`v3 t≈85–100`；`v2 t≈100–110` |
| `modules/motions/ambient-formation.md` | bilibili `ambient-formation` | `QW` S01 固定种子颗粒聚环；`MM` S01 芯片落位 |
| `modules/motions/count-up.md` | rednote `count-up` | `v1 t≈210–225`；`v2 t≈6–12`；`v4 t≈55–65`；`v5 t≈120–130` |
| `modules/motions/grow-bar.md` | rednote `grow-bar` | `v1 t≈227–235` 蓝色像素计数台阶与柱条边界 |
| `modules/motions/progress-fill.md` | rednote `progress-fill` | `v1 t≈229–235`；`v2 t≈200–215`；`v5 t≈14–16` |
| `modules/motions/metric-build.md` | bilibili `metric-build` | `GLM` 与 `MM` 基准、柱条、折线、面积与双仪表同步构建 |
| `modules/motions/draw-connector.md` | rednote `draw-connector` | `v1 t≈151–156/200–215`；`v4 t≈30–45` |
| `modules/motions/path-flow.md` | bilibili `path-flow` | `GLM` S01/S05/S06/S08/S10/S12/S19/S23；`MM` S02/S14/S19–S21/S23/S25/S29/S35 |
| `modules/motions/path-scrub.md` | bilibili `path-scrub` | `GLM` S17；`MM` S17/S25/S27–S29/S31/S32/S35/S37 |
| `modules/motions/dim-highlight.md` | rednote `dim-highlight` | `v1 t=4.47–5.33` 饱和度曲线；`v1 t≈229–235` |
| `modules/motions/state-morph.md` | bilibili `state-morph` | `GLM` S02/S04/S06/S09–S12/S14/S19–S20/S22–S23；`MM` S06–S07/S10/S15/S19/S22–S24/S34/S36 |
| `modules/motions/focus-pulse.md` | bilibili `focus-pulse` | `GLM` 路径端点；`MM` 关键节点一次性外圈扩散 |
| `modules/motions/panel-reflow.md` | bilibili `panel-reflow` | `QW` S02–S05/S07–S08/S10/S12；`GLM` S17–S18；`MM` S12/S21/S34/S37 |
| `modules/motions/paper-fanout.md` | bilibili `paper-fanout` | `MM` S14/S16 金融报表多页扇形展开 |
| `modules/motions/tracked-scroll.md` | bilibili `tracked-scroll` | `QW` S03/S04/S07/S10/S11；`GLM` 长内容滚动 |
| `modules/motions/camera-journey.md` | bilibili `camera-journey` | `QW` S06/S09；`GLM` S18/S20/S21 3D 镜头移动 |
| `modules/motions/sprite-move.md` | rednote `sprite-move` | `v4 t≈51–60`；`v2 t≈30–40`；`v3 t≈95–105` |
| `modules/motions/bg-drift.md` | rednote `bg-drift` | `v2 t≈30–40` 背景角落平均色变化 |

### 3.4 Transitions（8 个重构独立 HTML/MJS + 既有 `tile-wipe`，合入 `modules/transitions/`）

| 合并后路径 | 来源 | 原视频出处 | 适用场景（整场 & 局部展示区） |
| --- | --- | --- | --- |
| `modules/transitions/tile-wipe/` | 原主库 | 原主库基线 | 强章节切场；支持全屏或 `params.region` 局部主展示区 |
| `modules/transitions/page-slide-over/` | rednote | `v1 t=12.20–12.83`；`v4 t=225.10–225.80`；`v3≈47`；`v5≈24` | 章节内翻页推进；旧页静止，新页 0.33 s 平滑滑入覆盖 |
| `modules/transitions/crossfade/` | rednote | `v1 t=4.3–5.9` & `5.2–10.6`；`v5 t=5.6–7.2` | 同论题同位平滑交接（~0.5 s 线性溶解，卸载防残影） |
| `modules/transitions/title-morph/` | rednote | `v4 t=59.0–61.0`（0.63 s）& `t=0–5.0`（0.50 s） | 章节居中标题 / 封面标题以左上角为轴缩入左上页眉 |
| `modules/transitions/grid-layer-reveal/` | bilibili | `GLM` S07→S09（`t≈66–69 s`）及蓝图→白底验证 | 概览页与高密度工程细节页的三段式表面/网格交接（可选轻 3D 透视） |
| `modules/transitions/content-dissolve/` | bilibili | `MM` 多段同章交接（例 `t≈124.2 s`） | 底色与常驻进度条不动，仅在主舞台错峰淡换主体内容 |
| `modules/transitions/chapter-card/` | bilibili | `QW` S01→S03 / S04→S05 / S07→S08 / S10→S11 | 评测/案例盘点的章间切换：旧内容缩出 → 章节标识 → 同一媒体框平滑扩满 |
| `modules/transitions/demo-review-dock/` | bilibili | `QW` S03→S04（`t≈63.5 s`）/ S06→S07 / S09→S10 | 实机演示转点评打分：媒体框缩左停靠 + 右侧评分/结论卡入场 |
| `modules/transitions/recap-gallery/` | bilibili | `QW` S11→S12（`t≈163 s`） | 片尾汇总回顾：旧榜淡出，2–4 个案例框等比收拢成横排画廊后静止 |

---

## 4. bilibili 全片场景索引（73 段全覆盖）

下表完整保留三支 bilibili 原片全部时段的画面内容与定位，供查阅适用场景与节奏结构。

### 4.1 GLM（212.39 s，S01–S24）

| ID | 时间（s） | 画面内容 |
| --- | --- | --- |
| S01 | 0–9 | 超大型号与层叠模型，循环路径和 Pass 1/2 逐轮点亮 |
| S02 | 9–15 | 同一循环图保留，右侧出现 2T–3T 参数对标 |
| S03 | 15–22 | 泛化编程与代码底座，任务卡逐项出现 |
| S04 | 22–29 | 记忆与推理双栏，参数格与有效算力格分别填充 |
| S05 | 29–40 | 任务标签退到顶部，长链节点逐段出现，跨节点弧线形成 |
| S06 | 40–51 | 普通 Transformer 与 Loop Transformer 同尺度对照 |
| S07 | 51–63 | 2018、近年、从零训练三个历史阶段依次展开 |
| S08 | 63–69 | 750B、28 层×2 遍，前置/循环/后置和 LM Head 构成全图 |
| S09 | 66–69 | 白底结构进入深蓝网格，保留层叠机制轮廓 |
| S10 | 69–82 | 门控渐进更新：Pass 1/2、残差流、逐 token 写入与职责卡 |
| S11 | 82–93 | 混合 KV 缓存：纵向 token 格、窗口保留、逐轮复用 |
| S12 | 93–99 | 稀疏注意力索引复用：Pass 1/2 与 Indexer/Sparse Attention 对照 |
| S13 | 99–117 | 1B→4B→30B→750B 逐级验证，30B 基线与 Loop 同构对照 |
| S14 | 117–132 | 多项基准表，当前行/列移动高亮，大数字显示提升 |
| S15 | 132–138 | 输出长度横条与循环深度示意，-10%～-14% 结论 |
| S16 | 138–147 | 闲时/高峰双仪表，指针、弧长和读数共同到目标值 |
| S17 | 147–156 | 泛化编程历史时间线，随后切到视频生成结果 |
| S18 | 156–165 | 视频标签下真实生成短片，工程标签下蓝图与机械臂演示 |
| S19 | 165–174 | 工程图引线标注、机械臂；游戏画面外置能力清单逐项勾选 |
| S20 | 174–183 | 3D 几何/GLSL 标签与真实鸟类场景，镜头转到线框视角 |
| S21 | 183–192 | 像素风“马拉松式思考”游戏画面，反复反思与自我纠错 |
| S22 | 192–201 | 产品入口与 API/权重开放状态逐项落位 |
| S23 | 201–207 | 自适应算力：不同难度 token 在 Loop 内循环次数不同 |
| S24 | 207–212.39 | 来源卡从左揭示并静止 |

### 4.2 QW（168.34 s，S01–S12）

| ID | 时间（s） | 画面内容 |
| --- | --- | --- |
| S01 | 0–6 | 纸张封面、颗粒聚形、章节预告 |
| S02 | 6–9 | 第一章节卡与媒体框交接 |
| S03 | 9–63 | 长文档真实演示 |
| S04 | 63–69 | 演示缩左、单项评分 |
| S05 | 69–75 | 第二章节交接 |
| S06 | 75–93 | 黑洞 3D 演示 |
| S07 | 93–99 | 黑洞评分 |
| S08 | 99–105 | 第三章节交接 |
| S09 | 105–153 | 体素城市演示 |
| S10 | 153–156 | 城市评分 |
| S11 | 156–163 | 综合总榜 |
| S12 | 163–168.34 | 三章节回顾画廊 |

### 4.3 MM（395.48 s，S01–S37）

| ID | 时间（s） | 画面内容 |
| --- | --- | --- |
| S01 | 0–10 | M4 超大型号与芯片主视觉，API/权重状态逐项出现 |
| S02 | 10–18 | 文本 token 路由到专家网格，总参数/激活参数对照 |
| S03 | 18–27 | 100 万 token 长条与文本/图像/视频统一上下文路径 |
| S04 | 27–39 | 昇腾与 GB300 的容量、带宽、FP8/FP4 比值逐项构建 |
| S05 | 39–52 | 坐标图上定位吞吐点，1,589 与“约 3 倍”结论 |
| S06 | 52–63 | 多模型吞吐散点/折线，当前 M4 与对照模型高亮 |
| S07 | 63–72 | 密集基准表按板块滚动，当前列保持高亮 |
| S08 | 72–81 | OSWorld 折线与面积逐档构建，输出 token 倍率说明 |
| S09 | 81–90 | 80.0 与 81.8 对照、10/11 开放权重第一 |
| S10 | 90–99 | DesignArena 1440、与两端模型差值，表格列再次高亮 |
| S11 | 99–108 | 金融板块 7/7，Frontier Finance 横条对照 |
| S12 | 108–117 | YC-Bench 2.9M 大数字，随后进入真实案例 |
| S13 | 117–127 | 图灵短片、游戏/车辆、待办应用等真实片段连续展示 |
| S14 | 127–136 | 三份财务报表展开，连接线关联，3,846 公式与零错误 |
| S15 | 136–145 | 621,255 行数据与报表堆替换，规模证据保持同一舞台 |
| S16 | 145–156 | 25 张工作表、20,815 条公式，3 小时与 1–2 周对照 |
| S17 | 156–166 | 真实地图与滑雪路线，路径从起点向终点展示 |
| S18 | 166–176 | 高程与误差曲线，0.30 米中位数结论 |
| S19 | 176–186 | 外观切到深青电路，7nm 与芯片走线逐段点亮 |
| S20 | 186–196 | FPGA、100 MHz、4,920 万组向量与逐比特一致 |
| S21 | 196–211 | FPGA→GPU→视频验证闭环，5 秒同步立体声 |
| S22 | 195–213 | GPU 显存格逐渐被长上下文和多轮历史占用 |
| S23 | 207–216 | 128 个查询头汇聚到一份 KV，留出并发空间 |
| S24 | 213–228 | 16 tokens 与 SSD 4KiB 页对齐，块大小替换 |
| S25 | 228–252 | n−2/n−1/n 层计算与 SSD 预取重叠，目标层 KV 就绪 |
| S26 | 252–261 | MSA2 与其他方案吞吐横条对比，随后进入训练算力 |
| S27 | 261–276 | 中期训练约 20%，上下文从 24K→192K→1M |
| S28 | 276–285 | 强化学习约 20%，综合评测曲线随算力增长 |
| S29 | 285–300 | MSynth 波形上的出题→解题→审核，token 沿曲线移动 |
| S30 | 300–312 | 多领域输入扇出到 28 位专家，再汇聚结果 |
| S31 | 312–324 | 输出 token 减少约 20%，学生/教师双曲线分工 |
| S32 | 324–336 | 从短轨迹开始，全长蒸馏预算不超过约 40% |
| S33 | 336–348 | 数据扩展空间与顶级软件工程基准差距 |
| S34 | 348–360 | 窗口焦点切换与自然运动限制，新窗口覆盖旧窗口 |
| S35 | 360–374 | 稀疏注意力→SSD KV→多专家蒸馏的路线串联 |
| S36 | 375–390 | 国内/海外 API 三列价格，币种切换但列位置不变 |
| S37 | 390–395.48 | 代码能力与 KV 上 SSD 的选择提示，标志收尾 |

---

## 5. 取证边界

- 本地仅有 8 支 MP4 视频及人工提炼的规格文档；除此前参考的 `page-slide-over` 节奏参数外，并无来源视频的原始工程代码。
- 因此所有尺寸比例、时长与缓动均以原片帧级观察与 `tblend` / 像素测量为依据，作为可复用视觉机制与默认节奏起点，而非声称持有原工程源码。
