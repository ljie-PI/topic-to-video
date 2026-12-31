---
id: leaderboard
scope: block
status: verified
runtime: module
energy: [calm, moderate]
helpers: []
tags: [info, typography, solid, deterministic]
cases:
  - when: "旁白需要清晰呈现leaderboard结构化信息"
    task: "先立稳完整实心结构，再按旁白聚焦当前内容"
    avoid: "空白占位、细碎描边、同时点亮所有项目或缩小字号"
    requires: []
    aliases: [leaderboard]
    sources: []
summary: "主题驱动的 leaderboard 信息模块，实心无边框，离线确定性逐项揭示。"
---

# Effect V2：leaderboard（榜单）

排名类内容：Top N、周榜、产品榜、repo 榜。

## 适用场景和触发信号

- 旁白出现 Top N、排名、榜单、周榜、产品榜、repo 榜。
- 典型信息要素：rank、name、metric、why it matters。

## 区域尺寸建议

- 每行建议至少 72–92px 高，放得下 rank、名称、一句话描述和指标；行数按当前 scene 实际可用内容区域的高度倒推，放不下就减少行数或分页（各预设区域表见 `layouts/layouts.md`）。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **完整基准计分板 + 焦点差值放大**
  - **横屏**
    - 先展示完整表格/散点/折线坐标与基线范围，再用 `--c-focus` 突出当前主角所在行/列/折线，其他对照保留中性可读；最后将核心差值、名次或倍率放大至空白区并用细线锚回原数据，避免只截“第一名”隐藏基线或跨尺度夸大。表较密时可用 `effects/effects.md` 平移视口定位主角行，不缩成不可读整页。
  - **竖屏**
    - 完整表格改为纵向慢滚窗口：固定表头 + 每次露出焦点行上下各 `1–2` 行，用 `effects/effects.md` 纵向平移定位主角行；核心差值 / 名次 / 倍率放大区放表格上方通栏并用细线锚回原行；仍不缩成不可读整页，也不只截第一名。
- **杂志式单任务评分纸卡与综合总榜**
  - **横屏**
    - 实心主题底色 实心焦点底 `--c-card` 纸卡，顶部放短 `eyebrow` + 任务名 + `--c-focus` 大分数，下方用等宽数字列排名与横向数据条（主角行用 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线 + `--c-focus` 条，其余行用 `--c-ink2`）。若主角行初始在视口外，先用 `effects/effects.md`（`0.8–1.5s`）平滑滚到该行并停稳，与顶部总分同框可读；综合总榜增加「焦点模型摘要区」与各分项小分，仍只保留唯一高亮行；缺数明确标注“未报告”而非留空，不凭条长编造或默认零分。
  - **竖屏**
    - 纸卡占内容区全宽，顶部 eyebrow + 任务名 + `--c-focus` 大分数；排名列与横向数据条改为纵向行（每行 rank + 名称 + 条，行高 `64–80px`），主角行仍用 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线；主角行初始在视口外时用 `effects/effects.md` 纵向滚到该行并停稳，与顶部总分同框；综合总榜的焦点摘要区放榜单上方。
- **通用摆法（兜底）**
  - **横屏**
    - rank list + 右侧 detail rail：当前行高亮，详情栏显示该条目的更多信息或预览。
    - 也可以整榜平铺，讲到某一行时高亮这一行并刷新旁边的说明。
    - 条目多于一屏时按 Top N 截断或分页，不缩字号硬塞。
    - 动效与配色：逐行 `effects/effects.md` 入场，当前行用 `effects/effects.md`，超出一屏时用 `effects/effects.md` 定位。当前行用 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线，其余行用 `--c-ink2`。
  - **竖屏**
    - 纵向榜单：一次突出一个条目，其余收进分页 Top N。
    - 避免左右窄栏；当前条目放大 + 简短 metric，其余条目小字纵向排列。
    - 动效与配色（竖屏）：竖屏榜单改纵向慢滚：逐行 `effects/effects.md` 入场后用 `effects/effects.md` 纵向平移定位当前行并停稳，当前条目仍用 `effects/effects.md` 只变状态不位移，说明放榜单上方通栏。当前行 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线、其余行 `--c-ink2` 不变。

## 动效候选与应避免

候选：榜单逐行有序入场；active-row progression（讲到哪行哪行高亮）；count-up、rank swap（排名变化时的位置交换）。

避免：每行用相同的 fade 依次出现而没有主项变化；全部行一次性全亮。

## 用色

- 通用：主数字用 `--c-ink` / `--c-focus`；确认或风险数值才用 `--c-positive` / `--c-warning` / `--c-danger`；普通 label 用 `--c-ink2`（`--c-muted` 只用于 34px 以上的弱化数字）。
- 各主题只写和通用写法不同的地方：

| 主题 | 榜单用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | star / 增长数字用 `--c-positive`；排名和链接用 `--c-focus`；数字用等宽字。 |
| producthunt | upvote / 排名的形状（三角、药丸边）用 `--c-highlight`，数字用 `--c-ink`；当前项文字用 `--c-focus`；maker / 已认证指标用 `--c-positive-text`；注册 / 流量用 `--c-info`。 |

## 已有实现

- `effects/github-trending/github-trending.md`：GitHub Trending 榜单场景，紧凑榜单最多 5 行，讲到某个项目时该行高亮、README 面板同步切换。


## V2 运行契约与反空位原则

以上构图与场景建议均保留；V2 覆盖旧式线框方案：所有卡片、chip、强调区域都用实心底，禁止边框和预留空槽。首帧给出完整的中性结构和真实默认内容，旁白推进时仅当前项切换为强调态，已讲项返回可读中性色。缺失数据写“未报告”，不编造零分。

- 文件：`leaderboard.html` 是可注入 template，`leaderboard.mjs` 导出 `init(root, options)`。
- 参数：`duration` 为秒；`data.title`、`data.subtitle` 可替换标题与说明；`data.items` 为逐项字符串数组；默认演示完整基准榜单与差值胶囊；评分纸卡和 detail rail 可按以上配方编辑模板。不报告的数据明确标为未报告，不填零。
- 返回 `ready`、`seek(t)`、`destroy()`；每次 seek 都从绝对时间重建全部可见状态，支持倒放和任意跳转，不依赖网络、计时器或随机数。
- 使用 `--c-canvas`、`--c-card`、`--c-surface`、`--c-ink`、`--c-ink2`、`--c-focus`、`--font-sans`、`--font-mono`；没有主题时有离线 fallback。
- 横屏为 1920×1080，竖屏容器为 1080×1920；横向网格收为两列，内容超量应分页而非缩字。
- 风险必须是真实风险；普通对照的落后项保留中性灰，不涂红。默认数字、产品名称和文案均明确为示例，不冒充来源证据。
- 总体设计参考 `designs/designs.md`，布局参考 `layouts/layouts.md`，其他效果见 `effects/effects.md`。
