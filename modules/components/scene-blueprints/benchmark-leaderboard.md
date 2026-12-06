# Scene Blueprint：benchmark-leaderboard（评测综合总榜）

所有单项演示结束后，在左侧汇总焦点模型综合分与逐任务小分，右侧展示带单位与参评集合的完整总榜（源自 `QW S11`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：全部单项测试跑完后的总榜揭晓，左侧突出焦点模型的综合得分与分项小分，右侧列出完整对照榜单。
- 触发信号：旁白汇总全部测试项结果，给出最终总分和在竞品矩阵中的最终排名。
- 不适用：仅展示单个维度的简单柱图对比时，用 `explainer-chart-slide` 或 `components/info/leaderboard.md` 局部组合即可。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 总榜标题、满分/单位与参评模型集合说明 | `components/chrome/section-heading.md` |
| `main` / `side` | 左：焦点模型总分与各任务小分摘要卡；右：完整可滚动排名表 | `components/info/leaderboard.md`（方案 C）、`components/info/big-number.md` |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `subjectAt` | 是 | 左侧焦点模型总分与分项小分入场时刻 |
| `rankAt` | 否 | 右侧总榜滚至当前模型行并停稳的时刻 |

## 时间演进

1. `subjectAt` 建立焦点模型摘要（总分 + 各任务小分）。
2. 总榜立稳后在 `rankAt` 经 `motions/tracked-scroll.md` 平滑定位到当前模型行，让名次、差距与参评范围同框可读并停稳。

## 应避免

- 并列排名严格按输入呈现，不自行重排；缺项不计零规则须明确写出；只高亮唯一主角行。
