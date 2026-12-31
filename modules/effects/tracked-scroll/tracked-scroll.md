---
id: tracked-scroll
family: effects
runtime: document
status: planned
energy: medium
tags: [tracked-scroll]
summary: "tracked-scroll 场景与使用说明"
---

# tracked-scroll：固定视口内的确定性滚动

## 适用场景（结合原视频）

- **何时选用**：长网页实录、数十行评测排行榜、长代码文件、长文档/README，需要在固定浏览器或面板视口内平滑滚动并精准停在当前讲解行/区域。
- **原视频场景**：
  - `QW-S03 (9–63 s)`：长网页“我没有昨天”在固定纸边浏览器内分段滚动阅读。
  - `QW-S04 / S07 / S10 / S11`：单项评分卡与综合总榜在固定高度视口内平滑滚到当前高亮模型行并停稳。
  - `GLM-S14`：多行基准表按板块高亮推进。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `viewportRect` | 必填 | 固定不动且带 `overflow: hidden` 的外框 |
| `contentHeight` | 必填 | 内部实际内容高度 |
| `stops` | 必填 | `[{ y, at, hold }]`（目标滚动偏移、到达秒、停留秒） |
| `speed` | `≤ 60 px/s`（无显式时长时） | 保证人眼可扫读 |
| `ease` | 长滚动用 `none`；短距离寻行用 `sine.inOut` | 正反 seek 由局部时间纯函数计算 |

## 组合与用法

- 视口位置与字号缩放保持不变，只平移内部内容 `y`；每个重点停靠 `0.6–1.2 s`。
- 榜单寻找当前项时，确保目标行完整停在视口中上部或视觉中心，不贴边裁切。
- 常被 `effects/effects.md`、`effects/effects.md`、`effects/effects.md`、`effects/effects.md` 引用。

## 应避免

- 把整页缩到极小再快速滚动导致文字根本无法辨认。
- 滚动条指示器与内部内容真实偏移脱节，或首尾越过内容边界。
