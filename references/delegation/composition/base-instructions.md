# Composition 基础指令

## 一、不可变输入与素材

- 配音唯一来源 `voice_clone/narration.mp3`；禁止改写显示稿、重做 TTS、修改 Phase 7 时间轴或靠挪时间凑效果。真实 cue 是动作锚点，不按字数猜秒。
- 图片/视频 ref 为 `<slug>/<id>`；图片 `local_path` 相对 `harvest_page/`。片段 ref 为 `<slug>/<video_id>:<start>-<end>`，解析相对工作区的 `selected_clips[].clip_path`，用无音轨片段。
- A 分配素材，B 只取本场 ref 与元数据，禁批量打开全库原图。用户必用素材须覆盖；同一素材默认单场负责。连续深讲同图可跨相邻场沿用、保持状态，不加无意义过场，不重复介绍。
- 离线安装字体：`scripts/fonts-download.sh <composition>/assets/fonts --theme <modules>/designs/<id>`，不依赖系统字体。第三方 logo 用 `scripts/install-logos.py` 查询安装，上屏标 `data-media-role="logo"`，不自造近似商标。

## 二、机器契约

| 产物 | 硬规则 |
|---|---|
| `design.json` | 全片唯一主题契约：version/source/preset/tokens/min_font_px；用注册 ID 确定性展开，不要求 A 阅读主题正文 |
| `scene-config.json` | 严格遵循 scene-config.md 与 `scripts/scene_config.py`；真实 regions/caption 完整落盘，不新增任务包、创意或追踪字段 |
| 字幕 | `scripts/align-narration.py --mode subtitles` 从 transcript/narration/offsets/script 与 scene-config 生成；已有用户编辑有效，只改画面不得覆盖 |
| 模板锚点 | `scripts/align-narration.py --mode timing` 用原句 cue 与真实朗读对齐；不读字数估时，不硬改语音窗口 |
| 场景代码 | `composition/compositions/<scene_id>.{html,mjs}`，以绝对全片秒对齐；布局仅在 main 可用区域内演绎，字幕不得遮挡 |

## 三、五角色与 A/B/C 隔离

1. 主 agent：运行工具、验收文件、串行派发；不手写修补场景 HTML。
2. A 全局定调：仅 content_plan 摘要、总长、素材摘要/必用清单、用户要求与 catalog 短摘要；产出主题、区域、分配与交接，不读模块正文。
3. B 选型：每次独立会话仅一个 scene，取消极短两场合派。只读 `.bundles/<id>.json` 与约束摘要，不能读整份 scene-plan/timeline/catalog/storyboard 或前场源码。
4. B 实现：确认 ID 后仅展开所选配方必要部分；本场源码与 4–5 行详案落盘后验收，再放行下一场。失败重选要用干净任务包，不能连续试读正文。
5. C 总装：只看场景顺序、挂载清单与资源复制命令，不选模块、不读场景创意正文。按清单挂载后由主 agent 检查、抽帧、渲染。

## 四、内容演绎与模板选择

先用一句话说清观众要看见谁发生什么变化，或要读清哪一处证据。以本场有效的用户要求、素材、数据、可用区域和真实语音窗口为准。

阶段 A 只查主题、布局、常驻组件、注册体裁包与场间交接的摘要，不选单场 `effects/`、不读具体模块正文。阶段 B 仅针对本场调用 `shortlist`（或 `search`）查短候选，先定 1 个主效果，可加 1 个解决不同问题的局部技巧；真实素材已讲清时可直接展示，无合适项就走原创兜底卡。

仅允许阶段 B 本场子会话在确认 ID 后调用 `resolve` 读取所选配方的必要部分。先向 `storyboard.md` 追加 4–5 行极短结构化详案（首态、关键变化、终态、2 个动作对照全片秒），再写代码。阶段 C 按清单总装。

详案约定：`## <scene_id>` 下用 `首态：`、`关键变化：`、`终态：`、`effect_id：`、`动作对照：<全片秒/可见状态> → <全片秒/可见状态>`；两秒均在本场窗口内。下场首态也是交接要求。只描述本场事实子集，不复述上游全文。

- 依据 energy 过滤：calm 稳定阅读、moderate 清楚响应、high 强节拍；不一刀切禁呼吸/漂浮，但运动须服务主体关系。
- 原创/混合原创场才按需加载 `modules/effects/shared/fallback-card.md` 与 `principles.md`。真实素材直接展示不必加载。
- `content_plan` 是唯一必需内容字段，兼容旧 intent 但不要求提供；不向 scene-config 塞创意说明。
- 注册 pack 仅供选型；无 JSON 与固化场景代码者不作为 available_templates 注册。

## 五、交付

资源按 `asset-manifest.json` 的 files 清单复制，保留 modules 内相对结构，尤其 transitions 对 `../shared/transition-region.mjs` 的依赖；包括实际使用的 widgets、effects/shared 与 textures。

主 agent 运行 `npx hyperframes check`、`scripts/check-composition.py`，检查字幕、字体、logo、区域与时长；每场中点与动作对照秒抽帧，处理 warnings 后渲染。不得把检查结果当作主体表达已经成立的证明。
