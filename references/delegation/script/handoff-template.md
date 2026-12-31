# script-handoff 模板（Phase 6 — 脚本与场景规划）

`scripts/prepare-handoff.py <ws> script` 读取本文件里的 markdown 代码块，把 `{{name}}` 占位符换成实际值，写出 `{work_dir}/{topic_name}/script-handoff.md`。主 agent 不手写 handoff；有占位符没被替换时脚本报错退出。

五个小节的标题固定不变；Additional Instructions 没有额外指令时写 `None`，但小节始终保留。

占位符取值（路径全是绝对路径；命令里的 skill 脚本用 skill 根目录的绝对路径）：

| 占位符 | 取值 |
|---|---|
| `{{topic_name}}` / `{{ws}}` | 工作区目录名 / 工作区绝对路径（散文里用裸路径） |
| `{{skill_root}}` | skill 根目录的绝对路径（散文里用） |
| `{{skill_root_q}}` / `{{venv_activate_q}}` | skill 根目录 / venv activate 脚本的 shell 引号版：**命令行里必须用引号版**（路径可能含空格） |
| `{{script_txt_q}}` / `{{lexicon_q}}` / `{{output_dir_q}}` | make-narration 命令里三条路径的 shell 引号版 |
| `{{coding_agent}}` / `{{coding_model_instruction}}` | 按 `inputs.json.delegation.script` 与全局 `coding_agent` 解析的有效 agent / model；未指定 model 时模型说明为空 |
| `{{duration}}` / `{{language}}` / `{{input_mode}}` | `inputs.json` 的对应字段 |
| `{{material_catalog}}` | `fetch_materials` 为真：catalog 的路径；图片 / 视频 ref 用 `<slug>/<id>`，clip 用 `<slug>/<video_id>:<start>-<end>`；否则“无” |
| `{{required_references}}` | 按叠加顺序编号：基础指令（工作区副本，含三句开场钩子、论文模式解说结构与素材引用格式）。模板是 composition 的选择，不在这里 |
| `{{additional_instructions}}` | `inputs.json` 的 `narration_requests` 逐条列出；没有写 `None` |

```markdown
# script-handoff — {{topic_name}}

## Coding Agent

{{coding_agent}}
{{coding_model_instruction}}

## Inputs

- 工作区：{{ws}}/
- research-brief.md：{{ws}}/research-brief.md
- material-catalog.json：{{material_catalog}}
- inputs.json：{{ws}}/inputs.json（目标时长 {{duration}}、语言 {{language}}、input_mode {{input_mode}}）

## Outputs

写到工作区根目录（{{ws}}/）：

- {{ws}}/script.txt：显示稿，段间空行分隔（规则见基础指令）
- {{ws}}/tts-lexicon.json：词表，JSON map（显示形式 → 朗读形式）
- {{ws}}/scene-plan.json：叙事层场景规划（schema 与单字段 `content_plan` 规则见基础指令：首句交代理解目标，余下 1–2 句保留事后无法从旁白猜回的具体对象、因果条件、暂停 / 作用范围、限制、旁白类比与原图区域 / 素材对应；简单引语或定义无需硬编剧情；素材引用用 `<slug>/<id>` 或 `<slug>/<video_id>:<start>-<end>`；只写内容、因果与证据落点，不写分步画面动作、镜头、排版或动效剧本；画面构思与动效全部归 Phase 8 composition，严禁 `template_scene / component_hints / pattern_hints / beats`）
- {{ws}}/narration.txt + {{ws}}/narration-offsets.json：由脚本确定性生成，禁手写——
  source {{venv_activate_q}} && python3 {{skill_root_q}}/scripts/make-narration.py \
    --script {{script_txt_q}} --lexicon {{lexicon_q}} --output-dir {{output_dir_q}}

## Required References

按顺序阅读（叠加顺序与冲突处理见 {{ws}}/references/delegation/conventions.md）：

{{required_references}}

## Additional Instructions

{{additional_instructions}}
```
