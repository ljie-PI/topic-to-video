---
id: camera-journey
family: effects
runtime: document
status: planned
energy: medium
tags: [camera-journey]
summary: "camera-journey 场景与使用说明"
---

# camera-journey：确定性 3D 镜头轨道与视角旅程

## 适用场景（结合原视频）

- **何时选用**：Three.js 三维空间、建筑/体素城市漫游、天体/物理模拟、CAD 机械臂或线框视角切换，用预编排的平滑镜头替代不可控的鼠标交互。
- **原视频场景**：
  - `QW-S06 (75–93 s)`：黑洞 3D 演示的视角推进与发光吸积盘观察。
  - `QW-S09 (105–153 s)`：体素城市多镜头漫游与昼夜切换。
  - `GLM-S18 / S20 / S21`：工程机械臂、3D 鸟类场景向线框视角的镜头转换。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `shots` | 必填 | `[{ at, position, target, fov, duration }]` |
| `ease` | `sine.inOut` | 相机 `position` 与 `target` 同步插值 |
| `hold` | `≥ 0.6 s` | 每镜头起止保留可读停留 |
| `maxFovChange` | `≤ 12°` | 防止单次推近产生畸变眩晕 |

## 组合与用法

- 大范围轨道 `3–8 s`，局部推近 `1.2–3 s`；每个镜头同时插值位置与观察目标点，绝不先移位再突然甩头。
- 3D 场景内部物体状态与相机共享同一局部时间 `t`，支持任意正反向 `seek(t)` 重建完全相同的渲染帧。
- 常被 `effects/effects.md`、`effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 持续不停绕圈或高频切镜导致眩晕。
- 用 CSS 2D 倾斜伪造真正的 3D 透视空间。
