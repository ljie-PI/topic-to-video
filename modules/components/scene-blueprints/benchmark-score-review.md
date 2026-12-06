# Scene Blueprint：benchmark-score-review（单项评分回顾）

把刚结束的同一演示框缩停到左侧作证据，右侧滑出单项得分与实时排名榜（源自 `QW S04/S07/S10`）。本蓝图是纯文本场景编排参考。

## 适用场景和触发信号

- 适用场景：单个实机演示刚结束，马上进入点评打分与当前名次定位，且需要保留刚看的演示框在左侧作证。
- 触发信号：旁白从画面演示转入「这项我给 X 分」「综合来看排在第几名」，常直接承接 `transitions/demo-review-dock`。
- 不适用：不涉及打分排名的普通案例总结，直接切下一场景或用 `explainer-compare-slide`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `main`（左 ~2/3） | 上一段演示框原样缩停（保留最终帧/慢放证据） | `components/media/media-first.md`（方案 C）+ `transitions/demo-review-dock/` |
| `side`（右 ~1/3） | 纸卡式单项总分 + 可滚动排名榜（当前主角唯一高亮） | `components/info/leaderboard.md`（方案 C） |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `scoreAt` | 是 | 演示框缩停左侧 + 右侧评分卡显露总分的时刻 |
| `rankAt` | 否 | 榜单开始平滑滚到当前主角行并停稳的时刻 |

## 时间演进

1. `scoreAt`：借 `transitions/demo-review-dock/` 在 `0.5–0.8s` 内缩停原演示框并滑出右板，总分先现。
2. `rankAt`：若主角行不在视口，经 `motions/tracked-scroll.md`（`0.8–1.5s`）滚动定位并停稳；主角行以 `--c-focus-tint` + 左侧 `2px --c-focus` 高亮。
3. 停留可读后整体收起进入下一章节。

## 应避免

- 严禁重新加载另一张无关截图替换原演示；缺少评分数据时只做视觉回顾，绝不编造分数。
