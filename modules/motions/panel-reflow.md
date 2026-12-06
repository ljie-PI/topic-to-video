# panel-reflow：同一媒体框重排停靠与副面板入场

## 适用场景（结合原视频）

- **何时选用**：章节小卡平滑扩展为全宽实机演示、全宽演示缩到左侧变身证据同时右侧滑入评分/结论卡、或总榜退场后多张历史演示缩排为回顾画廊。
- **原视频场景**：
  - `QW-S02→S03 / S03→S04 / S06→S07 / S09→S10 / S11→S12`：贯穿整支评测片的「章节卡扩框 ↔ 演示缩左+右评分停靠 ↔ 三卡回顾画廊」。
  - `GLM-S17–S18`、`MM-S12 / S21 / S34`：时间线/闭环向真实演示或焦点面板重排。

## 参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `fromRect` / `toRect` | 必填 | 同一对象的起止矩形坐标 |
| `duration` | `0.50–0.90 s`（默认 `0.70 s`） | 平滑布局重排 |
| `ease` | `power3.inOut` | 起止稳重 |
| `secondaryAt` | `at + 0.15 s`（主框移动约 20–30% 时） | 右侧副面板从 `8–16 px` 偏移淡入 |
| `keepAspect` | `true` | 媒体内容只等比缩放，不拉伸变形 |

## 组合与用法

- 视觉连续性铁律：起止位置必须是**同一个媒体对象**，不要把旧媒体淡出再重新淡入新媒体。
- 场景间的完整停靠与扩框可直接采用固化转场 `transitions/demo-review-dock/`、`transitions/chapter-card/`、`transitions/recap-gallery/`；场景内部局部面板变化则按本原语实现。
- 常被 `components/media/media-first.md`、`components/info/leaderboard.md`、`components/scene-blueprints/benchmark-demo-run.md`、`components/scene-blueprints/benchmark-score-review.md`、`components/scene-blueprints/benchmark-session-recap.md` 引用。

## 应避免

- 宽高比独立缩放导致网页、视频或人脸被压扁拉长。
- 全屏所有元素一起大面积移动导致视觉失去锚点。
