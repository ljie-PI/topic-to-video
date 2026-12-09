# Component：list-grid（列表 / 功能网格 / 指标条）

并列的功能点、卖点、限制、takeaways，以及多个轻量指标（数据块 / 指标条）。

## 适用场景和触发信号

- 旁白有多个并列点、功能点、限制或 takeaway，每项只有 item + 一行 detail → 列表。
- 每项有独立标题 + benefit + proof → 功能网格。
- 旁白包含多个数字、比例、增长、成本、时长、性能分数 → 数据块 / 指标条；单个冲击性数字用 `components/info/big-number.md`。

## 区域尺寸建议

- 每项保持短 label + 一行 detail；卡片 / 条目宽度建议不小于内容区宽度的 1/4（2 列时）或 1/5（grid）。
- 条目数：横屏 list / grid 通常 2–4 项；竖屏纵向卡片或最多 2 列；更多条目建议轮换或拆 scene。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **卡片网格与编号墙**
  - **横屏**
    - `2–5` 列（4 列时单卡 `300–420px × 140–220px`，间距 `20–32px`，最多 5 行）；编号墙变体（如 `v2` 28 个领域）每格 `64–96px` 方块放两位数编号（间距 `8–12px`，总宽 `800–1200px`）。整网 `motions/rise-fade.md` + `motions/stagger-reveal.md`（`0.03–0.05s`）入场；讲到某格高亮（`motions/dim-highlight.md`），合并为一时用 `motions/draw-connector.md` 汇聚到中心块；严禁为了塞格缩字号。
  - **竖屏**
    - `2–5` 列收成 `2` 列（单卡宽 `440–460px`、高 `140–200px`，间距 `20–24px`，最多 `5` 行）；编号墙变体改 `4–6` 列小方块（每格 `56–72px`，间距 `8–12px`）；整网入场与讲到某格高亮的节奏不变，仍严禁为塞格缩字号。
- **同类项逐个点亮焦点循环**
  - **横屏**
    - `2–4` 列（`320–420px × 180–260px`，`3–6` 项），先**整组灰阶入场**让观众看到全貌，再按旁白唯一点亮当前项（`--c-focus-tint` 底 + `2px --c-focus` 描边，`~0.8s`），讲完的项退回「已讲过」（`--c-ink2`），子元素（进度条/对勾）在所属项亮起后出现，只变状态不位移，全讲完可选按 `0.1s` 错峰齐亮收束。
  - **竖屏**
    - `2–4` 列改单列 `3–4` 项（每项占内容区全宽、高 `200–280px`）或 `2` 列 × `2–3` 行；整组灰阶入场、唯一点亮当前项（`--c-focus-tint` 底 + `2px --c-focus` 描边）、讲完退回 `--c-ink2` 的状态机不变；子元素在所属项亮起后出现，只变状态不位移。
- **API 价格三栏锁组**
  - **横屏**
    - 顶部一行标明计费单位与地区/币种，下方 `2–4` 个等宽列（线性图标 + 项名 + 大号价格），底部共一条细基线；按旁白逐列落稳；切换地区/币种时**严格保留列位置**仅短交叉替换数值与币种标，禁用柱长暗示不同币种可比。
  - **竖屏**
    - `2–4` 个等宽列改为纵向 `2–4` 行（每行：线性图标 + 项名 + 大号价格 + 可用性说明，行高 `96–128px`），顶部计费单位与地区 / 币种行保留；底部共用的细基线改为每行下方的 `1px` 分隔线；切换地区 / 币种时仍严格保留行位置，只短交叉替换数值与币种标。
- **通用摆法（兜底）**
  - **横屏**
    - list：横向 rail 或 2 列短行。
    - feature grid：2×2 或 1×4 网格。
    - 指标条：横向一排 2–4 个 compact 卡片。
    - 动效与配色：整组 `motions/rise-fade.md` + `motions/stagger-reveal.md`（`0.03–0.05s`）入场，讲到某项用 `motions/dim-highlight.md`。item label 用 `--c-ink` / `--c-ink2`，当前项用 `--c-focus-tint` 底 + `2px --c-focus` 描边。
  - **竖屏**
    - 纵向卡片或最多 2 列；过密时轮换次要条目到后续时间点。
    - 指标 / 数据块最多 2 列；不靠缩字号塞指标。
    - 动效与配色（竖屏）：竖屏把 2–4 张指标卡收成 2 列或纵向堆叠，整组仍用 `motions/rise-fade.md` + `motions/stagger-reveal.md` 入场（错峰可略拉长让两行依次落位），讲到某项仍用 `motions/dim-highlight.md` 且只变状态不位移。item label `--c-ink` / `--c-ink2`、当前项 `--c-focus-tint` 底 + `2px --c-focus` 描边不变。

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

## 已有实现

尚无。
