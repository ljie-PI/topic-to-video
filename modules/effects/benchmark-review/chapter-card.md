---
id: chapter-card
family: effects
runtime: module
status: ready
energy: medium
tags: [chapter-card]
summary: "chapter-card 场景与使用说明"
---

# 转场：chapter-card（章节卡与媒体框交接）

系列演示/多章盘点的连续转场：同一个媒体外框先由上一章区域缩回中央小卡，切换新章节号与新媒体后，再等比扩展到下一章的主演示区，章节标记同步停靠到顶部，保持空间连续性而无白闪硬切。所有色彩读主题变量，支持**全屏**或 **`params.region` 局部区域**。

## 文件

- `effects/benchmark-review/chapter-card.md`：本文档。
- `effects/benchmark-review/chapter-card.html`：静态标记和样式（`data-composition-id="chapter-card"`）。
- `effects/benchmark-review/chapter-card.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]` |
| `at` | `0.8`（不小于 `shrinkDuration`） | 章节交接中点（局部秒） |
| `shrinkDuration` / `expandDuration` | `0.8` / `0.75` | 缩卡与扩框时长 |
| `surface` | `transparent` | 可选背景遮盖色（如 `var(--c-canvas)`） |
| `data.from` | `{ chapter, mediaRect, media }` | 上一章标记、外框矩形（相对 `region`）与旧媒体 |
| `data.to` | `{ chapter, mediaRect, media }` | 下一章标记、目标演示矩形（相对 `region`）与新媒体 |
| `data.cardRect` | 按 `region` 居中计算 | 过渡中段小卡矩形 |
| `data.project` | `""` | 右上角系列/对象名称 |

## 避免

- 旧评分、新章节号与新媒体三者同时抢占焦点。
- 小卡内部空白后再硬切全屏视频，破坏外框连续性。

## 来源

`QW` 封面 → 章节 → 浏览器演示，以及评分 → 下一章节（如 `t=68.5 s`）。
