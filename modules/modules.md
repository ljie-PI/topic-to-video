# 视频模块库

一套做解说视频画面用的可复用模块，按职责划分：

- **设计主题**：管外观；
- **布局**：管版面；
- **widget**：通用内容部件；
- **场景表达（components）**：媒体与信息形态的表达建议，以及按需选用的参考实现；
- **转场**：scene 之间的交接；
- **模板**：某一类视频的组装方法和场景。

用模块拼视频，比每次从零写场景更快，风格也更统一。

本文档是模块库入口（目录与 handoff 引用均为**发现入口，非强制采用清单**）。逐视觉 scene 的采用条件与即时生成规则统一见 [composition 基础指令第四部分](../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)；决定采用某模块后，先阅读同目录对应的 `.md` 文档再把 `.html` 与 `.mjs` 拷入工程接线。

## 模块初始化接口（唯一约定）

六个已迁移模块（`caption-bar`、`nav-bar`、`tile-wipe`、`presenter`、`trending-overview`、`project-cover`）及 `components/` 下的参考实现（`flow-path`、`topology-graph`、`chart-build`、`focus-callout`）都用同一个显式初始化约定；后续新的可运行模块也沿用它，不另建平行接口。接口名称以本节为准。

```js
// <模块名>.mjs
export function init(root, { params, data, duration, gsap }) { … }
```

- `root`：模块标记所在的根元素（HTML 里 `#root` 的那个节点）。模块内所有 DOM 查询都限定在 `root` 里。
- `params`：挂载参数（数字、字符串；即原来的 host variables），各模块文档逐条列出默认值。
- `data`：模块的数据载荷（即原来 `window.VIDEO` 里对应键的内容），形状见各模块文档。
- `duration`：这段挂载的时长，**局部秒**。
- `gsap`：调用方注入的 GSAP。模块不自己加载动画库。

时间语义：**局部秒**。`timeline` 上的 0 秒 = 挂载点的开始（常驻 widget 挂在 `data-start="0"` 时就是视频秒；场景挂在场景开始时就是场景秒）。视频秒到局部秒的换算由调用方做。

返回值：

```js
{
  timeline,   // 必返：暂停的 GSAP timeline，位置按局部秒；调用方负责驱动 seek
  ready,      // 可选：Promise，异步资产（如图层、字体重排）就绪后 resolve；presenter 与 component 参考实现用
  seek(t),    // 可选：在局部秒 t 自绘一帧；timeline seek 之外画面仍需更新的自绘模块用
  destroy(),  // 必返：拆除驱动（kill timeline 等），销毁/重挂不得残留
}
```

暂停的 timeline 不是唯一能力假设：纯 DOM tween 模块只返回 `timeline` + `destroy`；依赖字体就绪实测重排的 component 参考实现另返回 `ready`，异步加载图层的 WebGL 自绘模块（`presenter`）同时返回 `ready` / `seek(t)`，宿主在 hf-seek 时等待 `ready`、seek timeline 并调 `seek?.(t)`。

模块**不**做、也没有 HyperFrames 知识：不读 `window.__hyperframes`、不从 host 推断参数或时长、不向 `window.__timelines` 注册。厂商事件桥接（`hf-seek`、`buildReady` 等）属于使用模块的视频工程的 adapter，不是模块库接口。

### 视频工程怎么接线（adapter 职责）

普通浏览器：引入 `.mjs`，克隆 HTML 模板到挂载点，调 `init` 后驱动 `timeline.pause().seek(t)` 即可，不需要任何厂商全局变量。

选用 HyperFrames 的生成工程，adapter 做三件事（这段代码驻留在工程里，不属于模块库）：

```js
import { init } from './compositions/caption-bar.mjs';
const host = document.querySelector('[data-composition-id="caption-bar"]');
const root = host.appendChild(template.content.cloneNode(true)).querySelector('#root')
  || host.querySelector('#root');
const params = JSON.parse(host.dataset.variableValues || '{}');
const { timeline, ready, seek, destroy } = init(root, {
  params,
  data: {
    captions: window.VIDEO[params.data || 'captions'],
    captionSegments: window.VIDEO[params.layoutData || 'captionSegments'],
  },
  duration: Number(host.dataset.duration) || 0,
  gsap,
});
// 工程侧的厂商协议接线：按 HyperFrames 核心协议把 timeline 注册进 scene host、
// 在 hf-seek 时 seek(timeline) 后 await ready 再调 seek?.(t)。
```

同一模块挂多次时，每次克隆一份干净模板、各调一次 `init`，各自的 timeline 互不共享。

路径约定：正文（散文、表格、行内代码）里的路径引用相对 `modules/`；**Markdown 链接目标相对当前 Markdown 文件所在目录**，阅读原始文档时也按此基准解析链接；可以直接照抄运行的 shell 命令从 skill 根目录（仓库根）写相对路径，例如 `bash scripts/fonts-download.sh <工程>/assets/fonts --theme modules/designs/github`。

## 目录

```
modules.md                                 本文档：入口、组装流程、约定
designs/
  designs.md                              主题选择与落盘契约、共享变量/字号阶梯/通用元素基线、字体维护与备选配色
  default/default.md, textures/           主题：燕麦纸（暖燕麦棉纸 + 低饱和墨灰与灰薰衣草）；paper.jpg
  github/github.md, textures/             主题：纸本（冷灰棉纸 + 低饱和 GitHub 色）；paper.jpg、slate.jpg
  producthunt/producthunt.md, textures/   主题：亚麻纸（粉调亚麻纸 + 低饱和墨蓝与陶土橙）；paper.jpg
layouts/
  layouts.md                              布局目录：逐视觉 scene 选择 layout；全片 canvas 固定、regions / caption 随 scene 变化
  landscape.md, landscape.json            布局：横屏模式（1920×1080，无主持人，主展示区贯穿，导航与底部字幕条）
  landscape-presenter.md, landscape-presenter.json  布局：横屏讲解模式（1920×1080，人物右下角主持，主 / 副展示区，上下界面条）
  portrait.md, portrait.json, portrait-3x4.json     布局：竖屏模式（1080×1920 与 1080×1440，无主持人，一文档两画布）
  portrait-presenter.md, portrait-presenter.json, portrait-3x4-presenter.json  布局：竖屏讲解模式（1080×1920 与 1080×1440，人物右下角主持，主 / 副展示区，上下界面条）
widgets/
  widgets.md                              widget 总览和共同约定
  presenter/presenter.md, presenter.html, presenter.mjs, images/   人物动作 widget 和两张姿势图（已迁移到显式初始化）
  nav-bar/nav-bar.md, nav-bar.html, nav-bar.mjs   顶部界面条（已迁移到显式初始化）
  caption-bar/caption-bar.md, caption-bar.html, caption-bar.mjs   底部字幕条（已迁移）
transitions/
  transitions.md                           转场总览：采用条件、目录、接入与时间约定
  tile-wipe/tile-wipe.md, tile-wipe.html, tile-wipe.mjs   方格转场（已迁移到显式初始化）
components/
  components.md                             场景表达总览：文档优先、参考代码可选、runtime 与扩展约定
  shared/scene-utils.mjs                  视觉无关的舞台、静态主题、文本测量、时间与生命周期工具
  shared/craft-shapes.mjs                 可选纸卡、端口与印刷纹理造型原语
  media/                                  媒体呈现类：media-first、video-first、viewport-reveal、band、detail-callout、comparison、continuation
  info/                                   信息形态类：leaderboard、product-card、big-number、data-table、chart、process-flow、architecture、list-grid、comparison-matrix、code-terminal、callout-quote
  <media|info>/<component>/reference/       某些 component 的可选参考实现；只在复用时阅读与复制
templates/
  templates.md                            模板总览
  github-trending/github-trending.md      GitHub 热榜视频：组装方法、专属配色和元素、人物演法
  github-trending/trending-overview.md, .html, .mjs      场景：榜单总览（已迁移到显式初始化）
  github-trending/project-cover.md, .html, .mjs          场景：项目封面（已迁移到显式初始化）
  github-trending/brand/                  github-mark-white.svg
```

主题字体已经下载好放在仓库的 `resources/fonts/`（每个主题一份 CSS，WOFF2 在共用的 `resources/fonts/files/`），用 skill 根目录的 `scripts/fonts-download.sh` 从仓库字体资源拷进视频工程，例如 `bash scripts/fonts-download.sh <视频工程>/assets/fonts --theme modules/designs/github`。主题总是用 `--theme` 明确指定。

## 读哪份文档

| 要做的事 | 先读 |
|---|---|
| 做一类已有模板的视频（如 GitHub 热榜） | `templates/<类型>/<类型>.md`，再看它用到的场景和 widget 文档 |
| 选择全片外观主题或新建主题 | 先读 `designs/designs.md`（默认从库内注册 preset 中选择），选定后再看具体 `designs/<主题>/<主题>.md` 并落盘 `composition/design.json` |
| 安排版面、逐视觉 scene 选布局、确定区域坐标 | `layouts/layouts.md` → 每个所用 `layouts/<布局>.md` + 对应 `.json`（机器可读区域定义，字幕脚本读它的 `caption` 段） |
| 挂某个 widget、写它的数据 | `widgets/<widget>/<widget>.md` |
| 构思信息形态、媒体呈现、时间演进，或复用已有参考实现 | 先读 `components/components.md` 与匹配的主文档；仅准备复用时再读对应 `reference/<名>.md`（如 `components/info/process-flow/reference/flow-path.md`） |
| 需要转场、写它的切点数据 | `transitions/transitions.md`，选定后再读 `transitions/<转场>/<转场>.md`（如 `transitions/tile-wipe/tile-wipe.md`） |
| 已有画面构想，需要借用非常匹配的画面形态建议 | 同上：按需查匹配的主文档；主文档可能位于 `components/<类>/<component>.md` 或含 reference 的 `<component>/<component>.md`，以索引为准 |
| 让人物做动作、配嘴型 | `widgets/presenter/presenter.md`，动作库逐个列出每个动作的样子 |

## 分层

| 层 | 位置 | 定位 |
|---|---|---|
| 设计主题 | `designs/<主题>/` | **通用**：配色、字体、字号、背景与形状。只管静态外观 |
| 布局 | `layouts/` | **通用**：区域的位置、尺寸、层级。只管版面 |
| widget | `widgets/<widget>/` | **通用**：不带具体内容；配色和字体只读主题变量；位置默认按布局 |
| 转场 | `transitions/<转场>/` | **通用交接层**：连接 scene；只在用户指定或特别匹配时采用，自由布局可以使用简单接缝 |
| components | `components/` | **文档优先的场景表达层**：媒体与信息形态、构图和时间演进建议；`reference/` 是可选实现，不承担 scene 分类，也不是默认模板 |
| 模板 | `templates/<类型>/` | **专用于一类视频**：选布局，组合 widget 并定好参数，加入专属配色和元素，提供可填内容的场景 |

## 组装一支视频

1. **建工程**：还没有 `composition/` 目录时直接 `npx hyperframes init composition/`。`prepare-handoff.py` 只物化 modules，不预装字体，因此无需为 `composition/assets/fonts/` 绕过 init。
2. **主题**：
   - 按 `designs/designs.md` 选定主题并写出 `composition/design.json`，运行 `bash scripts/fonts-download.sh <工程>/assets/fonts --theme modules/designs/<主题>` 把字体装入 `composition/assets/fonts/` 并在 `<head>` 引入字体 CSS；
   - 把主题 `:root` 放入 `index.html`，根节点放铺满全屏的 `#ground`（背景用 `var(--ground)`）。
3. **模板**：按 `templates/<类型>/<类型>.md`：
   - 在主题变量之后加上模板的专属变量；
   - 复制模板资源（如 `templates/github-trending/brand/` → 工程 `assets/brand/`）；
   - 选用它的场景。
4. **布局**：按 `layouts/<布局>.md` 的区域表和层级表排列挂载点。
5. **widget、component 参考实现、转场和场景**：
   - 把实际采用的 widget、参考实现、转场和场景的 `.html` 与 `.mjs` 一起复制到工程的 `compositions/`；参考实现按其 import 一并复制 `components/shared/scene-utils.mjs` 与可选的 `craft-shapes.mjs`，工程内文件名保持平铺；
   - widget 自带的图片按各自文档复制，例如 `widgets/presenter/images/*` → 工程 `assets/presenter/`；
   - 挂载点的 `data-composition-id` 用 widget 名、参考实现名、转场名或场景名；
   - 在工程里按 [模块初始化接口](#模块初始化接口唯一约定) 接线：克隆模板、调 `init`、驱动 timeline；选用 HyperFrames 时由工程 adapter 接其核心协议。
6. **数据**：
   - 写 `data/video-data.js`（`window.VIDEO = {…}`），在 `index.html` 的 `<head>` 里、GSAP 之后引入；adapter 从里面取各模块的 `data`；
   - 数据最好用脚本从字幕和配音生成；
   - 用到 `presenter` 时，动作演法与嘴型 `envelope` 生成方式见 `widgets/presenter/presenter.md`。
7. **检查**：
   - `npx hyperframes check` 和 check-composition 都通过后再 `render`，`check` 的错误都要修掉；
   - 只有人直接操作时才用 `npx hyperframes preview` 给人看，确认后再渲染；委派场景下由 sub-agent 直接渲染。

## 内容和外观分开

- **外观只来自主题变量**。widget 和场景里没有写死的色值和字体名，换主题就是换变量。模板可以在主题之后覆盖几个变量，加入这类视频的专属配色。
- **内容只在拼视频时传入**，由 adapter 显式交给 `init`：
  - 单个值（文字、图片路径、颜色、时间点）作为 `params` 传入；在 HyperFrames 工程里习惯写在挂载点的 `data-variable-values` 上，由工程 adapter 读取后传给 `init`。同一个场景可以挂多次，每次给不同的值。
  - 列表作为 `data` 传入；在工程里习惯放在 `data/video-data.js` 的 `window.VIDEO` 里，由 adapter 按各模块的键取出：

```js
window.VIDEO = {
  tabs:     [{ label, at }],                                         // nav-bar
  captions: [{ start, end, text }],                                  // caption-bar
  captionSegments: [{ scene_id, begin_s, end_s, layout, caption_rect, caption_bar_rect, caption }], // 可选：scene 字幕布局
  cuts:     [{ at, label, title, emphasis, meta: [{ dot, strong, text }] }],   // tile-wipe
  presenter: { acts, thoughts, typing, glances, envelopeFps, envelope,
              placements: [{ begin_s, end_s, visible, x, y, size }] },          // presenter；placements 可选
  trending: { title, date, range, repos: [{ rank, owner, repo, desc, stars, readme, cue }] },  // github-trending 模板的 trending-overview
};
```

每个 widget、转场和场景都有一个 `data` 参数，可以改成读别的键名。

常驻 widget 数据直接由上游产物确定性映射（`subtitle-units.json` → `captions[]` / `captionSegments[]`，`scene-config.json` → `presenter.placements[]`），完整代码映射见 `layouts/layouts.md`、`widgets/caption-bar/caption-bar.md` 与 `widgets/presenter/presenter.md`。

## 时间约定

- 常驻 widget（`nav-bar`、`caption-bar`、`presenter`）和常驻转场（`tile-wipe`）挂在 0 秒、覆盖整片，**数据用视频秒**。
- 场景挂在它开始的时间，**场景里的时间是场景秒**（相对场景的 `data-start`）；其他非零 `data-start` 的挂载也使用相对各自起点的局部秒。
- 场景交接：`cuts[].at` = `tabs[].at` = 下一个场景的 `data-start`。新场景开头的 0.55 秒被转场盖着，场景里第一个元素放在 0.55 秒之后出现。
- 所有内容时间点都取自配音：字幕的逐句时间，以及每句话的开始时间。
- 所有动画与几何计算只由输入数据和局部时间决定：不用 `Math.random()`、`Date.now()`、墙钟定时器或 `repeat: -1` 无限循环；确需随机纹理时使用输入派生的固定种子。
- 正向与反向 `seek(t)` 在任意时刻都得到一致画面；字体重排等异步恢复后保持当前时间，销毁或重挂不残留实例。这些是所有 widget、参考实现和自主 scene 的技术契约，与所选 design 无关。

## 扩展约定

- **新主题**：按 `designs/designs.md` 在 `designs/<名>/<名>.md` 单文件中定义完整 `:root` 变量代码块与包含 `min_font_px` / `fonts` 的机器配置 JSON 代码块，运行 `--refresh` 拉取并提交字体。
- **新布局**：写清每个区域的坐标、尺寸、层级，以及哪个 widget 填哪个区域；再放一份同名 `.json` 区域定义（`canvas` / `regions` / `caption`），数值与文档一致。放 `layouts/<名>.md`。
- **新 widget**：
  - 不带内容，只读主题变量，位置默认按某个布局；
  - 文档和代码都放 `widgets/<名>/`：`<名>.md`、`<名>.html`（静态标记 + 样式）加同目录 `<名>.mjs`（导出 `init`，接口见 [模块初始化接口](#模块初始化接口唯一约定)）。
- **新 component 与参考实现**：先在 `components/<类>/` 写主文档，说明内容目标、适用边界、尺寸与朝向、可选演进和用色。只有实现稳定且确有复用价值时，才在该条目下增加 `reference/<名>.md`、`<名>.html` 与导出 `init` 的 `<名>.mjs`，按需共用 `components/shared/` 工具；不要为一次性创意建立标准模块。
- **新转场**：负责 scene 交接，文档和代码放顶级 `transitions/<名>/`，文件形式与 `init` 接口同上；采用规则和时间语义见 `transitions/transitions.md`。
- **新模板**：一类视频一个目录。`templates/<类型>/<类型>.md` 写组装方法；每个场景一份 `<场景>.md`、同目录的 `<场景>.html` 和 `<场景>.mjs`。
- **所有 HTML** 都是静态模板：用 `<template>` 包起来，根元素 `#root` 带固定的 `data-composition-id`；所有动画只由时间决定，动画编排写在同目录 `.mjs` 的 `init` 里。
