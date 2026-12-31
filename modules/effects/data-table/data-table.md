---
id: data-table
scope: block
status: verified
runtime: module
energy: [calm, moderate]
helpers: []
tags: [info, typography, solid, deterministic]
cases:
  - when: "旁白需要清晰呈现data-table结构化信息"
    task: "先立稳完整实心结构，再按旁白聚焦当前内容"
    avoid: "空白占位、细碎描边、同时点亮所有项目或缩小字号"
    requires: []
    aliases: [data-table]
    sources: []
summary: "主题驱动的 data-table 信息模块，实心无边框，离线确定性逐项揭示。"
---

# Effect V2：data-table（表格）

成本表、硬件表、benchmark 表、pricing 表等结构化多行多列内容。

## 适用场景和触发信号

- 旁白引用一张表格、pricing、benchmark table、hardware matrix、cost table。
- 典型信息要素：columns、rows、highlighted cells、summary。
- 素材本身是表格图片时，保留来源表格，配外置结论 callout（见 `effects/focus-callout/focus-callout.md`）。

## 区域尺寸建议

- small（≤3 行、≤3 列、单元格内容短）：紧凑表格直接放。
- medium（4–8 行或 4–5 列）：完整表格 + 高亮行 / 单元格 + 一句 summary。
- large（>8 行或 >5 列）：建议 summarize / 分页 / 拆 scene，只保留 primary rows / columns；只有旁白明确逐个讨论多个数值维度时才拆成多个 `chart` 单元。

## 横屏摆法

- 表格为主体，右侧或下方配 summary rail / highlights；讲到某一行时高亮。
- 列太多时优先删次要列，不缩字号。

## 竖屏摆法

- small 可放紧凑表格或 mini-table；medium 转行卡 / 分页；large 只保留 primary rows / columns，或分页维度，或拆 scene。
- 避免在窄列里硬塞多列表格。

## 动效候选与应避免

候选：行 / 列逐行 reveal、primary-row highlight、分页切换；配 shared-axis 状态变化、detail zoom。

避免：大表整体缩小后逐字淡入；为动画牺牲可读性。

## 用色

- 通用：focal series / 高亮单元格用 `--c-focus`；辅助文字用 `--c-ink2`（`--c-muted` 只用于 34px 以上的弱化数字）；语义内容表达真实数据语义（涨跌、风险用对应语义色）。
- 各主题只写和通用写法不同的地方：

| 主题 | 表格用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | 涨跌用 `--c-positive` / `--c-danger`；高亮单元格用 `--c-focus-tint` 底。 |
| producthunt | 高亮单元格用 `--c-focus-tint` 底；upvote 列的数字用 `--c-ink`，前面的三角用 `--c-highlight`。 |

## 已有实现

本目录同名 HTML / MJS 已实现，可离线预览。


## V2 运行契约与反空位原则

以上构图与场景建议均保留；V2 覆盖旧式线框方案：所有卡片、chip、强调区域都用实心底，禁止边框和预留空槽。首帧给出完整的中性结构和真实默认内容，旁白推进时仅当前项切换为强调态，已讲项返回可读中性色。缺失数据写“未报告”，不编造零分。

- 文件：`data-table.html` 是可注入 template，`data-table.mjs` 导出 `init(root, options)`。
- 参数：`duration` 为秒；`data.title`、`data.subtitle` 可替换标题与说明；`data.items` 为逐项字符串数组；`data.rows` 为二维单元格数组；`params.focus: cell` 与 `params.column` 选择单元格焦点（默认整行）。其他构图按以上横竖屏配方编辑模板。
- 返回 `ready`、`seek(t)`、`destroy()`；每次 seek 都从绝对时间重建全部可见状态，支持倒放和任意跳转，不依赖网络、计时器或随机数。
- 使用 `--c-canvas`、`--c-card`、`--c-surface`、`--c-ink`、`--c-ink2`、`--c-focus`、`--font-sans`、`--font-mono`；没有主题时有离线 fallback。
- 横屏为 1920×1080，竖屏容器为 1080×1920；横向网格收为两列，内容超量应分页而非缩字。
- 风险必须是真实风险；普通对照的落后项保留中性灰，不涂红。默认数字、产品名称和文案均明确为示例，不冒充来源证据。
- 总体设计参考 `designs/designs.md`，布局参考 `layouts/layouts.md`，其他效果见 `effects/effects.md`。
