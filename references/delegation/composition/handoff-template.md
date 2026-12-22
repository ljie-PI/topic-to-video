# composition-handoff 模板（Phase 8 — composition）

`scripts/prepare-handoff.py <ws> composition` 读取本文件里的 markdown 代码块，把 `{{name}}` 占位符换成实际值，写出 `{work_dir}/{topic_name}/composition-handoff.md`；同一次调用还会把委派包和 `modules/` 物化到工作区，但不预选 design、不预装字体；实际全片外观写入 `composition/design.json`。主 agent 不手写 handoff；有占位符没被替换时脚本报错退出。

五个小节固定为 `## Coding Agent`、`## Inputs`、`## Outputs`、`## Required References`、`## Additional Instructions`，标题不变；Additional Instructions 没有额外指令时写 `None`，但小节始终保留。

占位符取值（命令里的 skill 脚本用 skill 根目录的绝对路径，design.json 与 scene-config 都指向本阶段产物）：

| 占位符 | 取值 |
|---|---|
| `{{topic_name}}` / `{{ws}}` | 工作区目录名 / 工作区绝对路径（散文里用裸路径） |
| `{{ws_q}}` / `{{skill_root_q}}` | 上两者的 shell 引号版：**命令行里必须用这一对**（路径可能含空格），散文里不用 |
| `{{skill_root}}` | skill 根目录的绝对路径 |
| `{{coding_agent}}` / `{{coding_model_instruction}}` | 按 `inputs.json.delegation.composition` 与全局 `coding_agent` 解析的有效 agent / model；未指定 model 时模型说明为空 |
| `{{orientation}}` | 全片固定的画布朝向约束；全片 design 与逐场景 template / layout 不是准备前提，均由本阶段根据内容决定 |
| `{{material_catalog}}` | catalog 适用时（联网抓素材，或论文模式）：catalog 的路径；否则“无（无可用素材）” |
| `{{required_references}}` | 按叠加顺序编号：基础指令 → 视觉叙事与原创动画指南（`visual-storytelling.md`）→ scene-config 数据契约 → `modules.md` → `designs.md` 目录与共享契约 → layout 目录（`layouts.md`，可借用的 preset）→ 模板目录（`templates.md`，按场景借用）→ widget 索引（`widgets/widgets.md`，按需读要挂载的 widget 文档）→ 场景表达入口（`components/components.md`，多方案可选、非必需，单场可组合多个或全场景即时生成）→ 动效原语目录（`motions/motions.md`，可独立用也可顺 component 链接选用）→ 转场目录（`transitions/transitions.md`，11 个固化转场，均支持全屏与 `params.region` 局部区）。具体 `<主题>.md` 与模块文档在选定后按需阅读。它们是发现入口，不是采用清单；全部指向工作区副本 |
| `{{additional_instructions}}` | `inputs.json` 的 `composition_requests` 逐条列出；没有写 `None`。各条要求的作用范围以用户表述为准（某个叙事场景 / 某个视觉场景 / 整片），未说明时按整片应用 |
| `{{transcript_q}}` / `{{narration_q}}` / `{{offsets_q}}` / `{{script_txt_q}}` | 确定性字幕生成的四个上游 |
| `{{subtitle_units_q}}` | 字幕单元的最终位置：`{{ws}}/composition/assets/subtitle-units.json` |
| `{{template_cues_q}}` / `{{template_timeline_q}}` | 模板时间锚点的 cue 声明与它的时间文件 |
| `{{timeline_q}}` | Phase 7 的不可变时间轴 |
| `{{check_report_q}}` / `{{composition_dir_q}}` / `{{scene_config_q}}` / `{{narration_audio_q}}` / `{{design_json_q}}` | scene-config、字幕生成、自查与报告的路径 |

```markdown
# composition-handoff — {{topic_name}}

## Coding Agent

{{coding_agent}}
{{coding_model_instruction}}

## Inputs

### Agent 阅读与画面资源

- 工作区：{{ws}}/
- {{ws}}/voice_clone/narration.mp3：生成的配音（唯一音频来源，不重生成 TTS）
- {{timeline_q}}：Phase 7 不可变的段落与 cue 时间轴（提供真实语音锚点，本阶段只读不改）
- material-catalog.json：{{material_catalog}}
- 素材 ref 解析：图片 / 视频用 `<slug>/<id>`（图片 `local_path` 相对 `harvest_page/`），视频 clip 用 `<slug>/<video_id>:<start>-<end>` 并解析到相对工作区根的无音轨 `selected_clips[].clip_path`
- {{ws}}/scene-plan.json：叙事层场景规划（供参考 `intent` / `content_plan` / `material_candidates`；可自主合并 / 拆分视觉 scenes、决定逐场景 template / layout 与演绎方式，素材与动画约束守基础指令第一、四部分）
- {{ws}}/script.txt：显示稿（旁白与屏幕文字的文本来源，不能改）
- {{ws}}/inputs.json：orientation {{orientation}}（全片固定画布约束）；用户画面与风格要求见 Additional Instructions（`composition_requests`，按表述的作用范围应用）
- 字体目录：{{ws}}/composition/assets/fonts/（选定 design 后由你安装；不使用系统字体）

### 仅供工具读取

- {{transcript_q}}：本轮音频的 fresh transcript（词级时间戳；字幕唯一的时间来源）
- {{narration_q}} + {{offsets_q}}：朗读稿与逐字映射表（把时间还原到显示稿）

这些文件只作为下面字幕 / cue 对齐命令的参数；正常流程不阅读或复述其全文，也不拿它们重新理解或改写旁白。执行命令后读取生成的字幕单元与 cue 时间；仅在工具报错且必须诊断时读取相关句子或时间窗口，不重复加载全部文本。

## Outputs

写到工作区（{{ws}}/）：

- {{design_json_q}}：全片 design 机器契约（`version` / `source` / `preset` / `tokens` / `min_font_px`，规则见 `modules/designs/designs.md`）
- {{scene_config_q}}：最终视觉场景机器配置（schema 见 scene-config 契约文档；按「用户要求 → 内容驱动方案 → 按需选择可复用实现」逐视觉场景定方案，落盘完整 `regions` / `caption`）
- {{subtitle_units_q}}：最终字幕单元（在 `scene-config` 写出后由下方命令按各 scene 落盘 `caption` 生成；保留已有用户编辑，仅改画面 / 重渲染不覆盖）
- {{ws}}/composition/storyboard.md：阶段 A 写全局总览（含 widgets、component 参考实现与转场使用表、素材覆盖与分配、切分与 `carry`）；阶段 B 先追加单场详案（构图、时间演进、表达路径、选用模块与载体），再写代码。原创段按基础指令在总览写「主体动作」，在详案列短标注（参考 ≤ 50 汉字，不含字幕）并标「动作对照」（全片秒，仅供抽帧），让主体动作讲清概念。
- {{ws}}/composition/index.html + {{ws}}/composition/compositions/：HyperFrames 工程与逐场景拆分的子合成（`compositions/<scene>.{html,mjs}` 逐个落盘，防巨型单文件超限）
- {{ws}}/composition/check-composition.json：渲染前检查报告（最终 `verdict` 必须为 `pass`，并逐条复核处理 `warnings`）
- {{ws}}/composition/renders/final.mp4：渲染产物

先读旁白与叙事规划，按 `modules/designs/designs.md` 选定 design，初始化工程（若 `composition/` 不存在）、安装字体并写 {{design_json_q}}（不用系统字体；选定后将 `<design>` 换成实际字体包名）：

- cd {{ws_q}} && npx hyperframes init composition/（仅当 `composition/` 目录不存在时）
- bash {{skill_root_q}}/scripts/fonts-download.sh {{composition_dir_q}}/assets/fonts --theme {{ws_q}}/modules/designs/<design>
- 品牌徽标（可选，仅展示已收录第三方品牌标志时按需离线安装，上屏标 `data-media-role="logo"`）：
  - 查询：source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/install-logos.py --list --search <kw>
  - 安装：source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/install-logos.py {{composition_dir_q}}/assets/logos --names <id1,id2> --mode light

然后写 {{scene_config_q}}，再生成字幕单元（排版参数由各 scene 落盘的 caption 决定，分段由脚本完成）：

- source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/align-narration.py \
    --mode subtitles \
    --transcript {{transcript_q}} \
    --narration {{narration_q}} \
    --offsets {{offsets_q}} \
    --script {{script_txt_q}} \
    --scene-config {{scene_config_q}} \
    --narration-audio {{narration_audio_q}} \
    --units-output {{subtitle_units_q}}

模板时间锚点（仅用到模板时需要）用同一次对齐取时间：在 {{template_cues_q}} 里按 cue 声明的形状（`scene_id` / `paragraphs` / `cues`，不需要完整的场景规划字段）声明要卡点的原句，再让 timing 模式定位它们：

- source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/align-narration.py \
    --mode timing \
    --transcript {{transcript_q}} \
    --narration {{narration_q}} \
    --offsets {{offsets_q}} \
    --script {{script_txt_q}} \
    --scene-plan {{template_cues_q}} \
    --timeline-output {{template_timeline_q}}

渲染前自查（全部通过再渲染）：

- cd {{composition_dir_q}} && npx hyperframes check
- source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/check-composition.py {{composition_dir_q}} \
    --scene-config {{scene_config_q}} \
    --design {{design_json_q}} \
    --subtitle-units {{subtitle_units_q}} \
    --output {{check_report_q}}
- 每个 scene 的中点截一张快照目检

## Required References

以下编号项按顺序阅读（模块目录是发现入口，不是采用清单；叠加顺序与冲突处理见 {{ws}}/references/delegation/conventions.md）：

{{required_references}}

**按需深读提示**：阶段 A 和每批阶段 B 先读 `visual-storytelling.md`，把概念拆成活动主体与动态机制，不必把思考步骤写成答卷。模块目录仅为发现入口，`components/`、`motions/`、`transitions/` 可以全不用。`components/components.md`（非必需，可全场景即时生成、单场组合多个方案或混合）与 `motions/motions.md`（可独立作用于自创元素，也可顺着 component 文档链接选用）均按逐场景详细表现计划按需读入；需要转场时按 `transitions/transitions.md` 读具体 `<tr>/<tr>.md`，并按需决定覆盖全画布或用 `params.region` 限定在主展示区（如 `presenter` 模式的 `main` 区）。也可按层与关键字快速检索模块清单（减少整篇翻目录开销）：

- source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/module-catalog.py search --modules-dir {{ws_q}}/modules --layer motions --query <kw>

## Additional Instructions

{{additional_instructions}}
```
