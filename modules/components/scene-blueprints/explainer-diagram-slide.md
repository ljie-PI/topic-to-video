# Scene Blueprint：explainer-diagram-slide（讲义图示页）

用节点 + 连线讲清一段流程、架构或状态迁移，页内按旁白顺序逐个点亮（源自 `v1 t≈0–6/60–75`、`v3 t≈80`、`v4 t≈30–45/99`、`v5 t≈15`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：用 4–8 个节点与有向连线讲清一套流程、组件协作、状态流转或决策分支。
- 触发信号：旁白按顺序解释「先做什么、经过什么模块、流向哪里、反馈给谁」的因果链。
- 不适用：若重点在定量数值对比改用 `explainer-chart-slide`；若存在循环共享权重/MoE 路由/内存预取等特定算法结构，直接看 `release-mechanism-diagram` 或对应 `components/info/` 专图。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 章节编号/名 + 页主标题（论点句） | `components/chrome/section-heading.md`（方案 A + B） |
| `main` | 节点 + 连线（可选窗口外框或页内步骤 chip） | `components/info/process-flow/process-flow.md`（方案 B/C）、`components/info/architecture/architecture.md`、`components/media/media-first.md`（方案 B） |
| `caption-bar` | 单行字幕 | `widgets/caption-bar/` |

## 结构与几何

- 一页 `4–8` 节点（圆角 `12–16px`，`180–320px × 64–96px`），间距横 `60–120px` / 纵 `40–72px`，连线 `1.5–2px` 圆角折线 + `8–10px` 实心箭头；超过 8 节点先总览再分页。
- 需要表达「界面里的图」时套桌面窗口外框；稀疏 3 节点流程可配 `components/media/pixel-scene.md` 小角色。

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `nodes[].at` | 是 | 每个节点出现时刻 |
| `edges[].at` | 否 | 每条连线开始生长时刻 |
| `focusAt[]` | 否 | 焦点切换至某条路径时刻 |

## 时间演进

1. 窗口外框（如有）先 `motions/rise-fade.md`（`0.3s`）→ 节点按旁白 `0.3–0.6s` 错峰出现 → 两端节点到位后连线用 `motions/draw-connector.md`（`0.3–0.5s`）生长。
2. 每次只高亮当前路径，其余经 `motions/dim-highlight.md`（`~0.8s`）退为灰阶；分支/异常处用 `motions/pop-badge.md` 弹 `24px` 徽标；关键状态停留 `1.5–2s`。

## 应避免

- 节点和连线不要一次全亮；无端点不画连线；不用装饰粒子替代状态转移；不同时高亮两条不相干路径。
