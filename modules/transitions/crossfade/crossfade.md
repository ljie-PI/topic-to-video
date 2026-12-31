---
id: crossfade
family: transitions
runtime: module
status: verified
energy: medium
tags: [crossfade]
summary: "crossfade 场景与使用说明"
---

# 转场：crossfade（原地交叉溶解）

旧内容原地淡出、新内容原地淡入，位置与缩放严格保持不变（位移为 `0`、缩放为 `1`），用于「同一主题的延续」或「同一图示的前后两态切换」（如封面 → 首页、原始图 → 标注图）。淡出完成后旧层彻底隐藏（`display: none`），不保留残影。支持**全屏**或 **`params.region` 局部区域**。

## 文件

- `transitions/crossfade/crossfade.md`：本文档。
- `transitions/crossfade/crossfade.html`：静态标记和样式（`data-composition-id="crossfade"`）。
- `transitions/crossfade/crossfade.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸，单位 px |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]` |
| `at` | `duration / 2`（默认 `0.25`） | 溶解中点（局部秒） |
| `duration` | `0.5` | 总溶解时长（建议 `0.4–0.6 s`，不超过 `0.8 s`） |
| `ease` | `"none"` | 缓动；原片实测为近线性 |
| `data.outgoing` / `data.from` | 可选 | 旧层内容（DOM Element、`{ src, kind, fit }`、`{ html }` 或 URL） |
| `data.incoming` / `data.to` | 可选 | 新层内容（同上） |

## 避免

- 不要在溶解期间同时触发页内元素入场动画。
- 不要加缩放或位移；不要把旧内容残影当特效保留。
- 需要明确「翻页」感时改用 `transitions/page-slide-over/page-slide-over.md`；标题需要缩入页眉时改用 `transitions/title-morph/title-morph.md`。

## 来源

`v1` `t=4.3–5.9` 与 `t=5.2–10.6` 像素测量；`v5` `t=5.6–7.2` 逐帧条带确认。

## 常驻节点与分段时序

可选 data.preserve 数组接受 DOM 节点或内容描述；它们独立置顶，不参与淡化，destroy() 归还借用节点原位置。outDuration / inDuration / overlap 可在 params 或 data 设置，分别控制淡出、淡入和交叠时长；data 优先。未设置时保持原有 duration 居中交叉溶解行为。
