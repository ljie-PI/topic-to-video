# Component：list-grid（列表 / 功能网格 / 指标条）

并列的功能点、卖点、限制、takeaways，以及多个轻量指标（数据块 / 指标条）。本文件是建议，不是规则。

## 适用场景和触发信号

- 旁白有多个并列点、功能点、限制或 takeaway，每项只有 item + 一行 detail → 列表。
- 每项有独立标题 + benefit + proof → 功能网格。
- 旁白包含多个数字、比例、增长、成本、时长、性能分数 → 数据块 / 指标条；单个冲击性数字用 `components/info/big-number.md`。

## 区域尺寸建议

- 每项保持短 label + 一行 detail；卡片 / 条目宽度建议不小于内容区宽度的 1/4（2 列时）或 1/5（grid）。
- 条目数：横屏 list / grid 通常 2–4 项；竖屏纵向卡片或最多 2 列；更多条目建议轮换或拆 scene。

## 横屏摆法

- list：横向 rail 或 2 列短行。
- feature grid：2×2 或 1×4 网格。
- 指标条：横向一排 2–4 个 compact 卡片。

## 竖屏摆法

- 纵向卡片或最多 2 列；过密时轮换次要条目到后续时间点。
- 指标 / 数据块最多 2 列；不靠缩字号塞指标。

## 动效候选与应避免

候选：waterfall / grid assemble、ordered reveal（按旁白顺序逐条出现）、focus cycle、nudge curve、item status change；指标条用 staggered metric reveal、stat bars / fills。

避免：所有条目在 scene 开头一次全亮；把数据只做成普通文字 fade-in。

## 用色

- 通用：item label 用 `--c-ink` / `--c-ink2`；bullet / index 只在有语义时用 `--c-focus` 或状态色。data_block / metric_strip 里的数值指标用色同 leaderboard 的数值行（各主题一行表见 `info/leaderboard.md`）。
- 各主题只写和通用写法不同的地方：

| 主题 | 列表 / 指标用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | bullet / 图标按语义用 `--c-focus` / `--c-positive` / `--c-warning` / `--c-danger`；说明文字用 `--c-ink2`。 |
| producthunt | 承载信息的功能图标按语义用 `--c-focus` / `--c-info` / `--c-positive`；说明文字用 `--c-ink2`。 |

## 扩展方案（源自讲义与发布实践）

- **方案 B：卡片网格与编号墙（源自 `v1/v2/v4` `card-grid`）**：`2–5` 列（4 列时单卡 `300–420px × 140–220px`，间距 `20–32px`，最多 5 行）；编号墙变体（如 `v2` 28 个领域）每格 `64–96px` 方块放两位数编号（间距 `8–12px`，总宽 `800–1200px`）。整网 `motions/rise-fade.md` + `motions/stagger-reveal.md`（`0.03–0.05s`）入场；讲到某格高亮（`motions/dim-highlight.md`），合并为一时用 `motions/draw-connector.md` 汇聚到中心块；严禁为了塞格缩字号。
- **方案 C：同类项逐个点亮焦点循环（源自 `v1/v2/v4` `focus-cycle`）**：`2–4` 列（`320–420px × 180–260px`，`3–6` 项），先**整组灰阶入场**让观众看到全貌，再按旁白唯一点亮当前项（`--c-focus-tint` 底 + `2px --c-focus` 描边，`~0.8s`），讲完的项退回「已讲过」（`--c-ink2`），子元素（进度条/对勾）在所属项亮起后出现，只变状态不位移，全讲完可选按 `0.1s` 错峰齐亮收束。
- **方案 D：API 价格三栏锁组（源自 `MM S36` `pricing-lockup`）**：顶部一行标明计费单位与地区/币种，下方 `2–4` 个等宽列（线性图标 + 项名 + 大号价格），底部共一条细基线；按旁白逐列落稳；切换地区/币种时**严格保留列位置**仅短交叉替换数值与币种标，禁用柱长暗示不同币种可比。

## 已有实现

尚无。
