# 视频组装模块

这一套目录把做视频用到的东西拆成七层——**设计（视觉样式）**、**布局（屏幕分工）**、**widget（固定交互组件）**、**component（纯文本场景表达配方，可选、非必需）**、**motion（独立可复用的动效原语）**、**转场（固化代码场景衔接，支持全屏与局部区域）** 和 **模板（某一类视频专用的完整方案）**。每一层各自独立、用文件分开，方便只改一层而不牵连其它层。

```
modules/
  modules.md                      ← 本文件：目录结构和组装方式
  source-scene.md                 ← 全部 8 支源视频与合并落点追溯总表
  designs/                        ← 设计：配色、字体、底纹（16 套注册主题，均为 30 token）
    designs.md                    ← 设计总表与共享契约
    <主题>/<主题>.md              ← 单套设计：完整 :root tokens、字体、质感与原视频适用场景
    <主题>/textures/              ← 可选底纹贴图（如 paper.jpg）
  layouts/                        ← 布局：横屏 / 竖屏 / 讲义 / 评测 / 蓝图（12 套注册布局）
    layouts.md                    ← 布局总表与自由布局规则
    <布局>.md / <布局>.json       ← 各套布局的坐标表与机器配置
  widgets/                        ← 固化通用功能组件（HTML + MJS + MD，跨场景常驻或通用 UI）
    widgets.md
    nav-bar/                      ← 顶部导航栏
    caption-bar/                  ← 底部同步字幕条
    presenter/                    ← 主讲人立绘（状态切换、嘴型同步、呼吸与淡入淡出）
  components/                     ← 纯文本场景表达配方（非必需，可自由组合或全场景即时生成）
    components.md                 ← 总表：信息型、媒体型、页内结构件、整页编排蓝图与 shared
    info/                         ← 信息类表达（多方案并列，含 4 篇可选 reference/ 示例实现）
    media/                        ← 真实素材 / 图文 / 像素 / 文档类表达（多方案并列）
    chrome/                       ← 页内标题、来源归属、局部字幕与进度条配方
    scene-blueprints/             ← 17 篇纯文本整页场景编排蓝图（非强制 template）
    shared/                       ← 可选共享辅助脚本（scene-utils.mjs, craft-shapes.mjs）
  motions/                        ← 独立可复用动效原语（21 篇纯文本，可独立用也可由 components 链接引用）
    motions.md                    ← 总表、实测节奏基线、技术选型与确定性铁律
    <原语>.md                     ← 单个动效原语的语义、参数与反例
  transitions/                    ← 固化场景转场（9 个独立 HTML + MJS + MD，均支持全屏与 params.region 局部区）
    transitions.md                ← 总表与统一区域契约
    shared/transition-region.mjs  ← 共享区域裁切、内容渲染与借用节点归还工具
    <转场>/                       ← tile-wipe、page-slide-over、crossfade、title-morph、
                                     grid-layer-reveal、content-dissolve、
                                     chapter-card、demo-review-dock、recap-gallery
  templates/                      ← 某一类视频专用的完整方案（按场景独立借用，可完全不选）
    templates.md
    github-trending/              ← GitHub 热榜 / 开源项目盘点
```

## 七层各自管什么

| 层 | 回答什么问题 | 是否必须选用 | 表现形式 |
|---|---|---|---|
| **设计**（`designs/`） | 视频长什么样（色板、字号、字体、底纹） | 全片选 1 套注册 preset（有要求时可 `custom`） | 文本契约 + `:root` CSS tokens + 离线字体 |
| **布局**（`layouts/`） | 屏幕上哪块放内容、哪块留给人物/字幕/导览 | 按场景选 preset，或写自由 `regions` | `.md` + `.json` |
| **widget**（`widgets/`） | 跨场景常驻或固定交互零件（导航、字幕、主讲人） | 按需挂载 | **固化 HTML + MJS** + 文档 |
| **component**（`components/`） | 单场内容怎么排（图表、机制环、对比、实机演示等） | **非必需**：单场可组合多个，也可全场景即时生成 | **纯文本多方案配方**（4 篇附可选 `reference/`） |
| **motion**（`motions/`） | 元素怎么动、多久停稳、怎样跟旁白对齐 | **非必需**：可独立作用于自创元素，或顺着 component 链接取用 | **纯文本动效原语** + 量化节奏基线 |
| **转场**（`transitions/`） | 两个场景之间或局部展示区内部怎么切换 | 按需挂载（可全屏，也可仅限于 `main` 等局部 `region`） | **固化 HTML + MJS** + 文档 |
| **模板**（`templates/`） | 某一类视频专用的完整场景代码与品牌元素 | **非必需**：按视觉场景独立借用 | **固化 HTML + MJS** + `.json` |

## 模块怎么组装到一段视频里

所有可运行模块（`widgets/`、`transitions/`、`templates/`、`components/*/reference/`）都用同一套入口接口。视频工程的 `index.html` 在一个地方加载它们，把各自的参数（比如导航栏的标志、人物的坐标、转场的 `region` 矩形与切点、场景的数据）传进去：

```
视频工程/
  index.html                  ← 唯一总装页：引入主题样式和字体、声明所有场景、注入参数并启动
  design.json                 ← 全片落盘主题契约
  scene-config.json           ← 全片视觉场景切分、布局与字幕契约
  storyboard.md               ← 全局总览 + 逐场景详细表现计划（先于代码落盘）
  compositions/
    <scene-id>.html / .mjs    ← 逐场景生成的视频场景
    <widget>.html / .mjs      ← 从 modules/widgets/ 复制并接线
  transitions/
    <transition>/<transition>.html / .mjs  ← 从 modules/transitions/ 复制，保持 <transition>/ 与 shared/ 的相对结构
    shared/transition-region.mjs           ← 8 个转场的 .mjs 写死 import "../shared/transition-region.mjs"，勿扁平化进 compositions/
  assets/
    fonts/                    ← 从 resources/fonts/ 离线安装
    textures/                 ← 按需从 modules/designs/<主题>/textures/ 复制
    subtitle-units.json       ← 由 align-narration.py 生成
```

### 模块初始化接口

所有可运行代码模块都导出一个异步或同步的 `init` 函数：

```js
export function init(root, { params, data, duration, gsap }) {
  // root     ：这个模块自己的 DOM 根元素（所有查询都限制在 root 内部，禁止 document.querySelector）
  // params   ：模块参数（例如布局给出的位置尺寸、转场的 region 局部区域、组件配置）
  // data     ：内容数据（例如字幕列表、切点数组、标题、媒体路径）
  // duration ：这段模块在整条视频里的总时长（秒）
  // gsap     ：由调用方传入的 GSAP，避免模块自己 import

  return {
    timeline,   // 必选：GSAP 时间线（初始 paused），时刻全部用局部秒
    ready,      // 可选：Promise，图片/字体/自定义资源就绪后 resolve
    seek(t),    // 可选：供自定义渲染（如 Canvas 2D / 文本同步 / 嘴型驱动）使用
    destroy(),  // 必选：kill 时间线、清理动态 DOM、归还借用的外部节点
  };
}
```

### 模块 HTML 的统一约定

每个可运行代码模块的 `.html` 只包含静态结构和样式，用 `<template>` 包起来，不包含任何 `<script>`：

```html
<template>
  <style>
    /* 所有外观色值与字体都读主题 CSS 变量（--c-* / --font-*），不写死来源色 */
    #root { position: absolute; inset: 0; }
  </style>
  <div id="root" data-composition-id="模块名" data-width="1920" data-height="1080">
    <!-- 模块自己的内容 -->
  </div>
</template>
```

### 视频工程怎么接线（adapter 职责）

模块自己不认识 HyperFrames：不读 `window.__hyperframes`、不从 host 推断参数或时长、不向 `window.__timelines` 注册。接线代码驻留在工程里（`index.html`），不属于模块库：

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
// 工程侧按 HyperFrames 核心协议把 timeline 注册进 scene host；
// 在 hf-seek 时 seek(timeline) 后 await ready，再调 seek?.(t)。
```

同一模块挂多次时，每次克隆一份干净模板、各调一次 `init`，各自的 timeline 互不共享。`ready` 与 `seek` 都是**可选**返回值：只有返回它们的模块（component 参考实现、`presenter`、自绘转场）才需要等待与补帧，调用方一律写成 `await ready` 与 `seek?.(t)`，不要无条件调用 `seek(t)`。

时间语义是**局部秒**：`timeline` 上的 0 秒 = 挂载点的开始（常驻 widget 挂在 `data-start="0"` 时就是视频秒；场景挂在场景开始时就是场景秒），视频秒到局部秒的换算由调用方做。

路径约定：正文（散文、表格、行内代码）里的路径引用相对 `modules/`；**Markdown 链接目标相对当前 Markdown 文件所在目录**；可以直接照抄运行的 shell 命令从 skill 根目录（仓库根）写相对路径，例如 `bash scripts/fonts-download.sh <工程>/assets/fonts --theme modules/designs/github`。

### 转场的整场与局部展示区契约

全部 9 个 `modules/transitions/*` 支持两种作用域：
- **整场切换**（默认）：省略 `params.region`，转场覆盖 `width × height` 画布。
- **局部展示区切换**（例如 `presenter` 模式下的 `main` 区域）：传入 `params.region = { x, y, width, height }`（或 `[x, y, width, height]`），转场自动把裁切与位移严格约束在该矩形内，不侵入 `person`、`caption-bar`、`nav-bar` 等保留区域。

## 写视频时读哪份文档

逐场景选择、设计表达与代码落地的完整规则，见 [composition 基础指令第四部分](../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)。按模块层速查入口：

- 选全片外观和色板 → [designs/designs.md](designs/designs.md)
- 定屏幕分区或自由布局 → [layouts/layouts.md](layouts/layouts.md)
- 挂导航、字幕、主讲人 → [widgets/widgets.md](widgets/widgets.md)
- 找信息/媒体/页内/整页纯文本表达配方（可选） → [components/components.md](components/components.md)
- 给自创元素或组件挑动效与节奏基线（可选） → [motions/motions.md](motions/motions.md)
- 加全屏或局部区域转场 → [transitions/transitions.md](transitions/transitions.md)
- 判断是否借用专用模板 → [templates/templates.md](templates/templates.md)
- 查全部 8 支原片来源、时间段与合并落点 → [source-scene.md](source-scene.md)
