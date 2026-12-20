# 场景转场（Transitions）

场景与章节之间、以及局部面板/主舞台区内的视觉衔接。每个转场都是**独立的固化代码模块**（`.md` + `.html` + `.mjs`），严格遵循 `modules.md` 的初始化接口与静态模板规范，**全部支持全屏与 `params.region` 局部区域**，且所有色彩与字体均通过当前主题 CSS 变量驱动，不硬编码来源视频配色。

## 转场清单

| 转场 | 文件 | 节奏与机制 | 适用场合 |
| --- | --- | --- | --- |
| 章节方格擦除 | [tile-wipe/tile-wipe.md](tile-wipe/tile-wipe.md) | 铺盖 0.45 s → 停留 0.65 s → 掀开 0.45 s，常驻多切点 | 多章节盘点、带主讲人/导览条的章节过渡 |
| 整页覆盖滑入 | [page-slide-over/page-slide-over.md](page-slide-over/page-slide-over.md) | `0.33 s` `power2.inOut`，新页覆盖静止旧页 | 讲解卡、幻灯片翻页、局部卡槽切页 |
| 原地交叉溶解 | [crossfade/crossfade.md](crossfade/crossfade.md) | `0.5 s` 线性原地交叠，完全淡出后隐藏防残影 | 同章内柔和换页、概念图到图表切换 |
| 标题变形入栏 | [title-morph/title-morph.md](title-morph/title-morph.md) | `0.63 s` 主标题/kicker 以左上原点等比飞入页眉，正文延迟入场 | 章节封面/分隔页进入内容页 |
| 网格细节层揭开 | [grid-layer-reveal/grid-layer-reveal.md](grid-layer-reveal/grid-layer-reveal.md) | 旧层降对比 → `0.6 s` 目标主题底面与细网格揭开 → 新标题与结构线索入场 | 概览/结论层与高密度细节/网格层切换（浅/深主题通用） |
| 主内容区短溶解 | [content-dissolve/content-dissolve.md](content-dissolve/content-dissolve.md) | `0.3 / 0.35 s` 交叠仅替换主内容区，背景与 `preserve` 常驻条纹丝不动 | 同主题长章节内轻量换段（浅/深主题通用） |
| 章节卡与媒体框交接 | [chapter-card/chapter-card.md](chapter-card/chapter-card.md) | 同一媒体外框缩回中央小卡 → 切章节标记与新媒体 → 等比扩展到下一章主区 | 系列演示/评测分章连续交接 |
| 演示转评分停靠 | [demo-review-dock/demo-review-dock.md](demo-review-dock/demo-review-dock.md) | `0.65 s` 演示框等比缩停左侧作证据，右侧评分卡与滚动榜单淡入 | 实机演示结束后切入点评打分 |
| 多图回放拼贴 | [recap-gallery/recap-gallery.md](recap-gallery/recap-gallery.md) | 旧层收束退场 → 本集代表帧按网格错峰展开并浮出收束结论 | 全片尾声多案例汇总回看 |
| 分带错峰滑换 | [moving-bands/moving-bands.md](moving-bands/moving-bands.md) | `0.55 s` 按行/列边界切分旧层并按 `order` 错峰滑出揭露新层 | 排行榜、对比矩阵、多栏表格换页 |
| 中缝推开揭露 | [seam-open/seam-open.md](seam-open/seam-open.md) | `0.50 s` 沿 `pivot` 先微张预备缝再向两侧推开露出居中特写 | 全局总览切入关键机制、源码或局部放大 |

## 统一契约与局部区域（`params.region`）

除 `tile-wipe` 外的 10 个转场共享 [shared/transition-region.mjs](shared/transition-region.mjs) 工具（`tile-wipe` 自带等价实现，不 import 它），并遵守同一契约：

- **统一导出**：`export function init(root, { params, data, duration, gsap })`，返回 `{ timeline, ready?, seek(t), destroy() }`；`tile-wipe` 只返回 `{ timeline, destroy }`（没有 `ready` / `seek`），所以调用方必须写成 `await ready` 与 `seek?.(t)` 的可选调用，不能无条件调 `seek(t)`。
- **全屏默认，局部可选**：省略 `params.region` 时覆满 `width × height`（默认取挂载节点尺寸或 `1920 × 1080`）；传入 `params.region = { x, y, width, height }` 或 `[x, y, width, height]` 时，转场只在该矩形内裁切与运动，不遮挡区域外的导航栏、主讲人、字幕或常驻进度条。
- **主题解耦**：默认读取当前 `design` 提供的 `--c-*` 与 `--font-*` CSS 变量，也可通过 `params`/`data` 覆写局部表面色或网格色。
- **确定性与可逆**：时间线全部使用局部秒、暂停态构造、支持任意 `seek(t)` 正反跳转，`destroy()` 清理时间线并把借用的 DOM 节点归还原父节点。

## 使用原则

- 转场默认是场景自己的事：章节边界与局部面板换页按需选用，避免同一段内混用多种重转场；选用顺序与内容演绎规则见 [composition 基础指令第四部分](../../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)。
- 全片可按结构组合轻量转场（如 `content-dissolve` / `page-slide-over`）与结构级转场（如 `tile-wipe` / `title-morph` / `chapter-card`），保持节奏克制。
- 若一个视频不需要任何转场，直接硬切即可。
