# stagger-reveal：同级元素有序错峰入场

合并原 `rednote/stagger`（快节奏讲义错峰）与 `bilibili/staggered-reveal`（叙事节奏逐项落位），提供两档可直接选用的节奏方案。

## 适用场景（结合原视频）

- **何时选用**：卡片网格、要点列表、勾选表、多列定价、步骤条、柱状图多柱或历史节点按阅读/旁白顺序依次登场。
- **原视频场景**：
  - **快档（rednote）**：`v2 t=34.9–37.0` 指示牌三张引擎卡（Chromium / WebKit / V8）逐帧间隔仅 2 帧（`≈0.07 s`）；`v4 t≈180–195` 五块基础组件与 `v2 t≈180–190` 28 领域网格快速扫入。
  - **叙事档（bilibili）**：`GLM-S01 / S03 / S05 / S07 / S13 / S22 / S24` 任务卡、历史阶段、入口清单；`MM-S01 / S04 / S30 / S33 / S36` 能力要点与三列定价按旁白顺序逐项揭示。

## 双节奏参数方案

| 参数 | 方案 A：快节奏错峰（rednote 实测） | 方案 B：叙事逐项揭示（bilibili 实测） |
| --- | --- | --- |
| 单项时长 | `0.20–0.35 s` | `0.35–0.50 s`（纯数字/价格可减为 `0.20–0.35 s` 淡入） |
| 项间间隔 | `0.05–0.10 s`（逐项讲解可用 `0.15–0.30 s`） | `0.08–0.20 s` 或绑定显式旁白 `at`（前一项完成 50–70% 时启动下一项） |
| 初始位移 | 搭配 `motions/rise-fade.md` / `motions/pop-badge.md` / `motions/grow-bar.md` | `y + 12 px`、`opacity 0 → 1`（数字项可设 `offsetY: 0`） |
| 缓动 | 强 ease-out | `power2.out` |
| 停顿与上限 | 单批总错峰 ≤ `1.5 s`，超时改分批 | 最后一项后停留 `≥ 0.6 s` |

## 组合与用法

- 严格按阅读顺序（左→右、上→下）或旁白提及顺序排列，禁止随机顺序。
- 若第一项位于场景起点 `at = 0`，允许初始即处于可见终态，避免片头空闪。
- 已出现项不再重复入场；后续焦点切换交给 `motions/dim-highlight.md` 或 `motions/state-morph.md`。
- 常被 `components/info/list-grid.md`、`components/info/comparison-matrix.md`、`components/info/big-number.md`、`components/chrome/source-credits.md` 引用。

## 应避免

- 所有项共用同一 `at` 形成整屏一次性闪现。
- 同一组内混用多种完全不同的入场动作。
- 总错峰时间过长（>1.5 s）让观众干等。
