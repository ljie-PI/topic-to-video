# Scene Blueprint：release-evidence-board（数据证据板）

用基准表格、折线、双仪表、同尺度对照或规模阶梯支撑一个可核验的量化结论（源自 `GLM S13/S16`、`MM S05/S08/S20/S34`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：需要用同尺度基准表、多曲线对照、双仪表或规模阶梯，把多个量化证据收拢到「一个放大的核心结论」。
- 触发信号：旁白围绕 benchmark 分数、速度/成本对比、参数规模与效果曲线展开客观求证。
- 不适用：单张简单趋势图用 `explainer-chart-slide`；带实机演示后立刻打分的评测流用 `benchmark-score-review`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 证据标题与单位/口径眉标 | `components/chrome/section-heading.md` |
| `main` | 完整比较范围图表/计分板/双仪表/规模阶梯 + 空白区单一放大结论 + 来源小字 | `components/info/leaderboard.md`（方案 B）、`components/info/comparison-matrix.md`（方案 D）、`components/info/chart/chart.md`（方案 D）、`components/info/big-number.md`（方案 D） |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `items[].at` | 是 | 每项对照数据构建并标出终值的时刻 |
| `conclusion.at` | 否 | 差值/倍率/名次放大结论并锚回原数据的时刻 |

## 时间演进

1. 先建立完整坐标、单位与共享零点/基线。
2. 在 `items[].at` 用 `motions/metric-build.md` 构建各条目，仅以 `--c-focus` 突出当前主角，基线保留中性可读。
3. `conclusion.at` 在空白区放大单一核心差值并用细线锚回原数据；来源与日期最后落稳。

## 应避免

- 缺来源或比较范围时不得冒充证据；严禁截断零点或改比例尺夸大优势；不要隐藏对照基线。
