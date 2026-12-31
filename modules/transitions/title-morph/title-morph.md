---
id: title-morph
family: transitions
runtime: module
status: verified
energy: medium
tags: [title-morph]
summary: "title-morph 场景与使用说明"
---

# 转场：title-morph（标题缩入页眉）

封面页或章节分隔页的大标题不消失，而是以**左上角为缩放轴**平滑缩小并移动到页眉位置，编号/眉标按各自目标字号独立缩放，副标题与旧插画原地淡出，新正文在标题落位后再入场。页面底色与字体取自当前主题变量；支持**全屏**或 **`params.region` 局部区域**。

## 文件

- `transitions/title-morph/title-morph.md`：本文档。
- `transitions/title-morph/title-morph.html`：静态标记和样式（`data-composition-id="title-morph"`）。
- `transitions/title-morph/title-morph.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 实测参数（来自 `v4`）

- 分隔页 → 章节首页：`0.63 s`（19 帧 @ 30 fps），主标题缩放 `1 → 0.447`、编号缩放 `1 → 0.43`，缓动 `power2.inOut`。
- 封面 → 第一页：`0.5 s`（14–15 帧），主标题缩放 `1 → 0.62`、眉标缩放 `1 → 0.61`，左边界不动（`x=112 → 111`）。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]` |
| `at` | `0.4` | 变形开始时刻（局部秒） |
| `duration` | `0.63` | 变形时长（建议 `0.5–0.65 s`，不超过 `0.8 s`） |
| `bodyDelay` | `0.12` | 标题落位后到新正文入场的间隔 |
| `data.title` | `""` | 参与变形的主标题文本（变形前后同一段文字、同一字体） |
| `data.fromRect` / `data.toRect` | 按 `v4` 比例随 `region` 计算 | `{ x, y, fontSize }` 起点与终点坐标（相对 `region`） |
| `data.kicker` | `""` | 可选编号或眉标（如 `"01"`），使用独立 `kickerFrom`/`kickerTo` 插值 |
| `data.subtitle` | `""` | 可选副标题，不参与变形，前半段淡出 |
| `data.outgoing` / `data.incoming` | 可选 | 淡出的旧辅助层与落位后入场的新正文层 |

## 避免

- 不要在变形过程中更换标题文案或字体。
- 不要使用居中缩放（实测为 `transform-origin: left top`）。
- 不要把变形做成整页缩放，也不要在标题移动期间同时让正文入场。

## 来源

`v4` `t=59.0–61.0`（分隔页 → 章节首页）与 `v4` `t=0–5.0`（封面 → 第一页）逐帧几何与进度序列测量。
