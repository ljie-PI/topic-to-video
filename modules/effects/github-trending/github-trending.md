---
id: github-trending
family: effects
runtime: document
status: ready
energy: medium
tags: [github-trending]
summary: "github-trending 场景与使用说明"
scope: pack
---

# 模板：github-trending（GitHub 热榜 / 开源项目盘点）

一类视频：人物主持，盘点 GitHub 上的一批项目（例如本周 Trending Top 5）。整支视频看起来像在浏览 GitHub 页面。

这里写的是**这类视频怎么组装**：用哪个布局、哪些 widget 与转场、给 widget 与转场什么参数、GitHub 专属的配色和元素、数据怎么填，以及人物怎么演。

## 1. 组成

| 部分 | 用什么 | 说明 |
|---|---|---|
| 设计主题 | `designs/github/github.md`（纸本） | 也可以换成同一套变量的其他主题 |
| 布局 | 横屏 `layouts/landscape-presenter.md`；竖屏 `layouts/portrait-presenter.md` | 区域位置固定；竖屏参数见第 6 节 |
| 顶部导航 | widget `nav-bar` | 参数和标签写法见第 3、6 节 |
| 底部字幕 | widget `caption-bar` | 字幕取配音的逐句时间 |
| 场景转场 | 转场 `tile-wipe`（`transitions/tile-wipe/`） | 方格改成贡献图配色，卡片写法见第 3 节 |
| 主持人 | widget `presenter` | 动作写法见第 5 节 |
| 场景 | `trending-overview`、`project-cover`（文档 `effects/github-trending/<场景>.md`，代码 `effects/github-trending/<场景>.html` + `<场景>.mjs`） | 后面可以继续加：项目演示、注意事项、结尾 |

一支典型视频的场景顺序：

1. 榜单总览（`trending-overview`）。
2. 每个项目一段：先是项目封面（`project-cover`），然后是项目演示加功能步骤（还没做成模板）。
3. 结尾（还没做成模板）。

每次换段都用方格转场。

## 2. GitHub 专属的配色和元素

### 2.1 方格转场 = 贡献图

在设计主题的变量后面，再加一段覆盖，把方格换成 GitHub 贡献图的五档颜色（空格灰加四档绿，按纸本主题降过饱和度）：

```css
/* effects/github-trending — the tile wipe is the contribution graph */
:root {
  --c-tile0: #e4e8ec;  --c-tile1: #c3dfca;  --c-tile2: #92c4a0;  --c-tile3: #5f9f75;  --c-tile4: #33744c;
}
```


### 2.2 语言色点

语言名前面的小圆点，用 GitHub 的标准语言色，不跟随主题变化：

| 语言 | 色值 | 语言 | 色值 |
|---|---|---|---|
| Rust | `#DEA584` | Go | `#00ADD8` |
| Python | `#3572A5` | C++ | `#F34B7D` |
| TypeScript | `#3178C6` | Java | `#B07219` |
| JavaScript | `#F1E05A` | Ruby | `#701516` |
| 其他 | `#8B949E` | | |

### 2.3 品牌与界面元素

- **GitHub 标志**：`effects/github-trending/brand/github-mark-white.svg`，白色，用在深色导航栏上。复制到视频工程的 `assets/brand/`。不旋转，不改颜色。
- **图标**：GitHub Octicons，已经内联在场景里，包括 repo、star、star-fill、book、triangle-down。
- **仓库路径**：`owner / repo`，焦点色。owner 用常规字重，repo 加粗，用比例字体，和 GitHub 一样。
- **Star → Starred**：讲到一个项目约 0.45 秒后，空心星变成 `--c-highlight` 色的实心星，按钮文字从“Star”换成“Starred”，旁边的数字弹一下。
- **Trending 标签**：指标色的药丸标签，写作“Trending #名次 · 本周”。
- **“README.md” 面板**：标题栏是书本图标加等宽的 `README.md`，右侧是仓库名。

## 3. widget 与转场参数

| widget 或转场 | 参数（`init` 的 `params`；HyperFrames 工程写在 `data-variable-values`） | `window.VIDEO` 数据（adapter 取出后作为 `init` 的 `data`） |
|---|---|---|
| `nav-bar` | `{"logo": "assets/brand/github-mark-white.svg", "path": "github / trending"}` | `tabs`：`概览`（0 秒）、`#1`…`#5`（每个项目段开始的时间）、`趋势`（结尾开始的时间） |
| `caption-bar` | 不用填，默认就是讲解模式布局的字幕区 | `captions`：配音逐句 `{ start, end, text }` |
| `tile-wipe` | 不用填，默认起点就是主持人的笔记本 | `cuts`：每个项目段开始时一项，卡片写法见下 |
| `presenter` | `{"x": 1294, "y": 642, "size": 420}` | `presenter`：动作剧本，见第 5 节 |

**转场卡片**，从项目信息对应过来：

| 卡片字段 | 填什么 | 例子 |
|---|---|---|
| `label` | 名次 | `"#1"` |
| `title` | `owner / ` | `"storytold / "` |
| `emphasis` | `repo` | `"artcraft"` |
| `meta` | 语言色点 + 语言；本周 star | `[{"dot": "#dea584", "text": "Rust"}, {"strong": "+20,267", "text": "star 本周"}]` |

## 4. 数据从哪来

- **项目信息**：每个项目的名次、owner、repo、一句话描述、本周 star 数、主要语言，都取自 GitHub Trending 页面或仓库页面。
- **README 截图**：每个项目一张，PNG，宽度至少 1044px，从 README 顶部开始的长截图。
- **logo**：项目自己的 logo 图片；没有可以不填，封面会显示首字母卡片。
- **配音与时间**：
  - 字幕的逐句时间就取自配音；
  - 每个项目的 `cue`，以及封面的 `nameAt` / `taglineAt` / `starsAt`，都必须是旁白里**实际念到**那句话的时间：在 `composition/assets/template-cues.json` 里按 scene-plan 形状声明那句原句，用 `align-narration.py --mode timing` 得到 `composition/assets/template-timeline.json` 里的秒数，再换算成参数（全片 widget 用视频秒，scene 内的用相对 `data-start` 的秒数）；
  - 没念到的字段不要编时间：省略 `taglineAt` / `starsAt` 会由 widget 隐藏相应内容并跳过动画；`nameAt` 与榜单每个项目的 `cue` 必填，没有可用朗读锚点就不用那个场景 / 项目，不能依赖默认秒数；确实无法适配时按 Phase 8 文档写 `template: null` 并说明原因；
  - 嘴型数据用 `widgets/presenter/make-envelope.mjs` 从配音生成；
  - 机器可读的模板声明（支持哪些 layout、有哪些场景、每个场景要哪些锚点）在 `effects/github-trending/github-trending.json`，以它为准。

## 5. 人物怎么演（写在 `VIDEO.presenter`，时间是视频秒）

先按 `widgets/presenter/presenter.md` 的通用演法，再加下面这些 GitHub 专属的行：

| 时刻 | 动作 |
|---|---|
| 榜单总览里每个项目的 `cue` 和 `cue + 1.7` 秒 | `cue` 瞥视副展示区看榜单（横屏 `"U"`，竖屏 `"L"`），`cue + 1.7` 瞥视主展示区看 README（横屏 `"L"`，竖屏 `"U"`） |
| 封面给出了 `starsAt` 且 star 数出现时（段开始 + `starsAt`） | `["eureka", 2700]`，头顶冒出“!” |
| 封面的介绍出现时 | 瞥视主展示区（横屏 `"L"`，竖屏 `"U"`） |

## 6. 竖屏版（`portrait-presenter` / `portrait-3x4-presenter`）

场景内置样式（`trending-overview.html`、`project-cover.html`）的默认坐标按横屏定位；竖屏挂载时按 `portrait-presenter.json` / `portrait-3x4-presenter.json` 覆盖主副区坐标（主区放 README / 仓库头，副区放榜单 / logo），元素尺寸遵守 [`designs/designs.md`](../../designs/designs.md) 的竖屏字号阶梯与尺度上限（3:4 副区榜单最多 4 行）。横竖屏的主、副区容器都不画边框或背景，内部标题栏、榜单行和 logo 图形样式仍可独立保留。

| widget 或转场 | 9:16（1080×1920） | 3:4（1080×1440） |
|---|---|---|
| `nav-bar` | `{"mode": "compact", "logo": "assets/brand/github-mark-white.svg", "path": "github / trending"}` | 同左 |
| `caption-bar` | 不用填，由 `captionSegments` 按当前 layout 控制 | 同左 |
| `presenter` | `{"x": 720, "y": 1476, "size": 300, "fxScale": 1.4}` | `{"x": 760, "y": 1036, "size": 260, "fxScale": 1.6}` |
| `tile-wipe` | `{"originX": 870, "originY": 1709, "top": 88, "bottom": 1776}` | `{"originX": 890, "originY": 1238, "top": 88, "bottom": 1296}` |
