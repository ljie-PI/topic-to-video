# metric-build：多维指标与图表同步构建

## 适用场景（结合原视频）

- **何时选用**：评测分数、吞吐折线/面积、闲时/高峰双仪表、共享零点对照条等需要「数字读数 + 几何图形 + 指针/面积」严格同步到达的证据型画面。
- **原视频场景**：
  - `GLM-S14 / S15 / S16`：基准表提升大数、输出长度 `-10%～-14%` 横条、闲时/高峰双仪表指针与弧长同步到位。
  - `MM-S04–S12 / S15 / S18 / S26 / S28 / S33`：昇腾 vs GB300 吞吐点、OSWorld 面积阶梯、DesignArena 差值、Frontier Finance 横条与高程误差曲线。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `fromValue` / `toValue` | `0` / 必填 | 真实目标数值 |
| `at` | 必填 | 开始局部秒（对齐旁白） |
| `duration` | `0.6–1.4 s`（默认 `0.9 s`） | 折线/多阶面积可略长 |
| `ease` | `power2.out`（连续曲线用 `none`） | 数值与几何共用同一 eased 进度 `p` |
| `displayValue` | 可选 | 最终格式化字符串 |
| `tabularNums` | 必填（CSS `font-variant-numeric: tabular-nums`） | 锁定等宽数字与小数/千分位格式，防止构建过程中字符横向抖动 |

## 时间规格与用法

- 统一驱动：`current = from + (to - from) * eased(p)`，数字、柱长、裁切面积、仪表弧长与指针角度全部读取同一个 `current`，绝不脱节。
- 到达终点后切为精确 `displayValue` 并至少停稳 `0.5 s`；多系列按讲解顺序依次构建，不一次性全亮。
- 常被 `components/info/big-number.md`、`components/info/leaderboard.md`、`components/info/chart/chart.md`、`components/info/comparison-matrix.md`、`components/media/detail-callout/detail-callout.md` 引用。

## 应避免

- 数字与图形使用不同缓动或不同起止时间。
- 柱条或指针超调回弹伪造更高的数值峰值。
