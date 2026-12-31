---
id: page-slide-over
family: transitions
runtime: module
status: verified
energy: medium
tags: [page-slide-over]
summary: "page-slide-over 场景与使用说明"
---

# 转场：page-slide-over（新页滑入覆盖）

常规换页转场：新页从一侧（默认右侧）平滑滑入覆盖旧页，旧页保持静止不动；新页左边缘为一条利落的垂直直线，无阴影、无羽化、无缩放。支持**整页全屏**或 **`params.region` 局部区域**（如只滑入 `main` 区、不触碰常驻导航/主持人/字幕）。

## 文件

- `transitions/page-slide-over/page-slide-over.md`：本文档。
- `transitions/page-slide-over/page-slide-over.html`：静态标记和样式（`data-composition-id="page-slide-over"`）。
- `transitions/page-slide-over/page-slide-over.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」），依赖 `transitions/shared/transition-region.mjs`。

## 实测参数（来自 `v1`–`v5`）

| 项 | 实测基线 |
| --- | --- |
| 时长 | `0.33 s`（10 帧 @ 30 fps；`v4` 为 8–9 帧 ≈ `0.3 s`） |
| 缓动 | `power2.inOut`（cubic ease-in-out，实测中点 p = 0.500） |
| 边缘 | 垂直直线贯穿区域全高，无阴影、无羽化 |
| 旧页行为 | 静止不动，被新页覆盖后卸载或隐去，不留残影 |

## 参数（`init` 的 `params`）与数据（`data`）

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布尺寸，单位 px |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]`；滑入位移和裁切严格限制在区域内。**仅模板模式可用**（见下方「局部区域的挂载前提」） |
| `at` | `0` | 滑入开始时刻（局部秒） |
| `duration` | `0.33` | 换页时长（建议不超过 `0.4 s`） |
| `ease` | `"power2.inOut"` | GSAP 缓动名 |
| `direction` | `"left"` | `"left"`（从右向左进入）、`"right"`、`"up"`、`"down"` |
| `enabled` | `true` | `false` 时不做位移动画（如片头首屏） |
| `target` | 模板 `#pso-incoming` 或 `root` | 可直接传目标 DOM 节点或选择器，让现有 scene 节点本身滑入 |
| `data.incoming` / `data.to` | 可选 | 模板模式下传入待滑入的内容（DOM 节点、`{ src, kind, fit }` 或 `{ html }`） |

## 安装与接线

1. 把 `transitions/page-slide-over/page-slide-over.html`、`page-slide-over.mjs` 以及 `transitions/shared/transition-region.mjs` 复制到工程（保持相对路径 `../shared/transition-region.mjs` 或调整 import）。
2. 全屏页换页可直接把 `page-slide-over.mjs` 的 `init` 绑定到新页面根节点，或挂载 `page-slide-over.html` 传入 `data.incoming`；局部换页时传入 `params.region`（例如某 layout 的 `main` 矩形）。

### 局部区域的挂载前提

`params.region` 的裁切由模板里的 `#pso-stage` 容器承担，因此**局部区域必须用模板模式**（挂载 `page-slide-over.html`，由 `init` 接管 `#pso-stage` / `#pso-incoming`）。

- **直接根模式**（`init` 直接绑在既有页面根节点上）与 **`params.target` 模式**滑入的是宿主既有节点，模块不重新挂载宿主，也就无法把运动裁切在子矩形内。这两种模式下传入局部 `region`（或 `left` / `top` / `right` / `bottom`）会**直接抛错**，而不是静默按整幅位移盖住 region 之外的导航栏 / 主讲人 / 字幕。
- 这两种模式只能用于全画布换页：省略 `region`，让位移等于整幅画布宽度。
- 需要「人物与字幕稳固常驻、只翻主舞台」时，改用模板模式并传 `params.region = <layout 的 main 矩形>`。

## 避免

- 不要把旧页同时左推（push）；旧页必须静止。
- 不要加阴影、羽化或缩放。
- 不要在换页期间同时触发页内元素入场动画。

## 来源

`v1` `t=12.20–12.83`、`v4` `t=225.10–225.80` 逐帧测量；`v3` `t≈47`、`v5` `t≈24` 条带复核。
