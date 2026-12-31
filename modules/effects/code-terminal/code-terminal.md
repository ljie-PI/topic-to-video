---
id: code-terminal
scope: block
status: verified
runtime: module
energy: [calm, moderate]
helpers: []
tags: [info, typography, solid, deterministic]
cases:
  - when: "旁白需要清晰呈现code-terminal结构化信息"
    task: "先立稳完整实心结构，再按旁白聚焦当前内容"
    avoid: "空白占位、细碎描边、同时点亮所有项目或缩小字号"
    requires: []
    aliases: [code-terminal]
    sources: []
summary: "主题驱动的 code-terminal 信息模块，实心无边框，离线确定性逐项揭示。"
---

# Effect V2：code-terminal（代码 / 终端 / 文件树）

代码片段、安装命令、运行日志、repo 目录结构。

## 适用场景和触发信号

- 旁白出现命令、安装、运行、日志、输出、终端、CLI → 终端块。
- 旁白出现代码、函数、API、配置、diff、片段、参数 → 代码块。
- 旁白出现目录、文件、路径、package、模块文件组织 → 文件树。

## 区域尺寸建议

- 优先用有明确边界的 HTML IDE / terminal 大面板做容器（顶栏圆点 + 文件名标签、可选行号列、面板占主内容区宽 `70%+` 并设 `overflow: hidden`），代码 / 终端用 `20–24px` 等宽细体（`--font-mono`，`weight 400–500`，标 `data-text-role="ui"`）；行长按容器宽度截断或摘取，**严禁在窄卡片或裸 SVG `<text>` 中堆长代码行**。
- 只显示关键行：完整文件或长日志摘取与旁白相关的部分。
- 文件树只展开与旁白相关的分支，层级深时折叠。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **代码 / 终端逐行演绎**
  - **横屏**
    - 圆角 `12–14px`、内边距 `24–32px`、行高 `1.5`、`24–26px` 等宽字，单屏控制在 `6–12` 行（可选复古 CRT 外框或桌面窗口外框，底部附 `20–22px` 单行状态条如 `online`）。容器 `effects/effects.md` 入场后按旁白逐行 `effects/effects.md`（每行 `0.15–0.4s`，不超过 `0.5s`），关键行用左侧 `4px --c-focus` 色条或 `--c-focus-tint` 底纹高亮（其余行 `effects/effects.md` 退暗），执行结果在行尾 `effects/effects.md` 挂 `✓ / ✗`，必要时可局部 `scale 1.0→1.15` 停留 `1.5s` 后复原。
  - **竖屏**
    - 面板占内容区全宽（约 `940px`），等宽字降到 `20–22px`、行高保持 `1.5`，单屏控制在 `5–8` 行并优先摘取短行；外框只留顶栏圆点 + 文件名，底部状态条压成 `16–18px` 单行或省略；关键行高亮改用整行 `--c-focus-tint` 底纹（左侧 `4px` 色条在窄屏易被裁切），行尾 `✓ / ✗` 徽标保持；长行按容器宽度硬截断或折到下一行并保持缩进，禁横向滚动。
- **通用摆法（兜底）**
  - **横屏**
    - 单个宽面板 + 短解释（代码左侧或右侧放一句说明）。
    - diff 对比用左右或上下双面板。
    - 动效与配色：面板 `effects/effects.md` 入场，关键行 `effects/effects.md` 逐行输出并用 `effects/effects.md` 退暗其余行。浅面板用 `--c-surface` 底 + 实心主题底色 边，需要终端感时用 `--c-chrome` 底配 `--c-chrome-ink` / `--c-chrome-muted`，关键行用 `--c-focus-tint` 底纹。
  - **竖屏**
    - 单个可读面板 + 上下解释；长行截断 / 摘取。
    - 终端输出高亮关键行，其余省略号带过。
    - 动效与配色（竖屏）：竖屏面板占内容区全宽：关键行仍用 `effects/effects.md` 逐行输出并用 `effects/effects.md` 退暗其余行；关键行高亮改用整行 `--c-focus-tint` 底纹（左侧色条在窄屏易被裁切），长行按容器宽度截断或折行并保持缩进，禁横向滚动。浅面板 `--c-surface` 底 + 实心主题底色 边、终端感 `--c-chrome` 底配 `--c-chrome-ink` / `--c-chrome-muted` 不变。

## 动效候选与应避免

候选：discrete typing（逐字输入）、line-by-line reveal、execution state（运行状态变化）；cursor tracking、keyword highlight、camera focus；文件树用 branch expansion（分支展开）、selection path。

避免：完整文件 / 日志一次出现；打字机动画慢到影响可读性。

## 用色

- 通用：代码 / 终端面板默认用 `--c-surface` 浅底无边框；需要终端感时用 `--c-chrome` 深底，此时正文用 `--c-chrome-ink`、次要文字用 `--c-chrome-muted`，成功 / 失败只用 ✓ / ✗ 前缀，不把语义色压在深底上；命令、路径、版本号用 `--font-mono`；浅面板上的错误输出用 `--c-danger`。
- 各主题只写和通用写法不同的地方：

| 主题 | 代码 / 终端用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | 浅面板上，成功输出用 `--c-positive`，提示用 `--c-info`。 |
| producthunt | 无特殊覆盖。 |

## 已有实现

本目录同名 HTML / MJS 已实现，可离线预览。


## V2 运行契约与反空位原则

以上构图与场景建议均保留；V2 覆盖旧式线框方案：所有卡片、chip、强调区域都用实心底，禁止边框和预留空槽。首帧给出完整的中性结构和真实默认内容，旁白推进时仅当前项切换为强调态，已讲项返回可读中性色。缺失数据写“未报告”，不编造零分。

- 文件：`code-terminal.html` 是可注入 template，`code-terminal.mjs` 导出 `init(root, options)`。
- 参数：`duration` 为秒；`data.title`、`data.subtitle` 可替换标题与说明；`data.items` 为逐项字符串数组；默认是深色终端；`params.mode: code` 为代码片段，`params.mode: tree` 为目录树。三种形态共享确定性逐行揭示和单行实心焦点，无无限闪烁光标。
- 返回 `ready`、`seek(t)`、`destroy()`；每次 seek 都从绝对时间重建全部可见状态，支持倒放和任意跳转，不依赖网络、计时器或随机数。
- 使用 `--c-canvas`、`--c-card`、`--c-surface`、`--c-ink`、`--c-ink2`、`--c-focus`、`--font-sans`、`--font-mono`；没有主题时有离线 fallback。
- 横屏为 1920×1080，竖屏容器为 1080×1920；横向网格收为两列，内容超量应分页而非缩字。
- 风险必须是真实风险；普通对照的落后项保留中性灰，不涂红。默认数字、产品名称和文案均明确为示例，不冒充来源证据。
- 总体设计参考 `designs/designs.md`，布局参考 `layouts/layouts.md`，其他效果见 `effects/effects.md`。
