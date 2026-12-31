---
id: path-scrub
family: effects
runtime: document
status: planned
energy: medium
tags: [path-scrub]
summary: "path-scrub 场景与使用说明"
---

# path-scrub：路径游标按锚点分段停靠

## 适用场景（结合原视频）

- **何时选用**：连续的地图轨迹、训练/推理阶段波形、历史时间轴或师生双曲线，需要一个游标沿曲线推进并在旁白关键节点停靠、点亮职责说明。
- **原视频场景**：
  - `MM-S17 (156–166 s)`：真实滑雪地图路线从起点向终点推进并同步对照高程曲线。
  - `MM-S29 (285–300 s)`：MSynth 波形上按「出题 → 解题 → 审核」三站推进。
  - `MM-S25 / S27 / S28 / S31 / S32 / S35`：SSD 预取重叠时间线、24K→192K→1M 训练路线、稀疏注意力→SSD KV→多专家蒸馏总路线；`GLM-S17` 泛化编程历史时间轴。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `path` | 必填 | 归一化路径与位置采样函数 |
| `stops` | 必填 | `[{ progress, at, label }]`（`progress ∈ [0, 1]`） |
| `traveler` | `square` / `dot` | 游标形状 |
| `ease` | `sine.inOut` | 相邻停点间缓动 |
| `hold` | `≥ 0.35 s` | 每站最短停留 |

## 组合与用法

- 游标进度必须由相邻 `stops` 的 `at` 分段插值，**不把整段长度按总时长匀速拉完**；到达 `stop` 时点亮已走路径、显示该站标签并停留至少 `0.35 s`。
- 双曲线（如学生/教师模型分工）共享同一组 `stops` 与局部时间轴保证对齐。
- 常被 `effects/flow-path/flow-path.md`（时间轴/波浪阶段方案）、`effects/focus-callout/focus-callout.md`（地图路线实证方案）引用。

## 应避免

- 游标路过站点却没有对应的文字或路径状态反馈。
- 到达终点后往返循环。
