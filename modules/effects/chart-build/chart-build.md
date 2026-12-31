---
id: chart-build
family: effects
runtime: module
status: verified
energy: medium
tags: [chart-build]
summary: "chart-build 场景与使用说明"
---

# 可选参考实现：chart-build（图表与核心指标动态构建）

**用于演绎柱状对比、趋势折线面积构建，或单点冲击性大数字指标（hero metric）。**

1. 舞台采用 `1:1` 像素 `viewBox`，不叠加外框、整区背景或网格底板；`1px` 坐标轴/辅助网格线用 `--c-ink2` 与 `--c-border` 的混合色保证纸纹上的细线对比度。
2. 支持三种 `variant`：
   - `"bar"`（默认）：根据容器朝向与标签长度自动选用纵向柱或横向条，柱体随 `at` 渐进生长，等宽数字（`tabular-nums`）同步滚动至目标值；
   - `"line"`：`1.5px` 趋势曲线通过 `pathLength="1"` 渐进描边，配半透明渐变面积裁切揭示、数据点圆环锚点与右上角实时跟随读数；
   - `"metric"`：单点大数字冲击卡（对应 `effects/effects.md`），超大号等宽数字滚动计数、进度量尺生长与结论说明同框适配。
3. 标题、分类名、刻度标签与底部结论条均经确定性字宽模型测量折行或缩字号（阅读字 `>= 26px`、刻度辅助字 `>= 22px` UI），不溢出承载框。

## 文件

- `effects/chart-build/chart-build.md`：本文档。
- `effects/chart-build/chart-build.html`：静态标记和样式。
- `effects/chart-build/chart-build.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」）。
- `effects/shared/scene-utils.mjs`：视觉无关的文本测量、折行、时间与舞台工具。
- `effects/shared/craft-shapes.mjs`：本实现选用的纸卡与印刷纹理原语。

上述两个共享 `.mjs` 与本实现的 `.html`、`.mjs` 一同复制到工程 `compositions/`，保持平铺文件名。

## 依赖（来自设计主题，视频的 `index.html` 必须提供）

| 变量 | 用在哪里 |
|---|---|
| `--c-card` / `--c-surface` | 半透明图表底板、常规对比柱底、结论条底 |
| `--c-border` | 普通柱体与结论条细框（`1px`）、坐标轴与辅助虚线（`1px`） |
| `--c-ink` / `--c-ink2` | 标题、分类标签、常规数值 / 次要说明与坐标刻度 |
| `--c-focus` / `--c-focus-tint` | 主趋势线、渐变面积、强调柱体、数据点外圈与核心读数 |
| `--c-positive` | 正向数据项的关键数字；柱体仍保持中性，不铺绿色大面积填充 |
| `--font-sans` / `--font-mono` | 文本与等宽数字字体 |

## 安装与挂载

1. 把本实现的 `.html`、`.mjs` 与共享的 `scene-utils.mjs`、`craft-shapes.mjs` 一起复制到视频工程的 `compositions/`。
2. 在当前视觉 scene 的目标 content 区域挂载：
   - `data-composition-id="chart-build"`，`data-composition-src="compositions/chart-build.html"`；
   - `data-start` 为场景起点，`data-duration` 为场景时长。
3. 在工程 adapter 中调用 `init(root, { params, data, duration, gsap })`，按局部秒驱动返回的暂停 `timeline`。

## 参数（`init` 的 `params`）

| 参数 | 默认 | 说明 |
|---|---|---|
| `x`, `y` | `0, 0` | 舞台相对 `#root` 左上角的像素偏移 |
| `width`, `height` | 宿主像素宽高（回退 `1048, 788`） | 舞台像素尺寸，SVG 自动设置 `viewBox="0 0 width height"` |
| `variant` | `"bar"` | `"bar"`（柱状/条形对比）、`"line"`（折线面积构建）或 `"metric"`（大数字指标卡） |
| `orientation` | `"auto"` | 仅 `"bar"` 有效：`"auto"`（竖屏、多条目或长标签自动改横向条）、`"vertical"` 或 `"horizontal"` |
| `title` | `""` | 图表顶部标题（`>= 30px`） |
| `unit` | `""` | 数值单位后缀（如 `"ms"`、`"%"`、`"×"`） |
| `prefix` | `""` | 数值前缀（如 `"+"`、`"$"`） |
| `enterDuration` | `0.4` | 本参考实现的默认构建时长基准，单位为局部秒；可按场景覆盖 |
| `easing` | `"power2.out"` | 本参考实现的默认 GSAP 缓动名；可按场景覆盖 |
| `data` | `"chartBuild"` | 工程数据（`window.VIDEO`）中对应的键名 |

## 数据（`init` 的 `data`，工程里通常来自 `window.VIDEO.chartBuild`）

```js
// variant: "bar" 或 "line"（items 与 points 均可）
chartBuild: {
  items: [
    { label: "基线方案", value: 42, at: 0.2 },
    { label: "缓存优化", value: 78, at: 1.0 },
    { label: "零拷贝流水线", value: 136, displayValue: "136 req/s", at: 1.9, emphasis: true },
  ],
  summary: "吞吐量较基线提升 3.2 倍，尾延迟保持稳定",
  summaryAt: 2.6,
}

// variant: "metric"
heroMetric: {
  label: "端到端编码吞吐提升",
  value: 3.2,
  displayValue: "3.2",
  detail: "1920×1080 30fps H.264 实测均值",
  summary: "半透明纸纹与 1px 辅助网格无断线",
  at: 0.3,
}
```

## 场景判断

# Component：chart（图表）

趋势、分布、数值对比、benchmark 曲线、占比。

## 适用场景和触发信号

- 旁白描述趋势、benchmark curve、成本对比、速度对比、占比、分布。
- 典型信息要素：chart_type、series、axis labels、highlighted points、summary。
- 旁白分别讨论一张大表里的多个独立数值维度时，可拆成多个图表逐个讲；仅在有明确数值序列或表格数据时才绘制图表，禁凭空编造数据。

## 区域尺寸建议

- 单 chart 是常态：坐标轴标签、刻度、图例都要可读，宁可少画一条 series。
- 2–3 个 small multiples 是上限；更多就分页或拆 scene。
- 竖屏 chart 的宽度受内容区限制，高度建议占内容区的 1/2 以上，横向滚动条不如分页。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **折线 / 面积 / 柱状分步构建**
  - **横屏**
    - 图区 `800–1400px × 360–520px`，坐标轴 `1.5px`（网格比轴淡一档）、折线 `2.5–3px` + 面积 `--c-focus-tint`（40–60% 不透明）、柱宽 `24–48px`（间距 ≥ 柱宽 50%），系列 ≤ 3。坐标轴先入场 → 折线左向右 `effects/effects.md`（`0.6–1.0s`）或柱条 `effects/effects.md`（`0.3–0.5s` + `0.05–0.1s` 错峰）→ 关键点 `effects/effects.md` 出标与读数；禁用 3D 饼图/柱图。
  - **竖屏**
    - 图区改为内容区全宽 × 高 `420–560px`（纵向拉长），坐标轴标签 `16–18px`、刻度不省略；柱状改纵向柱、柱宽 `32–56px`（间距 ≥ 柱宽 50%）；图例移到图下方一行而非右侧；scrub 读数固定在图上方；系列仍 ≤ 3，入场与出标节奏不变。
- **横向指标条与结论放大**
  - **横屏**
    - `1–4` 条，每条含标签（`24–26px`）+ 等长轨道（高 `24–32px`，圆角 `6–8px`）+ 右端数值（`32–40px` 粗体）。空轨道先入场 → `effects/effects.md`（`0.5–1.0s`）填充 → 数值出现；对比第二条在第一条稳 `1s` 后入场，并在空白区弹出倍数或百分比大字结论（如 `72–96px`）。不同量纲不可共用同一轨道。
  - **竖屏**
    - 每条轨道通栏（宽约 `940px`、高 `28–36px`），标签在轨道上方、数值在轨道右端；`1–4` 条纵向排布，条间距 `32–40px`；倍数或百分比大字结论压到 `64–88px` 并放最后一条下方通栏；`effects/effects.md` 填充与第二条延后 `1s` 的节奏不变。
- **多档基准曲线与双仪表同步**
  - **横屏**
    - 多档评测曲线按档位逐段构建折线与面积，并只高亮当前主角系列；双半圆仪表严格共享最大刻度与零点，指针、弧长与读数用 `effects/effects.md` 同步落定。
  - **竖屏**
    - 多档评测曲线在上（内容区全宽 × 高 `360–460px`），双半圆仪表在下并排（各占半宽）而非左右；仪表仍严格共享最大刻度与零点，指针、弧长与读数用 `effects/effects.md` 同步落定；当前主角系列高亮规则不变。
- **通用摆法（兜底）**
  - **横屏**
    - 单 chart + summary rail：图在左，结论在右；或 chart 居中，下方一行 summary。
    - scrub 型图表（随旁白推进读数）适合宽幅横屏。
    - 动效与配色：坐标轴 `effects/effects.md` 入场，系列用 `effects/effects.md` 或 `effects/effects.md` 构建，关键点用 `effects/effects.md` 出标。主 series 用 `--c-focus`，辅助 series 用 `--c-ink2` / `--c-muted`。
  - **竖屏**
    - 单 chart 纵向拉长，避免 3 个以上小图挤一屏。
    - 多 series 时突出主 series，其余降透明度，必要时拆 scene。
    - 动效与配色（竖屏）：竖屏图区改为内容区全宽并纵向拉长：坐标轴 `effects/effects.md` 入场、系列 `effects/effects.md` 或 `effects/effects.md` 构建、关键点 `effects/effects.md` 出标的顺序不变；图例移到图下方一行，scrub 读数固定在图上方。主 series `--c-focus`、辅助 series `--c-ink2` / `--c-muted` 不变。

## 动效候选与应避免

候选：SVG / path draw（曲线生长）、bar / area build（柱 / 面积逐段建立）、chart scrub readout（读数随旁白更新）、marker travel（标记点沿曲线移动）。

避免：图表整张一次淡入且没有数据推进；动画完成后所有 series 同等亮度没有主次。

## 用色

- 通用：focal series 用 `--c-focus`；辅助 series 用中性灰（`--c-ink2` / `--c-muted`）；语义 series 表达真实数据语义。
- 各主题只写和通用写法不同的地方：

| 主题 | 图表用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | 主 series 与当前读数用 `--c-focus`；增长 / 正面结果只在关键数字或小标记上用 `--c-positive`，不铺整根绿色柱体。 |
| producthunt | maker / 增长的 series 用 `--c-positive`，注册 / 流量用 `--c-info`；`--c-highlight` 只做数据点 marker，不做线色。 |

## 可选参考实现

以下仅是一种可运行示例；不读取或复制它，也可以按上述思路自主实现。

- `effects/chart-build/`（文档见 `effects/chart-build/chart-build.md`）：支持 `variant: "bar"`（横纵向自适应柱条对比）与 `variant: "line"`（趋势折线 + 渐变面积 + 实时 `tabular-nums` 跟随读数）。
