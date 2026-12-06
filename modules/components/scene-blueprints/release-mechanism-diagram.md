# Scene Blueprint：release-mechanism-diagram（机制分步图解）

把抽象模型/系统架构变成可追踪的对象、连线与轮次状态（源自 `GLM S08/S10`、`MM S02/S22/S25/S29`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：深入剖析模型架构或系统内核（循环层、门控更新、稀疏路由、缓存调度、多阶段流水线），需要追踪对象与状态随轮次变化。
- 触发信号：旁白进入「它底层是怎么算的」「第 t 步状态如何更新」「为什么能省显存/降延迟」等硬核机制讲解。
- 不适用：浅层功能清单或只有 3 步线性流程时，用 `explainer-diagram-slide` 或 `components/info/process-flow/process-flow.md` 更清晰，避免过度复杂化。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 小节眉标与机制标题 | `components/chrome/section-heading.md`（方案 D） |
| `main` / `side` | 稳定结构图（循环/路由/显存流水/扇出汇聚）+ 右侧或下方当前步骤说明卡 | `components/info/mechanism-loop.md`、`components/info/expert-routing.md`、`components/info/memory-pipeline.md`、`components/info/fanout-aggregation.md` |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `steps[].at` | 是 | 每一步点亮对应对象、连线生长或信号移动并更新说明卡的时刻 |
| `summaryAt` | 否 | 机制收束结论出现时刻 |

## 时间演进

1. 先稳稳立出基础结构与输入/输出端点。
2. 每个 `steps[].at` 经 `motions/path-flow.md` / `motions/state-morph.md` 点亮当前对象并刷新右侧说明卡；已讲对象保留中性上下文。
3. 结尾在 `summaryAt` 落稳一句机制结论后停止运动。

## 应避免

- 严禁用无限流动粒子代替有因果的路由/读写/循环；每步只强调一个焦点对象；不重画整个坐标系破坏空间连续性。
