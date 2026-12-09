# Component：leaderboard（榜单）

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
    - 先展示完整表格/散点/折线坐标与基线范围，再用 `--c-focus` 突出当前主角所在行/列/折线，其他对照保留中性可读；最后将核心差值、名次或倍率放大至空白区并用细线锚回原数据，避免只截“第一名”隐藏基线或跨尺度夸大。表较密时可用 `motions/tracked-scroll.md` 平移视口定位主角行，不缩成不可读整页。
  - **竖屏**
    - 完整表格改为纵向慢滚窗口：固定表头 + 每次露出焦点行上下各 `1–2` 行，用 `motions/tracked-scroll.md` 纵向平移定位主角行；核心差值 / 名次 / 倍率放大区放表格上方通栏并用细线锚回原行；仍不缩成不可读整页，也不只截第一名。
- **杂志式单任务评分纸卡与综合总榜**
  - **横屏**
    - `1px --c-border` 描边 `--c-card` 纸卡，顶部放短 `eyebrow` + 任务名 + `--c-focus` 大分数，下方用等宽数字列排名与横向数据条（主角行用 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线 + `--c-focus` 条，其余行用 `--c-ink2`）。若主角行初始在视口外，先用 `motions/tracked-scroll.md`（`0.8–1.5s`）平滑滚到该行并停稳，与顶部总分同框可读；综合总榜增加「焦点模型摘要区」与各分项小分，仍只保留唯一高亮行；缺数显空位，不凭条长编造或默认零分。
  - **竖屏**
    - 纸卡占内容区全宽，顶部 eyebrow + 任务名 + `--c-focus` 大分数；排名列与横向数据条改为纵向行（每行 rank + 名称 + 条，行高 `64–80px`），主角行仍用 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线；主角行初始在视口外时用 `motions/tracked-scroll.md` 纵向滚到该行并停稳，与顶部总分同框；综合总榜的焦点摘要区放榜单上方。
- **通用摆法（兜底）**
  - **横屏**
    - rank list + 右侧 detail rail：当前行高亮，详情栏显示该条目的更多信息或预览。
    - 也可以整榜平铺，讲到某一行时高亮这一行并刷新旁边的说明。
    - 条目多于一屏时按 Top N 截断或分页，不缩字号硬塞。
    - 动效与配色：逐行 `motions/stagger-reveal.md` 入场，当前行用 `motions/dim-highlight.md`，超出一屏时用 `motions/tracked-scroll.md` 定位。当前行用 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线，其余行用 `--c-ink2`。
  - **竖屏**
    - 纵向榜单：一次突出一个条目，其余收进分页 Top N。
    - 避免左右窄栏；当前条目放大 + 简短 metric，其余条目小字纵向排列。
    - 动效与配色（竖屏）：竖屏榜单改纵向慢滚：逐行 `motions/stagger-reveal.md` 入场后用 `motions/tracked-scroll.md` 纵向平移定位当前行并停稳，当前条目仍用 `motions/dim-highlight.md` 只变状态不位移，说明放榜单上方通栏。当前行 `--c-focus-tint` 底 + 左侧 `2px --c-focus` 线、其余行 `--c-ink2` 不变。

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

- `templates/github-trending/trending-overview.md`：GitHub Trending 榜单场景，紧凑榜单最多 5 行，讲到某个项目时该行高亮、README 面板同步切换。
