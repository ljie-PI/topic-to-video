# Component：code-terminal（代码 / 终端 / 文件树）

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
    - 圆角 `12–14px`、内边距 `24–32px`、行高 `1.5`、`24–26px` 等宽字，单屏控制在 `6–12` 行（可选复古 CRT 外框或桌面窗口外框，底部附 `20–22px` 单行状态条如 `online`）。容器 `motions/rise-fade.md` 入场后按旁白逐行 `motions/type-on.md`（每行 `0.15–0.4s`，不超过 `0.5s`），关键行用左侧 `4px --c-focus` 色条或 `--c-focus-tint` 底纹高亮（其余行 `motions/dim-highlight.md` 退暗），执行结果在行尾 `motions/pop-badge.md` 挂 `✓ / ✗`，必要时可局部 `scale 1.0→1.15` 停留 `1.5s` 后复原。
  - **竖屏**
    - 面板占内容区全宽（约 `940px`），等宽字降到 `20–22px`、行高保持 `1.5`，单屏控制在 `5–8` 行并优先摘取短行；外框只留顶栏圆点 + 文件名，底部状态条压成 `16–18px` 单行或省略；关键行高亮改用整行 `--c-focus-tint` 底纹（左侧 `4px` 色条在窄屏易被裁切），行尾 `✓ / ✗` 徽标保持；长行按容器宽度硬截断或折到下一行并保持缩进，禁横向滚动。
- **通用摆法（兜底）**
  - **横屏**
    - 单个宽面板 + 短解释（代码左侧或右侧放一句说明）。
    - diff 对比用左右或上下双面板。
    - 动效与配色：面板 `motions/rise-fade.md` 入场，关键行 `motions/type-on.md` 逐行输出并用 `motions/dim-highlight.md` 退暗其余行。浅面板用 `--c-surface` 底 + `--c-border` 边，需要终端感时用 `--c-chrome` 底配 `--c-chrome-ink` / `--c-chrome-muted`，关键行用 `--c-focus-tint` 底纹。
  - **竖屏**
    - 单个可读面板 + 上下解释；长行截断 / 摘取。
    - 终端输出高亮关键行，其余省略号带过。
    - 动效与配色（竖屏）：竖屏面板占内容区全宽：关键行仍用 `motions/type-on.md` 逐行输出并用 `motions/dim-highlight.md` 退暗其余行；关键行高亮改用整行 `--c-focus-tint` 底纹（左侧色条在窄屏易被裁切），长行按容器宽度截断或折行并保持缩进，禁横向滚动。浅面板 `--c-surface` 底 + `--c-border` 边、终端感 `--c-chrome` 底配 `--c-chrome-ink` / `--c-chrome-muted` 不变。

## 动效候选与应避免

候选：discrete typing（逐字输入）、line-by-line reveal、execution state（运行状态变化）；cursor tracking、keyword highlight、camera focus；文件树用 branch expansion（分支展开）、selection path。

避免：完整文件 / 日志一次出现；打字机动画慢到影响可读性。

## 用色

- 通用：代码 / 终端面板默认用 `--c-surface` 浅底加 2px 边；需要终端感时用 `--c-chrome` 深底，此时正文用 `--c-chrome-ink`、次要文字用 `--c-chrome-muted`，成功 / 失败只用 ✓ / ✗ 前缀，不把语义色压在深底上；命令、路径、版本号用 `--font-mono`；浅面板上的错误输出用 `--c-danger`。
- 各主题只写和通用写法不同的地方：

| 主题 | 代码 / 终端用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | 浅面板上，成功输出用 `--c-positive`，提示用 `--c-info`。 |
| producthunt | 无特殊覆盖。 |

## 已有实现

尚无。
