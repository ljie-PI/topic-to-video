---
id: grid-layer-reveal
family: transitions
runtime: module
status: verified
energy: medium
tags: [grid-layer-reveal]
summary: "grid-layer-reveal 场景与使用说明"
---

# 转场：grid-layer-reveal（网格细节层揭开）

从概览/结论层平滑切入工程细节/网格层（或从细节层退回验证层）：旧层先退为低对比，新层底面与细网格在约 `0.6 s` 内揭开，随后可选结构线索胶囊与新标题进入。**彻底解耦主题色**，所有颜色默认读当前主题 CSS 变量（浅色或深色主题均可直接复用）；支持**全屏**或 **`params.region` 局部区域**。

## 文件

- `transitions/grid-layer-reveal/grid-layer-reveal.md`：本文档。
- `transitions/grid-layer-reveal/grid-layer-reveal.html`：静态标记和样式（`data-composition-id="grid-layer-reveal"`）。
- `transitions/grid-layer-reveal/grid-layer-reveal.mjs`：导出 `init`，依赖 `transitions/shared/transition-region.mjs`。

## 参数（`params`）与数据（`data`）

| 键 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]` |
| `at` | `0.6`（最小 `0.4`） | 切点（局部秒） |
| `surface` / `background` | `var(--transition-surface, var(--c-canvas))` | 目标层底面色 |
| `gridColor` | `var(--transition-grid-color, ...)` | 工程网格线颜色 |
| `gridSize` | `40` | 网格步长（px） |
| `grid` | `true` | `false` 时不画网格，仅做表面淡入 |
| `carry` | `""` | 可选保留/携带的结构线索标签（字符串或数组） |
| `nextTitle` | `""` | 可选新层次标题 |
| `carryColor` / `titleColor` | `var(--c-focus)` / `var(--c-ink)` | 线索与标题颜色覆盖 |
| `data.outgoing` / `data.incoming` | 可选 | 旧层与新层内容 |

## 时间线

| 相对切点 | 动作 |
| --- | --- |
| `at - 0.4 … at` | 旧层退为低对比（`opacity: 0.14`） |
| `at - 0.1 … at + 0.5` | 目标表面与细网格揭开，旧层于 `at + 0.52` 彻底隐藏 |
| `at + 0.2 … at + 0.6` | 新内容、携带线索与新标题依次落位 |

## 避免

- 全片频繁明暗来回切换造成视觉疲劳。
- 同时保留旧层文字与新层高对比文字，或使用强闪白。

## 来源

`GLM` `t≈67 s` 白底概览切换至深蓝网格门控/缓存层。
