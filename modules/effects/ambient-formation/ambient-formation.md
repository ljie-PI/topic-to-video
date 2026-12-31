---
id: ambient-formation
family: effects
runtime: document
status: planned
energy: medium
tags: [ambient-formation]
summary: "ambient-formation 场景与使用说明"
---

# ambient-formation：固定种子颗粒聚形与轻落位

## 适用场景

- **何时选用**：片头封面、品牌/模型开场，需要把抽象概念或硬件载体从离散视觉粒子凝聚为清晰的圆环、徽标或芯片构图，建立第一印象。
  - 纸本封面上约千粒固定种子颗粒从散落态聚拢成有机圆环，同时衬线主标题与任务目录落位。
  - 3D 芯片/矩阵模块从略偏位置缓慢落定并点亮核心格，随后型号与状态逐项显现。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `seed` | 必填 | 固定 PRNG 种子，确保任意帧可确定性重建 |
| `count` | `800–1200` | 按画布密度与性能可调 |
| `targets` | 必填 | 每粒子的目标圆环/标志采样点 |
| `duration` | `1.5–3.0 s`（默认 `2.2 s`） | 聚形时长 |
| `drift` | `0–6 px` | 成形后最多一次极轻确定性偏移后完全停稳 |
| `ease` | `power3.out` | 前快后稳的收拢缓动 |

## 组合与用法

- 粒子初始坐标、半径、灰度均由 `seed` 纯函数生成，`seek(t)` 直接按时间插值绘制（推荐 Canvas 2D），完全支持正反向跳转。
- 主体标题或芯片可配合 `effects/effects.md` 同步落位。
- 常被 `effects/effects.md`、`effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 禁止使用未固定种子的 `Math.random()` 或无限循环噪动。
- 颗粒密度不要遮挡主标题对比度，成形后必须停稳。
