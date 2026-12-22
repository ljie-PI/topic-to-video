# Phase 8 — composition（委派给 coding agent）

## 输入

### 主 agent 准备时参考

- `inputs.json`：核对全片固定的 `orientation` 与可选 `composition_requests`（脚本同时校验基础字段与可选 `delegation`）。主 agent 不预选 design、视觉 scene、模板或 layout。

### Composition agent 阅读与使用

- `voice_clone/narration.mp3`（旁白音频来源）；
- `transcribe/timeline.json`（含 `total_s` / `paragraphs` 及可选 `scenes` / `cues` 秒数；本阶段只读不改）；
- `material-catalog.json`（catalog 适用时使用；含 `entries` 与论文模式 `required_material_refs`；图片 `local_path` 相对工作区 `harvest_page/`，视频只用相对工作区根的无音轨 `selected_clips[].clip_path`）；
- `clips/`（`selected_clips[].clip_path` 指向的无音轨视频片段）；
- `scene-plan.json`（叙事层场景规划，含 `scene_id`、`paragraphs`、`intent`、`content_plan` 及可选 `cues` / `material_candidates`，供视觉切分与演绎参考）；
- `script.txt`（显示稿，字幕、屏幕文字与 cue 的唯一文本来源，禁止修改）；
- `inputs.json`（读取 `orientation` 与带作用范围的 `composition_requests`）；
- `composition-handoff.md` 及物化到工作区的委派包与 `modules/` 副本（字体由子 agent 选定 design 后安装）。

### 仅供工具读取

- `transcribe/transcript.json`（本轮词级时间戳 transcript）；
- `narration.txt` 与 `narration-offsets.json`（朗读稿与偏移表）。

这三份文件只传给字幕 / cue 对齐命令，子 agent 正常流程不阅读全文（仅在工具报错需诊断时按需查看局部片段），直接消费生成的 `composition/assets/subtitle-units.json` 与 cue 时间。

## 输出

- `composition/design.json`（全片 design 机器契约，规则见 `modules/designs/designs.md`）；
- `composition/scene-config.json`（最终视觉场景机器配置 `{version: 1, canvas, total_s, scenes}`，含完整落盘的 `regions` / `caption`，全片秒）；
- `composition/assets/subtitle-units.json`（按各视觉 scene 的 `caption` 规格生成的字幕单元；保留已有用户编辑）；
- `composition/storyboard.md`；
- `composition/index.html`；
- `composition/compositions/`；
- `composition/check-composition.json`（`check-composition.py --output` 保存的报告）；
- `composition/renders/final.mp4`。

## 完成判据

- `pipeline-status` 校验通过（Phase 8 不再是 `next_phase`）：
- `composition/design.json` 通过公共接口校验（默认用注册 preset，仅 `composition_requests` 要求库外风格时允许 `custom`，tokens 与字号下限合法）；
- `composition/scene-config.json` 通过公共接口校验（画布匹配 `orientation`、`scene_id` 唯一、`[begin_s, end_s)` 有序不重叠覆盖 `[0, total_s]`、`source_scene_ids` 有效、`regions` 几何与 `caption` 合法、声明的模板存在）；
- `composition/assets/subtitle-units.json` 的 `units` 非空，`composition/storyboard.md` 非空，`composition/index.html` 存在，`composition/compositions/` 非空；
- `composition/check-composition.json` 的 `verdict == "pass"` 且 `scenes_checked` 覆盖当前每个视觉 scene 及其 layout（改过 `scene-config` 或画面须重跑检查并重新渲染）；
- `composition/renders/final.mp4` 存在且非空；
- 通过下方 **8.3 主 agent 校验**（`npx hyperframes check` 无错、storyboard 记录及素材 / 动画演绎合规）。

## 执行后自检

- 渲染前：`check-composition`（默认每场景 8 点密集采样）的阻塞 `findings`（含越界、保留区侵入、HTML 文字裁剪/溢出、大面板文字逃逸 `panel_escape`、最小字号、字幕一致性等）已全部清零，非阻塞质量 `warnings`（缩略媒体、缩放致糊、关键块有效字号不足 `material_text_too_small`、源细节不足 `material_source_soft`、元素重叠/遮挡、跨区文案复读、素材复用等）已逐条修复或在 `storyboard.md` 说明设计意图。
- 渲染后：抽看 1–2 个关键 scene，确认素材宽高比正确、字幕未溢出、音画同步、未违规跨场复用素材。有原创演绎时至少选一场，按 `storyboard.md` 的「动作对照」从 `final.mp4` 单点抽取前后帧：忽略文字后能否看出主体发生了预期变化？不符则交回该场修复，重检重渲染（全面成片检查归 Phase 9）。
- 场景与旁白错位或素材本身不符属上游问题，按 `references/pipeline-control.md` 回退对应阶段，禁只改 HTML 掩盖。

## 下一步

Phase 9（成片检查）：运行 `check-render.py` + `make-contact-sheet.py` + 按 `qa_level` 的 vision 检查（修复轮最多 2 轮），随后进入可选的 Phase 10 混入 BGM 与 Phase 11 生成多尺寸视频封面。

## 护栏

- **字体由 composition agent 选定 design 后通过脚本安装到 `composition/assets/fonts/`**，写入 `composition/design.json` 并引入字体 CSS，禁用系统字体，主 agent 不介入字体与 HTML 编写。
- **字幕默认脚本生成，已有用户编辑不覆盖。** 仅改画面或重渲染时不重跑覆盖已编辑字幕；禁止跨不同版面切点切断英文词或数字。
- **Storyboard 硬关卡与逐场景聚焦生成**：画面设计委派给 coding agent，主 agent 禁手写或修补 `composition/index.html` 与 `compositions/*`；**须先独立派发全局定调批落盘 `design.json`、`scene-config.json`、字幕与 `storyboard.md` 全局总览并验收，再逐场景聚焦派发（每场必先读入该场 `content_plan` 与 `intent`，先做画面想象落盘详细表现计划，再结合 `modules/` 写该场景代码）**，最后总装挂载；确定性检查与渲染由主 agent 执行。
- **优先消费 catalog 元数据，严格控图。** 默认优先读取 `material-catalog.json` 的尺寸、语义与 `regions` / `focal_region`，禁批量打开 `harvest_page/` 全部原图触发多模态 `400` / `413` 上限。

---

**主 agent 不读委派包里的基础指令**（`references/delegation/composition/base-instructions.md` 只给被委派的 composition agent 读）。

#### 8.0 — 确认全片约束与派发前置条件

- 主 agent 只核对 `inputs.json` 的 `orientation` 与可选 `composition_requests`（新提出的画面要求先按 `references/pipeline-control.md` 写入 `composition_requests` 再生成 handoff）；全片 design、视觉切分与逐场景 template / layout 均由 composition agent 在本阶段产出。
- 修改 design、视觉 scenes 或 layout 只登记 `--redo 8-composition` 及受影响的 Phase 9 / 10 / 11 重做，不重建 Phase 7 音频、transcript 与时间轴。

#### 8.1 — 物化委派包与 modules

```bash
source .venv/bin/activate && python3 scripts/prepare-handoff.py {work_dir}/{topic_name} composition
```

脚本将委派包（`conventions.md` + `composition/`）与整个 `modules/` 物化到工作区（已有副本不覆盖，更新规则传 `--refresh`），并生成绝对路径的 `composition-handoff.md`（含 Inputs、Outputs 命令、按叠加顺序排列的 Required References——含 `components/components.md`、`motions/motions.md`、`transitions/transitions.md` 及带作用范围的 Additional Instructions；各模块与 reference 代码按需阅读；返回 JSON 的 `fonts` 为 `null`）。

#### 8.2 — 分阶段委派、Storyboard 硬关卡与逐场景生成

按 `prepare-handoff.py` 输出 JSON 的 `coding_agent` / `coding_model` 与 `dispatch_prompt` 分三步派发（守 `references/delegation/conventions.md`）：

1. **阶段 A（全局定调与总览硬关卡，写完即停）**：限定仅执行基础指令第 `0–3` 步（选定 design 并装字体写 `design.json`、写 `scene-config.json`、跑 `align-narration.py` 生成字幕与按需模板时间、编写 `storyboard.md` 全局总览——含「widgets、component 参考实现与转场使用表（标注全屏或局部 `region`）」「必用素材覆盖表与单场景分配表」「视觉场景切分总览」；**禁创建 `composition/compositions/` 下任何文件**）。主 agent 验收 `design.json`、`scene-config.json` 与 `storyboard.md` 全局总览。凡真实素材或既有方案不能直接讲清的概念（含混合场景的原创段），总览应在 `carry` 旁写明**主体动作**。若只列标题或技术栈、没说谁怎样变化，交回重新构思，再放行。
2. **阶段 B（逐场景生成循环：先想象写详案，再写该场代码）**：按 `scene-config.json` 顺序，**每次聚焦 1 个视觉场景**（极短相连过场最多 2 个）派发：要求子 agent 完整读入该场对应的 `scene-plan.json` 的 **`content_plan`** 与 **`intent`** 及旁白/时间戳/素材，**先做合理画面想象并将本场景详细表现计划追加落盘至 `storyboard.md`**（明确画面构思、区域分工、时间演进、是全场景即时生成 / 单场组合多个 `components/` / 混合路径、搭配的 `motions/` 与技术载体），再据此写出 `composition/compositions/<scene>.{html,mjs}`（不改其他场景与 `index.html`、不跑检查）。主 agent 逐场核验详案与代码双落盘，**禁事后补写详案**。原创段须标出**动作对照**（同场两个能看清变化的全片秒及可见状态，`begin_s ≤ 前 < 后 < end_s`），仅供抽帧，不规定镜头、节拍或隐喻。核对代码确有驱动对应主体的动作；若只换了字或移动背景却没演出关系，退回本场重做再推进。
3. **阶段 C（总装挂载）**：全部视觉场景落盘后，派轻量总装小批拷入所需 `modules/` 资产（含 `widgets/`、`transitions/`、`transitions/shared/transition-region.mjs`、`components/shared/`、`textures/` 等）并编写 `composition/index.html`；转场保持 `composition/transitions/<tr>/` 与 `composition/transitions/shared/` 的相对结构，勿扁平化进 `compositions/`（10 个转场的 `.mjs` 依赖 `../shared/transition-region.mjs`）。

#### 8.3 — 主 agent 校验与渲染

1. **Storyboard 与素材演绎核对**（catalog 适用时含素材核对）：
   - `storyboard.md` 包含全局总览与逐场景详细表现计划，明确每场的 `intent`/`content_plan` 对应画面构思、与上一场的跨场衔接（`carry`）、主体关系、时间演进、表达路径（全场景即时生成 / 多 component 组合 / 混合）、实际读入的 `components/`/`motions/`/`transitions/` `.md` 路径与匹配理由，以及 template / layout / 区域分配与已安装的第三方品牌徽标清单（如有，须经 `scripts/install-logos.py` 安装并标 `data-media-role="logo"`）；
   - 论文模式 `required_material_refs` 关键图 / 表在 storyboard 覆盖表与实际画面中全部出现（禁以“选为候选”冒充已上屏）；
   - 符合场景内容的通用素材已优先考虑采用；真实素材遵守单场景分配（非技术深讲未跨场重复；同一张技术图深入讲解已合并延长场景，或在相邻连续场景间保持无过场视口衔接）；
   - 原创讲解用 `SVG`、`Canvas 2D` 或 `Three.js` 演绎 `content_plan`，可用 `GSAP` 编排动作；真实素材控制用 `GSAP`，静态外观遵循落盘 design。对照详案检查：遮住字幕和解释文案，能否跟踪主体、看出关键关系或结果？仅文字动效、装饰或转场不能代替演绎，选了模块也不例外。删去只复述旁白的解释性文案，原创段屏上可见汉字控制在参考上限 ≤ 50 字（不含字幕），让主体可见。真实证据、必要标签与单位、标题接缝、文字本身是讲解对象或用户明确指定的画面按实际任务验收，不强加动作或删减原文。
2. **中心化检查与渲染**：主 agent 运行 `cd {work_dir}/{topic_name}/composition && npx hyperframes check` 与 `composition-handoff.md` 中的 `scripts/check-composition.py ... --output {work_dir}/{topic_name}/composition/check-composition.json`，阻塞 `findings` 或意外 `warnings` 按 `scene_id` 派小批修复后重检至 `verdict == "pass"`，随后在 `composition/` 渲染出 `composition/renders/final.mp4`。
3. **状态脚本验收**：运行 `python3 scripts/pipeline-status.py {work_dir}/{topic_name}`。若 `next_phase` 仍为 Phase 8（`missing` / `corrupt` 看 `problems`，`redo` 看 `redo_reason`），派小批限定范围修复并重检/重渲染，修完 `--finish` 后进入 Phase 9。
