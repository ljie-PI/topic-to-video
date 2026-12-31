---
id: recap-gallery
family: effects
runtime: module
status: ready
energy: medium
tags: [recap-gallery]
summary: "recap-gallery 场景与使用说明"
---

# 转场：recap-gallery（多图回放拼贴）

尾声从榜单或结论切入本集历史代表帧回顾：旧层在 `at - 0.25 s` 退场收束，随后多张卡片按统一网格错峰（默认 `stagger: 0.14 s`）浮现，并同步给出整期收束标题。所有样式读主题 CSS 变量，支持**全屏**或 **`params.region` 局部区域**。

## 文件

- `effects/benchmark-review/recap-gallery.md`：本文档。
- `effects/benchmark-review/recap-gallery.html`：静态标记和样式（`data-composition-id="recap-gallery"`）。
- `effects/benchmark-review/recap-gallery.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]` |
| `at` | `0.35`（最小 `0.25`） | 旧层完成退场、拼贴开始展开的时刻（局部秒） |
| `columns` | 按 `items.length` 自动选 1/2/3 | 网格列数 |
| `stagger` / `itemDuration` | `0.14` / `0.42` | 卡片错峰步进与单卡入场时长 |
| `data.outgoing` | 可选 | 退场的旧榜单/旧画面 |
| `data.items` | `[]` | 每项 `{ src?, media?, html?, label? }` |
| `data.summary` | `""` | 顶部收束结论标题 |

## 避免

- 拼贴无序乱叠、卡片斜角旋转或互相遮挡关键区域。
- 塞入过长新段落文字，干扰收尾回看。

## 来源

`QW` 榜单结束进入多案例回放尾声（`t≈163 s`）。
