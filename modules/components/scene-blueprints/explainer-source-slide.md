# Scene Blueprint：explainer-source-slide（讲义片尾来源页）

全片最后一页：清晰交代文章、开源仓库、官网与作者出处（源自 `v1–v5` 片尾实测）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：全片结尾 4–8 s，需要集中交代论文、官方博客、开源仓库、参考链接与作者信息。
- 触发信号：旁白收束全文、引导观众延伸阅读或列出资料来源。
- 不适用：若片尾同时还要交代 API 定价、开放状态与限制条件，改用 `release-pricing-summary`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `ground` | 主主题底色 | 任意 `designs/<主题>` |
| `header` | 可选：末尾章节标签（`v1` 保留，`v4/v5` 省略） | `components/chrome/section-heading.md`（方案 A） |
| `main` | 居中来源卡（或左官网截图窗口 + 右侧来源白卡） | `components/chrome/source-credits.md`（方案 A）、可选 `components/media/media-first.md`（方案 B） |
| `caption-bar` | 复述出处的单行字幕 | `widgets/caption-bar/` |

## 实测结构与几何（1920×1080）

- 居中大卡宽 `1200–1600px`、高 `470–710px`（垂直中心 `y 440–560`，避开底部字幕）；双栏版左官网截图 `1070px` + 右白卡 `540×620px`。
- 圆角 `16–20px`、内边距 `32–40px`，机构名 + 原文标题 + 「作者 · 机构」+ 链接/仓库 chip 一应俱全。

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `cardAt` | 是 | 来源卡入场时刻 |
| `linkAt` | 否 | 链接 chip 或 logo 弹出时刻 |

## 时间演进

1. 卡片 `motions/rise-fade.md`（`0.4s`）→ logo 与出处说明先现，标题与作者 `motions/stagger-reveal.md`（`0.2s`）紧随 → 链接 chip `motions/pop-badge.md`。
2. 静止停留 `2–4s` 至全片结束，不做退场动画。

## 应避免

- 来源页不讲新观点、不放图表；不省略机构与作者；不用「详见评论区」替代具体出处。
