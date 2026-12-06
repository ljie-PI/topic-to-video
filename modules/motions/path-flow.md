# path-flow：路径生长与信号沿曲线流动

## 适用场景（结合原视频）

- **何时选用**：不仅要画连线，还要清晰展示「token / 请求 / 数据 / 梯度 / 回路信号」沿真实曲线在系统组件之间流动或走完 1–2 轮循环闭环。
- **原视频场景**：
  - `GLM-S01 / S06 / S08 / S10 / S12 / S23`：Loop Transformer 的 Pass 1 → Pass 2 共享权重反馈回路、门控残差流、稀疏索引复用路径。
  - `MM-S02 / S19 / S21 / S23 / S25`：MoE 文本 Token 路由到 384 专家格、7nm 芯片总线逐段点亮、FPGA→GPU→视频验证闭环、128 头汇聚到 KV。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `path` | 必填 | 确定性 SVG/贝塞尔曲线与语义方向 |
| `drawDuration` | `0.5–0.9 s`（默认 `0.7 s`） | 路径按归一化长度从 `0 → 1` 生长 |
| `travelDuration` | `0.6–1.2 s`（默认 `0.8 s`） | 信号粒（圆点/方块/token）沿完全相同曲线移动 |
| `ease` | `power2.inOut`（匀速数据流用 `none`） | 到达终点后停稳 |

## 时间规格与用法

1. `0–20%`：起点端口显现；`0–70%`：曲线生长，后半段出箭头。
2. `10–100%`：信号严格通过 `getPointAtLength` 或参数方程贴曲线移动，绝不走直线抄近路。
3. 到达目标节点可触发一次 `motions/focus-pulse.md`；循环机制仅演示有语义的 1–2 轮（每轮更新 `Pass 1 / Pass 2` 标签）然后停稳，严禁无限循环。
4. 常被 `components/info/mechanism-loop.md`、`components/info/memory-pipeline.md`、`components/info/expert-routing.md`、`components/info/fanout-aggregation.md`、`components/info/process-flow/process-flow.md` 引用。

## 应避免

- 信号点走直线而连线是弯曲线。
- 大量等亮路径同时跑点，观众找不到当前因果链。
