# draw-connector：连线 / 折线 / 标注引线生长

## 适用场景（结合原视频）

- **何时选用**：流程图上下游连接、截图或等距插画的标注引线、折线图从左向右描绘、或编号网格向中心模型汇聚的辐射线。
- **原视频场景**：
  - `v1 t≈151–156`：等距机房设备上端点先落位，引线向外延伸后再弹出标签卡。
  - `v1 t≈200–215`：Router 批处理折线图从左向右生长。
  - `v4 t≈30–45`：智能体事件循环流程连线；`v2 t≈200` 28 个领域向 M4 汇聚线。

## 参数

| 项 | 推荐值 | 说明 |
| --- | --- | --- |
| 时长 | 短连线 `0.3–0.5 s`；长路径/折线 `0.6–1.0 s` | SVG `stroke-dashoffset` 或 Canvas 路径裁切 |
| 缓动 | `power2.out` / ease-out | 线宽全程不变 |
| 端点顺序 | 两端节点到位 → 起点圆点先出 → 线生长 → 终点箭头/标签最后出 | 方向严格顺语义流向 |

## 组合与用法

- 若只需静态连线延伸，用本原语；若连线画完后还需信号粒/token 沿真实曲线跑动，进阶使用 `motions/path-flow.md`。
- 多条连线配合 `motions/stagger-reveal.md` 错开；常被 `components/info/process-flow/process-flow.md`、`components/info/chart/chart.md`、`components/media/illustration-scene.md`、`components/media/media-first.md` 引用。

## 应避免

- 连线早于两端的节点出现。
- 多条无关连线同时生长导致视线散乱。
