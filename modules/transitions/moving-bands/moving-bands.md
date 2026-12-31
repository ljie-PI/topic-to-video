---
id: moving-bands
family: transitions
runtime: module
status: verified
energy: medium
tags: [moving-bands]
cases:
  - when: "motion-list #64"
    task: "mode: 'blinds' 令条带先盖后揭，axis: 'x' 为水平百叶窗，axis: 'y' 为垂直百叶窗；完全盖住时交接。"
    requires: [outgoing, incoming]
    avoid: "Continuous reading"
    aliases: ["motion-64"]
    sources: ["motion-list.md#64"]
  - when: "motion-list #65"
    task: "mode: 'blinds' 令条带先盖后揭，axis: 'x' 为水平百叶窗，axis: 'y' 为垂直百叶窗；完全盖住时交接。"
    requires: [outgoing, incoming]
    avoid: "Continuous reading"
    aliases: ["motion-65"]
    sources: ["motion-list.md#65"]
summary: "moving-bands 场景与使用说明"
---

# 转场：moving-bands（分带错峰滑换）

将旧画面沿自定义行/列边界（或等分条带）切分为多条带状层，按设定顺序错峰沿主轴滑出，干脆揭露底层已就位的新画面。适合排行榜、对比矩阵、多栏架构卡片与分行表格换页；支持**整画布全屏**与 **`params.region` 局部区域**。

## 文件

- `transitions/moving-bands/moving-bands.md`：本文档。
- `transitions/moving-bands/moving-bands.html`：静态标记和样式（`data-composition-id="moving-bands"`）。
- `transitions/moving-bands/moving-bands.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」），依赖 `transitions/shared/transition-region.mjs`。

## 参数（`init` 的 `params`）与数据（`data`）

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸，单位 px |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]`；严格在区域内裁切与滑动 |
| `at` | `0` | 转场开始时刻（局部秒） |
| `duration` | `0.55` | 整个分带滑换总时长（建议 `0.4–0.7 s`） |
| `axis` | `"x"` | `"x"`：水平行条带沿 X 轴滑出；`"y"`：垂直列条带沿 Y 轴滑出 |
| `bands` | `4` | 未提供 `cuts` 时的均分条带数（范围 `2–12`） |
| `cuts` | 省略 | 可选内部分界像素数组（相对 `region` 高或宽，例如 `[180, 360, 540]`），贴合表格行/列真实边界 |
| `order` | 递增顺序 | 可选与条带数量相同的优先级数组（如 `[0.45, 0, 0.35, 1]`），数值越小越先启动（可让关键行领跑） |
| `lag` | `0.42` | 错峰占比（`0–0.75`），决定最早与最晚条带启动的间隔 |
| `direction` | `-1` | 滑出方向：`-1` 向左/向上，`1` 向右/向下 |
| `ease` | `"power3.inOut"` | GSAP 缓动名 |
| `data.old` / `data.from` | 可选 | 旧画面（真实 DOM 节点、`{ src, kind, fit }` 或 `{ html }`）；省略时可用 `oldTitle` / `oldBody` |
| `data.new` / `data.to` | 可选 | 新画面（真实 DOM 节点、`{ src, kind, fit }` 或 `{ html }`）；省略时可用 `newTitle` / `newBody` |

## 安装与接线

1. 复制 `transitions/moving-bands/moving-bands.{html,mjs}` 与 `transitions/shared/transition-region.mjs`（保持相对路径 `../shared/transition-region.mjs`）。
2. 挂载 `moving-bands.html` 模板并调用 `init(root, { params, data, duration, gsap })`；局部换页时传入 `params.region`。借用的 DOM 节点在 `destroy()` 时按原始文档顺序归还原父节点。

## 避免

- 避免把条带切得过碎（超过 8 条会显得杂乱）。
- 避免 `cuts` 落在某行正文中间把字从腰斩开；按行/列真实分界切分。
- 避免在短促过场中连续两次反复使用同一分带方向。

## T16 变体

mode: 'blinds' 令条带先盖后揭，axis: 'x' 为水平百叶窗，axis: 'y' 为垂直百叶窗；完全盖住时交接。
