# 网页素材清晰度、关键区域采集与语义过滤执行计划

## 1. 已确定的方向

这份计划采用以下已确认决策，不再保留旧的整页长图方案：

1. **网页采集视口宽度固定为 1280 CSS px**，默认高度保留 1680 CSS px，即 `1280x1680`；截图使用 **DPR 2**。
2. **取消 `full_page=True` 整页截图**，不再生成 `page.png`，新素材不再使用 `type: "page-screenshot"`。
3. 保留并完善已有的原始图片、SVG、视频提取；新增**关键 DOM 信息块截图**与 **`<canvas>` 截图**。
4. 文字、表格、代码等 DOM 截图在采集时直接提取文字、章节、结构、字号和局部坐标，作为 `dom_semantics`。
5. Phase 5 不再把所有截图都交给 VLM 重新识别：DOM 语义充足的素材直接做**纯文本语义匹配与过滤**；光栅图、`<canvas>`、视频等仍按需要做视觉理解。
6. 下游不再依赖 DOM selector 或整页坐标猜测焦点。`focal_region` 是素材图片内的归一化视觉坐标；需要时由采集得到的 DOM 局部坐标或视觉核对提供证据。
7. Phase 8 和 QA 增加可计算的字号与源像素预算，不能靠提高视频码率掩盖上屏文字过小。

## 2. 问题与根因

现象：网页截图进入视频后，大量文字发糊、难以阅读。

根因按发生顺序分为：

1. **源图只有 1 倍像素**：当前 `new_harvest_context()` 固定 `device_scale_factor: 1`，整页截图使用 `scale='css'`。
2. **1680px 视口导致网页内容横向过宽**：即使纵向只截取关键区域，宽表格、代码块和正文容器仍可能达到 1200–1680 CSS px。
3. **上屏二次缩小**：当前主内容区宽度为：

   | 布局 | `main` 宽度 | 1680px 宽素材的缩放 | 16px 网页文字的有效字号 |
   | --- | ---: | ---: | ---: |
   | `portrait` / `portrait-presenter` | 940px | 0.56x | 约 9px |
   | `landscape-presenter` | 1048px | 0.62x | 约 10px |
   | `landscape` | 1728px | 1.03x | 约 16.5px |

4. **H.264 最后的有损编码**会继续损失细笔画与彩色文字边缘，但不是首要根因。

因此，**DPR 2 只增加细节储备，1280px 视口让网页在截图前重新排版，关键区域采集避免无关页面内容；三者缺一不可。**

## 3. 非目标

- 本计划不先调整 H.264 的 CRF、码率或 preset。源像素和有效字号均达标后仍模糊，再单独立项评估编码。
- 不引入 OCR 来重新识别已有 DOM 文本；只有纯光栅内容才依赖视觉理解。
- 不做自动视觉分割或让模型猜测网页 DOM 坐标。
- 不把所有普通段落、导航、页脚都保存成图片。普通叙述文字优先进入脚本，关键文字可在 Phase 8 原生重排。
- 不改变 YouTube / Bilibili 的下载方式和视频 clip 的切片选择机制。

## 4. 新流水线分工

```text
Phase 4：1280px / DPR 2 网页采集
  ├─ 原始图片 / SVG / 视频：沿用现有提取与下载
  ├─ 关键 DOM 块：截图 + dom_semantics + 子区域坐标
  ├─ canvas：浏览器合成截图 + 可见容器上下文
  └─ 不再生成整页 page.png

Phase 5：按素材类型分流
  ├─ DOM 语义充足：纯文本理解、话题匹配、过滤、阅读优先级
  ├─ 语义不足的 SVG / DOM 块：按需补看局部图
  └─ 光栅图 / canvas / 视频：VLM 理解、过滤、视觉 focal_region

Phase 8：按素材与 focal_region 呈现
  └─ 计算有效字号、源像素比；不达标则换区域、拆分或原生重排

Phase 9：自动检查
  └─ 拦截文字过小、源像素不足、焦点遮挡与错误裁切
```

DOM selector 只在 Phase 4 浏览器仍然打开时用于定位和截图，**不作为 Phase 5/8 的素材引用契约**。

## 5. Phase 4：采集改造

### 5.1 视口与截图倍率

- `--viewport` 默认值从 `1680x1680` 改为 `1280x1680`。
- `new_harvest_context()` 的 `device_scale_factor` 默认改为 `2`。
- 提供 `--screenshot-dpr {1,2}`，默认 `2`；`1` 只用于兼容调试和 1x/2x 对比。
- 元素截图使用 `locator.screenshot()`。无需 `full_page` 或 `scale='css'`；截图默认保留设备像素。
- `capture` 记录 `viewport: {width: 1280, height: 1680}`、`device_scale_factor: 2`、`css_size` 和实际 `pixel_size`。
- 允许调用方显式传其他视口尺寸，但文档默认和测试均以 **1280px** 为准。

1280px 是常见的桌面浏览器视口宽度，能减少内容横向铺开，同时避免意外切换成手机布局。它不保证所有块都可读：超宽表格、长行代码和固定宽度 Dashboard 仍需拆分或重排。

### 5.2 保留现有媒体提取并补齐边界

保留 `EXTRACT_IMAGES_JS` / `EXTRACT_VIDEOS_JS` 的现有职责：

- 下载 `<img>` 原始光栅图与外链 SVG；
- 序列化有实际内容的行内 `<svg>`；
- 下载原生 `<video>`，登记 YouTube / Bilibili 待下载项；
- 沿用懒加载触发、尺寸过滤、数量上限和失败告警。

补充 CSS `background-image` 候选：只采集有明确内容容器、尺寸达到内容素材阈值且非平铺装饰的背景图；保留元素 alt/aria-label、邻近标题和容器文本作为候选语义。纯渐变、纹理、重复图案跳过。

### 5.3 关键 DOM 信息块

候选类型：

- `table`：数据表、参数表、对比表；
- `pre`：代码、命令、配置与输出；
- 有标题的 `figure`：图注、图表容器；
- 具有明确边界的指标卡、仓库信息卡、榜单条目、结论 callout；
- 与当前关键表格/代码块直接相邻、理解它所必需的短标题或说明。

不默认截取：普通长正文段落、导航、页眉页脚、cookie 条、推荐列表、广告，以及仅由图标组成的装饰块。

组合规则：优先选择“标题 + 信息块”的最小完整语义容器，避免只截数据而失去列名、单位或图例；同时避免不断向父级扩张成整页。

去重与限量：

- 被更大语义容器完整包含的子块不重复截图；
- 文本、位置与尺寸相同的块去重；
- 每页候选顺序按文档阅读序；
- 初始上限建议 **12 个 DOM 块 / 页面**，超过时优先保留 `table`、`pre`、`figure` 与含标题的指标卡；这只是采集上限，Phase 5 仍须按话题过滤。

单块预算：宽或高超过 `8192` 设备像素、总像素超过 `16MP` 时不生成巨型截图，记录 `capture_status: "skipped_oversize"` 和原因，交由更小区域或原生重排处理。单块截图失败不中断整页采集。

### 5.4 `<canvas>` 采集

- 使用 **`locator.screenshot()` 截取浏览器合成结果**，不使用 `canvas.toDataURL()`：避免跨域贴图导致 `SecurityError`，也避免 WebGL 未启用 `preserveDrawingBuffer` 时读回空白。
- 若 ECharts、Chart.js 等图表的标题、图例、单位是旁边 HTML，优先截取尺寸合理的共同 `<figure>` / 图表容器；只有纯画布时截 `<canvas>` 本身。
- 跳过小于 `80x80 CSS px` 的装饰性画布、不可见画布和空白透明画布。
- 等待已加载字体与图片，并为动态图表留一个有界稳定窗口；超时后仍截图但记录 `stability: "timeout"`，不无限等待。
- `<canvas>` 本身没有可靠内部 DOM 文本语义，默认进入 Phase 5 视觉分析；可读取的容器标题、aria-label、图例文本一并保存。

### 5.5 新素材元数据契约

DOM / canvas 截图以独立文件存入 `images/`，例如 `block_001.png`、`canvas_001.png`。示意：

```json
{
  "id": "block_001",
  "type": "dom-block-screenshot",
  "local_path": "example/images/block_001.png",
  "width": 1440,
  "height": 520,
  "capture": {
    "viewport": {"width": 1280, "height": 1680},
    "device_scale_factor": 2,
    "css_size": {"width": 720, "height": 260},
    "pixel_size": {"width": 1440, "height": 520},
    "capture_status": "captured"
  },
  "dom_semantics": {
    "kind": "code",
    "heading_path": ["安装", "快速开始"],
    "text": "npm install example",
    "language": "bash",
    "text_px": 16,
    "children": [
      {
        "id": "line-1",
        "role": "code-line",
        "text": "npm install example",
        "bbox": {"x": 0.04, "y": 0.18, "w": 0.72, "h": 0.12}
      }
    ]
  }
}
```

字段约束：

- `width` / `height` 继续表示实际 PNG 像素尺寸，与现有下游一致。
- `capture.css_size` 表示网页渲染尺寸；`pixel_size` 与 PNG 尺寸一致。
- `dom_semantics.kind`：`prose` / `code` / `table` / `list` / `chart` / `ui` / `media`。
- `text_px` 取该块主要可读文字的代表字号，不能用极小的辅助标签拉低平均值；必要时按子块分别记录。
- `children[].bbox` 相对**该独立截图**归一化，不使用整页文档坐标；它可成为后续 `focal_region` 的证据。
- `dom_semantics` 中的文字是网页事实提取，不等同于“该素材与当前话题相关”。相关性仍在 Phase 5 判断。
- selector 可留在短期调试日志，但不写入 catalog，也不要求下游重新打开网页。

## 6. Phase 5：语义理解与过滤分流

### 6.1 按证据类型选择理解方式

| 素材 | 已有证据 | Phase 5 做法 |
| --- | --- | --- |
| DOM 截图且 `dom_semantics` 完整 | 原文、章节、结构、字号、子区域 | **不调用 VLM 看图**；用文本做话题匹配、打分、claim 和阅读优先级 |
| 行内 SVG 且 `<text>` / 图注完整 | 图形文字与上下文 | 优先纯文本；文本不足以理解结构时再补看图 |
| 语义不足或文字与画面可能不一致的 DOM / SVG | 部分文本 | 对单张素材或局部做视觉核对，不重读所有文字 |
| 光栅 `<img>` / CSS 背景图 | alt、图注、邻近文本 | VLM 核对真实画面、可读性和视觉焦点 |
| `<canvas>` | 容器标题、aria-label、图例（若有） | VLM 看图理解；保留可读容器文本作辅助证据 |
| 视频 clip | 抽帧、字幕、邻近上下文 | 沿用现有粗看与局部细看流程 |

省掉的是“把 DOM 文字截图后，再让 VLM 识别回文字”的重复步骤，**不是取消素材过滤**。

### 6.2 语义过滤仍是独立职责

Phase 4 通常只有 URL 与页面上下文，无法可靠知道某个代码块、表格或图片是否支撑整支视频。因此 Phase 5 继续负责：

- 素材实际表达什么；
- 它能支撑当前话题的哪个具体论点（`claim`）；
- 是否与旁白相关、是否清晰、是否重复使用；
- 应该保留、剔除，还是只作背景证据。

沿用现有相关性阈值：非必用素材 `score < 7` 或明显偏题则剔除；论文关键图表等必用素材按现有规则处理，不用高分掩盖看不清的问题。

### 6.3 catalog 语义契约

保留每项素材的 `semantic_description`，并明确它与 `claim` 的分工：

```json
{
  "id": "block_001",
  "semantic_description": "快速开始中的单条安装命令",
  "claim": "支持“无需复杂配置即可安装”的论点",
  "kind": "code",
  "text_px": 16,
  "css_width": 720,
  "reading_priority": "must_read",
  "focal_region": {
    "x": 0.04,
    "y": 0.18,
    "w": 0.72,
    "h": 0.12,
    "reason": "需要强调的完整安装命令",
    "evidence": "dom_semantics.children[line-1]"
  },
  "avoid": []
}
```

- `semantic_description`：素材是什么；`claim`：为什么它与本片相关，二者不得只写空泛关键词。
- `reading_priority`：`must_read` / `supporting` / `context`。
- `must_read` 必须至少有一次满足有效字号的展示；不足时改区域或重排，不能缩小硬塞。
- `supporting` 可与标注、局部放大或分步展示组合；`context` 只交代环境，不要求观众阅读其中小字。
- 每张独立素材的 `must_read` 焦点最多 3 个，防止“全是重点”。
- `focal_region` / `avoid` 始终相对该素材实际图片归一化，坐标在 `0..1`，且 `x+w <= 1`、`y+h <= 1`。
- DOM 块优先从 `dom_semantics.children` 得到焦点；光栅图、canvas、视频仅在可见画面有依据时标注，否则 `focal_region: null`。
- 不再为每张 DOM 截图建立整页 `regions[]`；素材本身已是关键区域。只有素材内部确有多个可独立使用的区域时才保留局部列表，并赋予稳定 `region_id`。

### 6.4 校验与兼容

`pipeline-status.py` 保持旧 `material-catalog.json` 可校验；对新出现的字段做结构校验：

- `kind`、`reading_priority` 必须在枚举内；
- `text_px`、`css_width` 为正数；
- `focal_region` / `avoid` 坐标合法；
- `region_id` 若存在，必须指向同一素材内的局部区域，且焦点包含于该区域；
- 缺新字段的旧素材按旧逻辑处理，不强制回填。

旧 `page-screenshot` 工作区仍可按原规则读取，不迁移、不重新生成；**新采集不再产生它**。实施 PR 的文档示例全部切换到新素材类型。

## 7. Phase 8：呈现与可读性预算

### 7.1 消费规则

- 使用 `<slug>/<image_id>` 引用独立素材；需要素材内部焦点时增加 `data-region-id` 或等价元数据。
- 直接展示 DOM 块时保留完整标题、单位、图例和必要行列，不能为了聚焦而裁掉理解所需上下文。
- `focal_region` 用于裁切、标注与避让，不是自动放大命令。
- 小图标 + 少量文字若已能提取 SVG 与文本，优先原生排版，不必再贴一张位图。
- 网页长列表若确需巡讲，可将**独立块序列**按阅读顺序展示；不再从整页长图计算滚动坐标。
- `viewport-reveal` 等 pattern 的适用范围改为长图旧素材、单张高长比素材或独立块序列，不再要求 `capture.elements`。

### 7.2 两个预算

设：

- `source_css_w`：实际显示区域的 CSS 宽；整块展示时取 `capture.css_size.width`，局部展示时按 `focal_region.w` 换算；
- `display_w`：渲染后该区域在视频画布上的可视宽度；
- `text_px`：该区域主要文字原字号；
- `source_pixel_w`：该区域在 PNG 中的实际像素宽。

$$
\text{effective\_px} = \text{text\_px} \times \frac{\text{display\_w}}{\text{source\_css\_w}}
$$

$$
\text{source\_px\_per\_display\_px} = \frac{\text{source\_pixel\_w}}{\text{display\_w}}
$$

要求：

- `must_read` 的 `effective_px >= design.min_font_px.reading`，当前主题为 26px；
- `source_px_per_display_px >= 1.0`，低于 0.9 明确报源细节不足；
- 不用 `zoom` 推近代替持续可读展示。

示例：1280px 视口下，一个代码块为 720 CSS px、字号 16px，在横屏主持人布局中展示为 1048px：

- 有效字号：`16 × 1048 / 720 = 23.3px`，仍低于 26px；
- DPR 2 源图宽 1440px，源像素比 `1440 / 1048 = 1.37`，清晰度足够但字号仍不合格。

处理顺序：扩大合理展示宽度 → 缩小到真正的关键子区域 → 拆成多个连续画面 → 用已提取 DOM 文本原生重排。**DPR 2 不会让这个 23.3px 自动变成 26px。**

## 8. Phase 9：自动 QA

在 `composition_warnings.py` 增加：

| 警告 | 触发 | 输出 |
| --- | --- | --- |
| `material_text_too_small` | `must_read` 的有效字号低于 reading 下限 | 素材 ref、region、effective_px、阈值 |
| `material_source_soft` | 源像素比 < 0.9 | 实际源宽、显示宽、建议缩小展示或重采 |
| `material_focal_region_invalid` | 焦点越界、无证据或裁掉必要上下文 | 素材 ref、区域与原因 |

修正 `media_blurry_scale`：带局部焦点时按**实际显示区域源宽**计算，而不是永远使用整张图片宽度。

`check-composition-snapshot.js` 输出或复用素材的 `paintedRect` / `cropBox`，供 Python 计算显示区域尺寸。

级别先保持 warning，与现有渲染检查兼容；但 `must_read` 的 `material_text_too_small` 在 Phase 9 必须修复或在 QA 报告中明确解释，不能默认忽略。

## 9. 文件改动清单

| 文件 | 改动 |
| --- | --- |
| `scripts/harvest-pages.py` | 1280x1680、DPR 2、移除整页截图、DOM 块与 canvas 截图、`dom_semantics`、背景图候选 |
| `scripts/harvest_manifest.py` | 复用现有路径持久化，校验新 capture / 语义字段；不引入整页坐标 |
| `scripts/pipeline-status.py` | 新 catalog 可选字段校验与旧工作区兼容 |
| `scripts/check-composition-snapshot.js` | 显示区域与裁切矩形信息 |
| `scripts/composition_warnings.py` | 字号、源像素、焦点与区域感知缩放检查 |
| `references/phases/04-material-harvest.md` | 更新命令、目录、manifest 示例与采集规则 |
| `references/delegation/catalog/base-instructions.md` | 按证据类型分流、纯文本过滤与视觉焦点规则 |
| `references/phases/05-material-catalog.md` | 新契约、去重、过滤、兼容规则 |
| `references/delegation/script/base-instructions.md` | scene 可引用稳定素材 id / region id |
| `references/delegation/composition/base-instructions.md` | 删除整页裁切依赖，加入独立素材与预算公式 |
| `references/phases/08-composition.md` | 关键区域选择与可读性检查 |
| `references/phases/09-check.md` | 新警告的处理要求 |
| `modules/patterns/media/viewport-reveal.md` | 去掉对新素材 `capture.elements` / 整页长图的依赖 |
| `modules/designs/designs.md` | 说明 reading 字号下限也约束截图内文字的有效字号 |

## 10. 测试与验收

### 10.1 测试矩阵

| 测试文件 | 覆盖 |
| --- | --- |
| `tests/test_harvest_pages.py` | 默认 1280x1680 / DPR 2；无 `page.png`；DOM 块、语义、去重、限量、单块预算；canvas 2D / WebGL；外层图例容器；原图与视频不回归 |
| `tests/test_phase_docs.py` | Phase 4 JSON 示例改为独立块素材，视口为 1280x1680，文档无新整页截图契约 |
| `tests/test_pipeline_status.py` | 新字段合法/非法用例、坐标边界、旧 catalog 与旧 page-screenshot 兼容 |
| `tests/test_doc_references.py` | 文档路径与契约引用完整 |
| `tests/test_visual_composition_qa.py` | 两条新警告、焦点合法性、区域感知缩放 |
| `tests/test_scene_components_browser.py` | 独立块与局部焦点真实渲染、canvas 截图显示、关键块序列展示 |
| `tests/test_check_composition.py` | 原 DOM 文本字号检查不回归 |

### 10.2 核心端到端验收

固定 fixture 页面：桌面响应式正文、720px 代码块、超宽表格、带 HTML 图例的 canvas、纯 WebGL canvas、原始 img 与视频。

1. 默认采集只产生原始媒体与独立关键块，不产生整页 `page.png`；截图元数据为 1280px 视口、DPR 2。
2. DOM 代码块的 `dom_semantics.text` 与页面原文一致，Phase 5 不调用 VLM 即可写出描述、claim、分数与焦点。
3. canvas 非空、分辨率正确，HTML 图例未被遗漏；WebGL 不依赖 `toDataURL()`。
4. 720 CSS px / 16px 代码块显示为 1048px 时，源像素比通过但 `material_text_too_small` 必须触发；扩大展示、缩到子区域或原生重排后通过。
5. 超宽表格不能靠整表缩小通过；选择关键列或重排后有效字号达标。
6. 最终 MP4 同帧对比：编码前可读的内容，在编码后 100% 查看仍可辨；若两项预算均达标而编码后明显退化，再记录为独立编码问题。

核心验收不是“PNG 尺寸翻倍”，而是：**不再生成整页长图、不重复用 VLM 识别 DOM 文本，并且 QA 能拦住源清晰但上屏字号仍不足的场景。**

### 10.3 回归命令

```bash
.venv/bin/python -m pytest \
  tests/test_harvest_pages.py \
  tests/test_phase_docs.py \
  tests/test_pipeline_status.py \
  tests/test_doc_references.py \
  tests/test_visual_composition_qa.py \
  tests/test_check_composition.py

.venv/bin/python -m pytest tests/test_scene_components_browser.py
.venv/bin/python -m pytest
```

完整测试若仍有当前 Python 3.9 环境的 `test_layout_docs.py` / `zip(strict=True)` 既有失败，需在 PR 中单独说明，不能当作本改造通过。

## 11. PR 拆分

### PR 1：`feat: harvest readable page regions instead of full pages`

- 1280x1680 / DPR 2；移除新整页截图；
- 关键 DOM 块、`dom_semantics`、canvas、CSS 背景候选；
- Phase 4 文档与采集测试。

### PR 2：`feat: filter materials using structured and visual evidence`

- Phase 5 按 DOM / SVG / 光栅 / canvas / 视频分流；
- catalog 新字段、语义过滤与焦点校验；
- Phase 5 / script 文档与契约测试。

### PR 3：`feat: enforce material readability during composition`

- Phase 8 独立素材消费、焦点与预算公式；
- Phase 9 新警告；
- composition / pattern / design 文档、QA 与浏览器测试。

每个 PR 完成后检查完整 diff、self-review、运行相关测试，再按用户授权的落地流程合并与清理分支。

## 12. 风险与对策

| 风险 | 对策 |
| --- | --- |
| 1280px 视口仍出现过宽块 | 用有效字号预算拦截；缩区域、拆分或原生重排，不硬缩 |
| 视口变窄触发不同响应式内容 | 固定 1280px 并在 fixture 验证桌面布局；记录 viewport，禁止无记录混用 |
| DOM 块过多、重复或截成半页 | 最小完整语义容器、包含关系去重、每页 12 块上限、单块 16MP 预算 |
| 直接把 DOM 文本当成话题相关性 | `dom_semantics` 只负责事实提取，Phase 5 仍做 claim、打分和过滤 |
| 为省 VLM 而漏看错误渲染 | 语义不足、文字与画面不一致、图表结构不明时按需视觉复核 |
| canvas 截到空白或动画中间态 | 用合成截图、有界稳定窗口、空画布过滤与 timeout 状态 |
| 删除整页截图破坏旧项目 | 旧类型只读兼容，不自动迁移；新文档与新产物统一使用独立块 |
| 检查沦为形式 | 核心 fixture 必须覆盖“DPR 2 源清晰但有效字号不足”的负例 |

## 13. 实施时仅需小范围校准的默认值

以下不妨碍按本计划开工，可在 PR 1 的 fixture 与真实页面试验后微调，并在 PR 描述记录：

- 每页 DOM 块初始上限：12；
- 单块截图预算：16MP、单边 8192 设备像素；
- canvas 最小尺寸：80x80 CSS px；
- canvas 稳定等待窗口的具体毫秒数。

**视口 1280px、DPR 2、取消整页截图、内容型 canvas 纳入采集、DOM 语义优先，均已确定，不再作为待确认项。**
