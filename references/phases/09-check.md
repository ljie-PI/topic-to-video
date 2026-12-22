# Phase 9 — 成片检查

## 输入

- `composition/renders/final.mp4`（Phase 8 渲染成片）；
- `composition/design.json`（Phase 8 落盘的 preset / custom 外观基线）；
- `composition/scene-config.json`（最终视觉场景机器配置与全片秒；本阶段抽帧、`scene_id` 归属与反馈范围均以它为准）；
- `composition/check-composition.json` 与 `composition/storyboard.md`（供 vision 检查定向复核渲染前留下的非阻塞 `warnings` 及场景设计意图）；
- `inputs.json`（`qa_level`、可选布尔开关 `bgm` / `cover`）；
- `search-notes.md`（可选，Phase 4 记录的来源限制；`bgm = false` 且 `cover = false` 在本阶段直接交付时一并说明）。

## 输出

- `qa/`（contact sheet 拼图 `qa/sheet_NNN.jpg` + `qa/qa-report.json`）。

## 完成判据

- `qa/qa-report.json` 存在且只含 `findings` + `verdict` 两个字段（修复轮收尾后 `verdict` 为 `pass` 或 `handed_off`）。

## 执行后自检

按下方 9.1–9.4 完成确定性检查、contact sheet 与按 `qa_level` 的 vision 检查后，按问题性质定向回退（最多修复 2 轮）：

- **交回 Phase 8 composition agent（限定受影响 scene 修复）**：黑屏、冻结、音画时长不符、渲染残缺；`required_material_refs` 必用图 / 表未上屏或看不清；贴合场景的可用通用素材被无故弃用；非技术深讲违规跨场复用素材，或连续深讲同一张技术图时加了打断性过场 / 未推进局部 zoom；原创讲解退化为文字卡片（包括会动的字卡）或只有装饰在动。
- **回退更早阶段**（按 `references/pipeline-control.md` 定位）：画面与旁白逻辑错位属叙事或场景规划问题，不靠硬改画面掩盖。
- **两轮未收敛**：2 轮修复后 finding 数未继续下降时，置 `verdict: "handed_off"` 连同 contact sheet 交由用户定夺，禁无限重试或伪造 `pass`。

## 下一步

运行 `python3 scripts/pipeline-status.py {work_dir}/{topic_name}`：

- `bgm` 缺省或为 `true`：进入 Phase 10（`10-mix`）混入背景乐；
- `bgm = false` 且 `cover` 缺省或为 `true`：跳过 Phase 10，进入 Phase 11（`11-cover`）生成多尺寸封面后统一交付；
- `bgm = false` 且 `cover = false`：跳过 Phase 10 与 Phase 11（`next_phase` 为 `null`），直接交付 `composition/renders/final.mp4` 与 contact sheet，并按 9.5 汇总可选的素材限制。

## 护栏

- **全程禁止全片逐秒密集抽帧。** 统一用 `scripts/check-render.py` 做容器 / 黑屏 / 冻结检测，再用 `scripts/make-contact-sheet.py` 按视觉 scene 抽帧拼成 2×2 sheet 供视觉检查。
- **修复轮改过画面必须重跑 `check-composition` 并重新渲染 `final.mp4`（最多 2 轮）。** 禁只改源码不重渲染就复检。

---

成片 QA 按 `inputs.json` 的 `qa_level`（缺省为 `standard`）分四步执行：

| 档位 | 渲染前检查（Phase 8） | 确定性检查 | contact sheet | vision 检查 |
| --- | --- | --- | --- | --- |
| `quick` | 做 | 做 | 生成（仅给用户过目，不做 vision） | 不做 |
| `standard` | 做 | 做 | 做 | 做 |
| `strict` | 做 | 做 | 做（额外帧见下） | 做 |

#### 9.1 — 确定性检查（所有档位都做，主 agent 执行）

```bash
python3 scripts/check-render.py \
  --video {work_dir}/{topic_name}/composition/renders/final.mp4 \
  --inputs {work_dir}/{topic_name}/inputs.json \
  --timeline {work_dir}/{topic_name}/composition/scene-config.json
```

脚本一次输出四类检查结果 JSON（`verdict` 为 `pass` / `fail`，另附非阻塞 `warnings`）：

- **ffprobe 容器检查**：含音轨；容器与音轨时长差 ≤ 0.5s；分辨率精确匹配 `orientation`（横屏 `1920×1080`、9:16 竖屏 `1080×1920`、3:4 竖屏 `1080×1440`，两档竖屏不互代）。
- **黑屏检测**：ffmpeg `blackdetect`（默认 ≥ 0.5s 报警，另报片尾黑尾）。
- **冻结检测**：ffmpeg `freezedetect`（默认 ≥ 4s 报警，`--freeze-threshold` 可调）。
- **轻量像素 QA**（单次低分辨率灰度流解码，可用 `--skip-pixel-qa` 跳过）：
  - `local_flash`（阻塞 finding）：检测前后帧一致、仅中间单帧局部突变（≥ 4×4 缩略块）的单帧闪黑/闪白/渲染坏块；
  - `content_freeze`（非阻塞 warning）：按 `scene-config.json` 的 `content` 区域掩码（无 `regions` 时默认排除底部 15% 字幕带）检测主体长时间静止（默认 ≥ 6.0s，`--content-freeze-threshold` 可调，忽略片尾 1.2s），用于捕获被滚动字幕掩盖的静默场景。

黑屏 / 冻结 / 像素检测结果均按 `composition/scene-config.json` 的 `[begin_s, end_s)` 归属 `scene_id`（落点在区间外时取中点最近的 scene）。

#### 9.2 — contact sheet（所有档位都生成，quick 到此为止）

```bash
python3 scripts/make-contact-sheet.py \
  --video {work_dir}/{topic_name}/composition/renders/final.mp4 \
  --timeline {work_dir}/{topic_name}/composition/scene-config.json \
  --inputs {work_dir}/{topic_name}/inputs.json \
  --output-dir {work_dir}/{topic_name}/qa
```

**动作对照**：执行上面的命令时，主 agent 根据 `storyboard.md` 里原创演绎的分拍追加 `--motion-pair <scene_id> <前> <后>`（可重复，例如 `--motion-pair scene_3 12.4 14.8`，换成真实全片秒）。`standard` 选首个原创讲解及有 `content_freeze` 或其他疑点的原创场景，`strict` 覆盖每个原创讲解场景；`quick` 或没有原创演绎时不加。旧详案没标对照时，从已有分拍选取动作前和结果可辨的时刻，避开切点与遮场，不凭空估时。两点须在同场 `[begin_s, end_s)` 内；对照帧在 sheet 最前面按行左右并排（`motion_before` / `motion_after`），不替代基础抽帧。

脚本每 4 帧拼一张 2×2 `qa/sheet_NNN.jpg`，标注 `scene_id` + 帧类型 + 时间戳。基础抽帧按 `qa_level` 决定：

- `quick` / `standard`：每个视觉 scene 中点抽 1 帧（`quick` 档输出 `vision_check_required: false`，仅供用户预览）；
- `strict`：除中点帧外，额外抽**每个视觉 scene 入场帧**（起点 + 0.25s）与**每个切点前后三帧**（切点前 0.4s / 切点 / 切点后 0.4s）。

#### 9.3 — vision 检查（`vision_check_required` 为 true 时，主 agent 执行）

结合 `composition/check-composition.json` 的 `warnings`、`check-render.py` 的 `content_freeze` `warnings` 与 `composition/storyboard.md`，按本次返回的 `sheets` 逐张查看 `qa/sheet_NNN.jpg`（同时交用户过目），核对 5 项：

1. **渲染完整性**：无缺帧、单帧闪块或渲染中断残帧；
2. **内容与动画演绎**：画面符合旁白与 `content_plan`。原创讲解先忽略字幕和解说字块，观察「动作对照」中主体发生了什么变化，再与详案核对。若只看见文字轮换、装饰运动，解释文案过多（如原创段显著超 50 汉字参考上限或堆叠成文字卡片），或动作传达了相反的条件 / 因果，记 vision finding `visual_storytelling`，在 `issue` 里写清预期与画面实际差异。不要把证据阅读、必要标注、标题接缝、文字本身是讲解对象或用户指定的排版误判为缺陷。`content_freeze` 仍须核对是有意停留还是死屏；
3. **素材清晰度与单场景分配**：复核 `warnings` 中的可视占比、源片失焦/压缩马赛克或过度缩放模糊；非技术深讲未跨场重复素材；连续深讲同一张技术图的相邻场景切点无打断性过场，并推进局部 zoom 焦点（而非整图静止只换文字）；
4. **主题质感与作用域**：符合 `composition/design.json` 的配色、细线层级与透纸纹质感，单 scene 限定的 token 覆盖未外泄；
5. **版式清爽无复读**：无明显空洞、错位、文字出框/遮挡，主副展示区（`main` / `side`）无重复文案堆砌。

中点帧不能证明动作是否存在。对照帧看不清关键触发过程、未采对照的场景有疑点，或需确认连续技术图切点与局部推进时，按 `storyboard.md` 定点补抽 `final.mp4` 的相关帧再下结论；纯审美层面的缓动观感交给用户在预览中判断。

#### 9.4 — qa-report.json 与修复轮

合并确定性检查与 vision 结果写入 `qa/qa-report.json`（仅含两个顶层键）：

```json
{
  "findings": [{"scene_id": "scene_3", "check": "black_screen", "issue": "...", "time_s": 12.5, "frame": null}],
  "verdict": "pass"
}
```

每条 finding 统一为 `{"scene_id": str, "check": str, "issue": str, "time_s": float|null, "frame": str|null}`：`time_s` 填检测或快照时刻，没有对应时刻填 `null`；确定性 finding 原样拷入且 `frame: null`，vision finding 的 `frame` 填对应 sheet 路径。`verdict == "fail"` 时进入修复轮：

1. 将 findings 按 `scene_id | time_s | defect | fix | re-checked frame` 形式交回 Phase 8 composition agent，**只改受影响的 scene**；`visual_storytelling` 问题按缺陷修订该场详案，精简多余文案或重构主体动作，再改代码，复验用新渲染的动作前后帧；
2. 若修改了 composition 源码或契约文件，**必须重跑 `check-composition --output` 并重新渲染 `final.mp4`**；随后全片重跑 `check-render.py`，vision 仅抽帧复核受影响 scene（无需重拼整套 sheet）；**阻塞类视觉缺陷（文字裁切、元素重叠、单帧闪烁、空卡片、转场残留）只能凭重渲染后 `final.mp4` 解码出的新抽帧复验关闭**，禁仅看源码 / HTML 快照或口头以“可接受 / 轻微”放行；
3. **最多 2 轮**；finding 数不再下降则置 `verdict: "handed_off"` 连同 sheet 交用户定夺。

#### 9.5 — 无 BGM 且无封面（`bgm = false` 且 `cover = false`）直接交付时的素材限制说明

`bgm = false` 且 `cover = false` 跳过 Phase 10 / 11 直接交付 `final.mp4` 与 contact sheet 时，若工作区存在 `search-notes.md`，按 `references/phases/10-mix.md` 的「10.2 交付时说明素材限制」一并向用户说明受限来源与补抓方式（不计入 `qa-report.json`）。
