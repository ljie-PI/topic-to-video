# Phase 8 — composition（委派 coding agent）

## 输入

工具读取 inputs.json、scene-plan.json（content_plan 单字段即可，兼容旧 intent）、script.txt、transcribe/timeline.json、material-catalog.json。配音唯一来源 voice_clone/narration.mp3；transcribe/transcript.json、narration.txt、narration-offsets.json 仅供对齐工具读取。不可改上游旁白与时间轴。B 不读这些整份文件，只读本场裁切包。

## 输出

- composition/design.json
- composition/scene-config.json
- composition/assets/subtitle-units.json
- composition/storyboard.md
- composition/index.html
- composition/compositions/
- composition/check-composition.json
- composition/renders/final.mp4
- composition/.bundles/<scene_id>.json 与 <scene_id>-constraints.json（派生文件，不污染 scene-config）

## 完成判据

公共接口校验 design 与 scene-config；scene 区间覆盖全片、regions/caption 完整；字幕用户编辑保留。storyboard 全局总览与每场 4–5 行极短结构化详案先于代码落盘。检查报告 verdict 为 pass，final.mp4 非空，pipeline-status.py 不再指向 Phase 8。

## 执行后自检

主 agent 运行 npx hyperframes check 与 scripts/check-composition.py，逐条处理 warnings；中点与动作对照秒抽帧核对证据、主体关系、字体、字幕、logo 与区域。之后渲染并交 Phase 9。

## 下一步

Phase 9 成片检查。

## 护栏

五角色严格隔离：主 agent 运行工具与验收，不写场景 HTML；A 全局定调；B 选型；B 实现；C 总装。B 两角色仅本场会话，严禁极短两场合派，不读前场源码或增长中的 storyboard 全文。配音与时间轴不可改；素材单场分配，同图连续深讲可沿用无过场视口。字体 scripts/fonts-download.sh 离线安装，第三方 logo 用 scripts/install-logos.py 安装并标 data-media-role="logo"。已有用户字幕编辑不得覆盖。

### 8.1 准备 A

```bash
source .venv/bin/activate && python3 scripts/prepare-handoff.py {work_dir}/{topic_name} composition
```

默认 --batch global。按返回 coding_agent/coding_model 与 dispatch_prompt 派发。物化包不等于读取正文：Required References 只有 base-instructions.md、scene-config.md、modules/modules.md。A 用 scripts/module-catalog.py shortlist/search 查预编译 modules/catalog.json，只选主题、布局、常驻组件、注册 pack 与交接，不选单场 effects，不提供正文展开命令。通过确定性展开工具生成主题与区域并安装字体，落盘 design、scene-config、字幕和全局总览后停止。

确定性展开命令：scripts/prepare-handoff.py <ws> composition --expand-design <id> 或 --expand-layout <id>。

### 8.2 单场 B

逐场串行执行 prepare-handoff.py <ws> composition --batch scene --scene-id <id>；原创/混合原创加 --original，才纳入 fallback-card.md 与 principles.md。工具从 source_scene_ids 与真实窗口裁切任务包，包括原文、真实 cue、字幕、本场素材、regions/caption、主题五行摘要、上场末态、下场首态与前两场 effect_id。B 只针对约束摘要调用 shortlist --context，确认 ID 后仅本场可 resolve 所选配方必要部分。

先追加 4–5 行极短结构化详案：首态、关键变化、终态、effect_id、动作对照（两个全片秒及可见状态），再写 compositions/<scene_id>.{html,mjs}。主 agent 核验双落盘再派下一场，禁止事后补案。

### 8.3 总装 C

执行 prepare-handoff.py <ws> composition --batch assemble，仅场景顺序、挂载清单与资源复制命令，不读模块或创意正文、不提供正文展开入口。asset-manifest.json 的 files 为模块相对路径；--copy-assets 保留 modules/widgets、modules/transitions 与 shared 相对结构（尤其 ../shared/transition-region.mjs）、effects/shared 与 textures。挂载 index.html 后主 agent 运行检查、渲染和 pipeline-status.py。
