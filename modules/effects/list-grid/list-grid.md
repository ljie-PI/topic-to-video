---
id: list-grid
scope: block
status: verified
runtime: module
energy: [calm, moderate]
helpers: []
tags: [info, typography, solid, deterministic]
cases:
  - when: "旁白需要清晰呈现list-grid结构化信息"
    task: "先立稳完整实心结构，再按旁白聚焦当前内容"
    avoid: "空白占位、细碎描边、同时点亮所有项目或缩小字号"
    requires: []
    aliases: [list-grid]
    sources: []
summary: "主题驱动的 list-grid 信息模块，实心无边框，离线确定性逐项揭示。"
---

# Effect V2：list-grid（列表 / 功能网格 / 指标条）

并列的功能点、卖点、限制、takeaways，以及多个轻量指标（数据块 / 指标条）。

## 适用场景和触发信号

- 旁白有多个并列点、功能点、限制或 takeaway，每项只有 item + 一行 detail → 列表。
- 每项有独立标题 + benefit + proof → 功能网格。
- 旁白包含多个数字、比例、增长、成本、时长、性能分数 → 数据块 / 指标条；单个冲击性数字用 `effects/hero-counter-burst/hero-counter-burst.md`。

## 区域尺寸建议

- 每项保持短 label + 一行 detail；卡片 / 条目宽度建议不小于内容区宽度的 1/4（2 列时）或 1/5（grid）。
- 条目数：横屏 list / grid 通常 2–4 项；竖屏纵向卡片或最多 2 列；更多条目建议轮换或拆 scene。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **卡片网格与编号墙**
  - **横屏**
    - `2–5` 列（4 列时单卡 `300–420px × 140–220px`，间距 `20–32px`，最多 5 行）；编号墙变体（如 `v2` 28 个领域）每格 `64–96px` 方块放两位数编号（间距 `8–12px`，总宽 `800–1200px`）。整网 `effects/effects.md` + `effects/effects.md`（`0.03–0.05s`）入场；讲到某格高亮（`effects/effects.md`），合并为一时用 `effects/effects.md` 汇聚到中心块；严禁为了塞格缩字号。
  - **竖屏**
    - `2–5` 列收成 `2` 列（单卡宽 `440–460px`、高 `140–200px`，间距 `20–24px`，最多 `5` 行）；编号墙变体改 `4–6` 列小方块（每格 `56–72px`，间距 `8–12px`）；整网入场与讲到某格高亮的节奏不变，仍严禁为塞格缩字号。
- **同类项逐个点亮焦点循环**
  - **横屏**
    - `2–4` 列（`320–420px × 180–260px`，`3–6` 项），先**整组灰阶入场**让观众看到全貌，再按旁白唯一点亮当前项（`--c-focus-tint` 底 + `2px --c-focus实心主题底色~0.8s`），讲完的项退回「已讲过」（`--c-ink2`），子元素（进度条/对勾）在所属项亮起后出现，只变状态不位移，全讲完可选按 `0.1s` 错峰齐亮收束。
  - **竖屏**
    - `2–4` 列改单列 `3–4` 项（每项占内容区全宽、高 `200–280px`）或 `2` 列 × `2–3` 行；整组灰阶入场、唯一点亮当前项（`--c-focus-tint` 底 + `2px --c-focus实心主题底色--c-ink2` 的状态机不变；子元素在所属项亮起后出现，只变状态不位移。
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
    - 动效与配色：整组 `effects/effects.md` + `effects/effects.md`（`0.03–0.05s`）入场，讲到某项用 `effects/effects.md`。item label 用 `--c-ink` / `--c-ink2`，当前项用 `--c-focus-tint` 底 + `2px --c-focus实心主题底色effects/effects.md` + `effects/effects.md` 入场（错峰可略拉长让两行依次落位），讲到某项仍用 `effects/effects.md` 且只变状态不位移。item label `--c-ink` / `--c-ink2`、当前项 `--c-focus-tint` 底 + `2px --c-focus实心主题底色--c-ink` / `--c-ink2`；bullet / index 只在有语义时用 `--c-focus` 或状态色。data_block / metric_strip 里的数值指标用色同 leaderboard 的数值行（各主题一行表见 `effects/leaderboard/leaderboard.md`）。
- 各主题只写和通用写法不同的地方：

| 主题 | 列表 / 指标用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | bullet / 图标按语义用 `--c-focus` / `--c-positive` / `--c-warning` / `--c-danger`；说明文字用 `--c-ink2`。 |
| producthunt | 承载信息的功能图标按语义用 `--c-focus` / `--c-info` / `--c-positive`；说明文字用 `--c-ink2`。 |

## 已有实现

本目录同名 HTML / MJS 已实现，可离线预览。


## V2 运行契约与反空位原则

以上构图与场景建议均保留；V2 覆盖旧式线框方案：所有卡片、chip、强调区域都用实心底，禁止边框和预留空槽。首帧给出完整的中性结构和真实默认内容，旁白推进时仅当前项切换为强调态，已讲项返回可读中性色。缺失数据写“未报告”，不编造零分。

- 文件：`list-grid.html` 是可注入 template，`list-grid.mjs` 导出 `init(root, options)`。
- 参数：`duration` 为秒；`data.title`、`data.subtitle` 可替换标题与说明；`data.items` 为逐项字符串数组；默认是六项功能网格；`params.mode: wall` 为 24 格编号墙，`params.mode: pricing` 为固定顺序的 API 价格三栏。价格示例明确标注 USD / 1M tokens / US，不用条长暗示跨币种可比。
- 返回 `ready`、`seek(t)`、`destroy()`；每次 seek 都从绝对时间重建全部可见状态，支持倒放和任意跳转，不依赖网络、计时器或随机数。
- 使用 `--c-canvas`、`--c-card`、`--c-surface`、`--c-ink`、`--c-ink2`、`--c-focus`、`--font-sans`、`--font-mono`；没有主题时有离线 fallback。
- 横屏为 1920×1080，竖屏容器为 1080×1920；横向网格收为两列，内容超量应分页而非缩字。
- 风险必须是真实风险；普通对照的落后项保留中性灰，不涂红。默认数字、产品名称和文案均明确为示例，不冒充来源证据。
- 总体设计参考 `designs/designs.md`，布局参考 `layouts/layouts.md`，其他效果见 `effects/effects.md`。
