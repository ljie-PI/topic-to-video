---
id: seam-open
family: transitions
runtime: module
status: verified
energy: medium
tags: [seam-open]
cases:
  - when: "motion-list #89"
    task: "axis: 'diagonal' 让顶层旧页沿对角三角收缩；底层新页始终静止，不使用中缝两半推移。"
    requires: [outgoing, incoming]
    avoid: "Continuous reading"
    aliases: ["motion-89"]
    sources: ["motion-list.md#89"]
summary: "seam-open 场景与使用说明"
---

# 转场：seam-open（中缝推开揭露）

从旧画面的指定切缝位置先微张预备缝（伴随主题细强调线提示视线落点），再迅速向两侧推开旧画面，露出居中对位的新画面核心细节。适合“全局总览 → 关键机制 / 源码 / 局部特写”以及衔接 `effects/inline-slot-expand/inline-slot-expand.md` 的槽位展开；支持**整画布全屏**与 **`params.region` 局部区域**。

## 文件

- `transitions/seam-open/seam-open.md`：本文档。
- `transitions/seam-open/seam-open.html`：静态标记和样式（`data-composition-id="seam-open"`）。
- `transitions/seam-open/seam-open.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」），依赖 `transitions/shared/transition-region.mjs`。

## 参数（`init` 的 `params`）与数据（`data`）

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸，单位 px |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]`；严格在区域内裁切与推开 |
| `at` | `0` | 转场开始时刻（局部秒） |
| `duration` | `0.50` | 整个预备开缝 + 推开总时长（建议 `0.4–0.65 s`） |
| `axis` | `"x"` | `"x"`：沿垂直中缝左右推开；`"y"`：沿水平中缝上下推开 |
| `pivot` | `0.5` | 切缝位置比例（`0.15–0.85`），可对齐旧画面上的目标焦点列或行 |
| `preGap` | `18` | 预备阶段每侧微张位移（px） |
| `ease` | `"power3.inOut"` | 推开阶段 GSAP 缓动名 |
| `data.old` / `data.from` | 可选 | 旧画面（真实 DOM 节点、`{ src, kind, fit }` 或 `{ html }`）；省略时可用 `oldTitle` / `oldBody` |
| `data.new` / `data.to` | 可选 | 新画面（真实 DOM 节点、`{ src, kind, fit }` 或 `{ html }`）；省略时可用 `newTitle` / `newBody` |

## 安装与接线

1. 复制 `transitions/seam-open/seam-open.{html,mjs}` 与 `transitions/shared/transition-region.mjs`（保持相对路径 `../shared/transition-region.mjs`）。
2. 挂载 `seam-open.html` 模板并调用 `init(root, { params, data, duration, gsap })`；局部换页时传入 `params.region`。借用的 DOM 节点在 `destroy()` 时按原始文档顺序归还原父节点。

## 避免

- 避免新画面核心主体远离切缝位置导致视线跳转突兀；尽量让新画面的焦点对准 `pivot`。
- 避免连续多个相邻切点反复开缝，保留给关键的“深入细节”转折点。

## T16 变体

axis: 'diagonal' 让顶层旧页沿对角三角收缩；底层新页始终静止，不使用中缝两半推移。
