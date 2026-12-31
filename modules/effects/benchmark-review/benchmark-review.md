---
id: benchmark-review
family: effects
runtime: document
status: ready
energy: medium
tags: [benchmark-review]
summary: "benchmark-review 场景与使用说明"
scope: pack
---

# Benchmark Review

连续实测、章节切换、分数回顾与会话总览整包。单点数字不需要整包。

# Scene Blueprint：benchmark-score-review（单项评分回顾）

把刚结束的同一演示框缩停到左侧作证据，右侧滑出单项得分与实时排名榜。

## 适用场景和触发信号

- 适用场景：单个实机演示刚结束，马上进入点评打分与当前名次定位，且需要保留刚看的演示框在左侧作证。
- 触发信号：旁白从画面演示转入「这项我给 X 分」「综合来看排在第几名」，常直接承接 `effects/benchmark-review`。
- 不适用：不涉及打分排名的普通案例总结，直接切下一场景或用 `explainer-compare-slide`。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `main`（左 ~2/3） | 上一段演示框原样缩停（保留最终帧/慢放证据） | `effects/effects.md`（纸面浏览器框 + 实机演示停靠回顾）+ `effects/benchmark-review/` |
| `side`（右 ~1/3） | 纸卡式单项总分 + 可滚动排名榜（当前主角唯一高亮） | `effects/effects.md`（杂志式单任务评分纸卡与综合总榜） |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `scoreAt` | 是 | 演示框缩停左侧 + 右侧评分卡显露总分的时刻 |
| `rankAt` | 否 | 榜单开始平滑滚到当前主角行并停稳的时刻 |

## 时间演进

1. `scoreAt`：借 `effects/benchmark-review/` 在 `0.5–0.8s` 内缩停原演示框并滑出右板，总分先现。
2. `rankAt`：若主角行不在视口，经 `effects/tracked-scroll/tracked-scroll.md`（`0.8–1.5s`）滚动定位并停稳；主角行以 `--c-focus-tint` + 左侧 `2px --c-focus` 高亮。
3. 停留可读后整体收起进入下一章节。

## 应避免

- 严禁重新加载另一张无关截图替换原演示；缺少评分数据时只做视觉回顾，绝不编造分数。

# Scene Blueprint：benchmark-session-recap（章节回顾画廊）

在总榜之后，把各章节代表性媒体等比缩成 2–4 个等宽缩略框横向排开，配章节号与短标题静态收尾。

## 适用场景和触发信号

- 适用场景：总榜之后的片尾静谧收束，把本集评测过的 2–4 个代表性实机画面排成等宽画廊回顾并落总结句。
- 触发信号：旁白做全集一句话总结、回顾刚才看过的几个案例并准备收尾（可由 `effects/benchmark-review` 承接）。
- 不适用：只有 1 个案例或无视觉代表帧的纯理论视频。

## 布局与组件组合

| 区域 | 放什么 | 建议模块 |
| --- | --- | --- |
| `header` | 统一背景与项目名标题 | — |
| `main` | 2–4 个等宽等比媒体缩略框 + 章节号与短标题 | `effects/effects.md`（纸面浏览器框 + 实机演示停靠回顾）+ `effects/benchmark-review/` |

## 真实朗读锚点

| 字段 | 必需 | 含义 |
| --- | --- | --- |
| `recapAt` | 是 | 旧榜单退场、媒体框等比收拢成横向画廊的时刻 |

## 时间演进

1. `recapAt`：旧榜单淡出但保持背景与项目名不动；各章代表媒体经 `effects/benchmark-review/` 等比收拢成横排画廊。
2. 章节号与短标题在各框下方/上方对齐落位，最终完全静止至片尾。

## 应避免

- 缩略图仅用于视觉召回，不要求阅读内部小字；不要在画廊中自动轮播或重播演示视频。
