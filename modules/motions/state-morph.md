# state-morph：节点 / 控件 / 窗口连续状态变形

## 适用场景（结合原视频）

- **何时选用**：工程机制图中的节点在「未激活 → 当前焦点 → 中性完成态」间平滑迁移，或基准表高亮行移动、币种切换、新窗口平滑覆盖旧窗口建立层级。
- **原视频场景**：
  - `GLM-S02 / S04 / S06 / S10–S12 / S14 / S22 / S23`：Loop 轮次切换、门控/KV 状态迁移、基准表当前行高亮移动、产品入口开放态落位。
  - `MM-S06 / S10 / S15 / S19 / S22–S24 / S34 / S36`：显存块占用、16-token 对齐 4KiB 块替换、窗口覆盖焦点切换、国内/海外 API 币种切换但列位不动。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `from` / `to` | 必填 | 明确的底色、边框线宽（`1 → 1.4–2 px`）、文字色、标记或覆盖层位置 |
| `duration` | `0.25–0.45 s`（默认 `0.30 s`） | 短促平滑，不做硬跳 |
| `ease` | `power2.inOut` | 双向可逆，正反 seek 一致 |
| `recedeOpacity` | `1`（正文文字不降对比度） | 已完成节点退回中性浅底，保留空间记忆 |

## 组合与用法

- 窗口焦点切换时，新窗口从边缘平移覆盖并提升明度，旧窗口退居底层仍保留位置关系。
- 常被 `components/info/mechanism-loop.md`、`components/info/memory-pipeline.md`、`components/info/leaderboard.md`、`components/info/comparison-matrix.md`、`components/info/list-grid.md` 引用。

## 应避免

- 用五颜六色的「完成紫框」「成功绿框」与当前焦点争抢视线。
- 让已讲完的结构节点彻底消失，破坏观众空间心智图。
