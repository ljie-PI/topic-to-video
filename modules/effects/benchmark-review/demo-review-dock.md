---
id: demo-review-dock
family: effects
runtime: module
status: ready
energy: medium
tags: [demo-review-dock]
summary: "demo-review-dock 场景与使用说明"
---

# 转场：demo-review-dock（演示转评分停靠）

演示结束后将正在展示的**同一媒体框**在 `0.65 s` 内等比缩停到左侧作为证据，顶部章节标记保留不动；右侧评分卡于 `at + 0.15 s` 淡入并先亮出总分，随后在 `at + 0.75 s` 按需滚动榜单定位到当前对象并停稳。全部配色读取主题变量，支持**全屏**或 **`params.region` 局部区域**。

## 文件

- `effects/benchmark-review/demo-review-dock.md`：本文档。
- `effects/benchmark-review/demo-review-dock.html`：静态标记和样式（`data-composition-id="demo-review-dock"`）。
- `effects/benchmark-review/demo-review-dock.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]` |
| `at` | `0` | 演示框开始缩停的时刻（局部秒） |
| `dockDuration` | `0.65` | 媒体框缩停时长 |
| `data.demoFrom` / `data.demoTo` | 按 `region` 比例计算 | 媒体框起止矩形（相对 `region`） |
| `data.media` / `data.demo` | 可选 | 持续展示的同一演示媒体或 DOM 节点 |
| `data.chapter` | 可选 | `{ index, title, project }` 顶部常驻章节标记 |
| `data.review` | `{ title, score, suffix, note, rows }` | 右侧评分卡数据；`rows[]` 支持 `{ rank, name, score, focus }`，也可通过 `review.custom` 传入自定义 DOM/HTML |

## 避免

- 用交叉替换取代同一外框缩停（会割裂「刚才的演示」与「当前评价」的因果关系）。
- 评分卡从画外高速飞入，或左侧演示继续大幅跳动干扰阅读。

## 来源

`QW` 每段前端演示结束进入单项评分（如 `t=63.5 s`）。
