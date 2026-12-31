---
id: focus-callout
family: effects
runtime: module
status: verified
energy: medium
tags: [focus-callout]
summary: "focus-callout 场景与使用说明"
---

# 可选参考实现：focus-callout（局部 zoom-in 推近放大与外沿引线标注）

**用于真实图片素材的大图小焦点单次 zoom-in 推近强调，或围绕目标区域外框做零遮挡引线标注（对应 `effects/focus-callout/focus-callout.md`）。**

1. 舞台自动划分**主视口区**与**外置标注带**（横屏默认左图右标注列，竖屏默认上图下标注带，也可显式传入 `targetRect` 与 `stops[].side`），保证标注卡与引线始终位于视口外侧，**不遮挡主画面内部任何关键像素**。
2. 传入 `params.src` 时，模块在主视口内渲染无边框实心承托的图片，并按各停靠点 `stops[].crop` 在语音时刻 `at` 平滑推拉缩放至当前讲解区域；省略 `params.src` 时，可围绕 `data.targetRect` 绘制外沿锚点与引线。
3. 每条引线锚定在主视口对应侧的**外边框**上，以 `pathLength="1"`（`1.5px` `--c-focus`）折线生长连接外置标注卡；外置空间充足时多条标注纵向排布并切换主次焦点，空间紧凑时按时间顺序单卡交替展示，绝不重叠。

首条标注 `at > 0` 时主图先占满居中可读区，到达 cue 后平滑让位；外置引线与标注在腾出的空间显现，倒放精确复原。显式 `targetRect` 保持调用方指定几何。

## 文件

- `effects/focus-callout/focus-callout.md`：本文档。
- `effects/focus-callout/focus-callout.html`：静态标记和样式。
- `effects/focus-callout/focus-callout.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」）。
- `effects/shared/scene-utils.mjs`：视觉无关的文本测量、折行、时间与舞台工具。
- `effects/shared/craft-shapes.mjs`：本实现选用的纸卡与端口造型原语。

上述两个共享 `.mjs` 与本实现的 `.html`、`.mjs` 一同复制到工程 `compositions/`，保持平铺文件名。

## 依赖（来自设计主题，视频的 `index.html` 必须提供）

| 变量 | 用在哪里 |
|---|---|
| `--c-card` / `--c-surface` | 实心视口衬底、外置标注卡底与编号徽标底 |
| `--c-border` | 语义引线辅助色；目标与标注卡默认无描边 |
| `--c-ink` / `--c-ink2` | 标注主标题（`>= 26px`）/ 补充细节（`>= 22px` UI） |
| `--c-focus` / `--c-focus-tint` | 当前激活停靠点的外沿锚点、引线与标注卡高亮实心底 |
| `--c-ink2` | 已讲完停靠点的次要文字；完成态采用中性实心底 |
| `--font-sans` / `--font-mono` | 正文与停靠点序号字体 |

## 安装与挂载

1. 把本实现的 `.html`、`.mjs` 与共享的 `scene-utils.mjs`、`craft-shapes.mjs` 一起复制到视频工程的 `compositions/`。
2. 在当前视觉 scene 的目标 content 区域挂载：
   - `data-composition-id="focus-callout"`，`data-composition-src="compositions/focus-callout.html"`；
   - `data-start` 为场景起点，`data-duration` 为场景时长。
3. 在工程 adapter 中调用 `init(root, { params, data, duration, gsap })`，按局部秒驱动返回的暂停 `timeline`。

当前标注卡使用焦点实心无边框色面，主次切换采用平滑填色 tween；完成态采用中性实心底与次要文字。

## 参数（`init` 的 `params`）

| 参数 | 默认 | 说明 |
|---|---|---|
| `x`, `y` | `0, 0` | 舞台相对 `#root` 左上角的像素偏移 |
| `width`, `height` | 宿主像素宽高（回退 `1048, 788`） | 舞台像素尺寸，SVG 自动设置 `viewBox="0 0 width height"` |
| `src` | `""` | 可选图片路径（相对工程根，如 `"assets/materials/arch.png"`）；留空时仅绘制外框与外沿引线标注 |
| `intrinsicWidth`, `intrinsicHeight` | 视口宽高 | 可选原图像素宽高，用于在字体/图片异步解码前即确定性计算 `contain` 与像素级 `crop` 变换 |
| `title` | `""` | 可选舞台顶部标题（`>= 30px`） |
| `side` | `"auto"` | 默认外置标注侧：`"auto"`（横屏 `"right"`、竖屏 `"bottom"`）、`"right"`、`"bottom"`、`"left"` 或 `"top"` |
| `enterDuration` | `0.4` | 本参考实现的默认入场与视口推拉时长基准，单位为局部秒；可按场景覆盖 |
| `easing` | `"power2.out"` | 本参考实现的默认 GSAP 缓动名；可按场景覆盖 |
| `data` | `"focusCallout"` | 工程数据（`window.VIDEO`）中对应的键名 |

## 数据（`init` 的 `data`，工程里通常来自 `window.VIDEO.focusCallout`）

```js
focusCallout: {
  // 可选：显式指定舞台内被标注的目标矩形（省略时自动按朝向分配主视口与外置标注带）
  // targetRect: { x: 24, y: 24, width: 620, height: 740 },
  stops: [
    {
      crop: { x: 0.0, y: 0.0, w: 1.0, h: 1.0 },
      anchor: { x: 0.82, y: 0.28 },
      label: "编码器输入分块",
      detail: "先看全局结构与输入特征切分",
      side: "right",
      at: 0.2,
    },
    {
      crop: { x: 0.30, y: 0.35, w: 0.65, h: 0.65 },
      anchor: { x: 0.9, y: 0.64 },
      label: "稀疏注意力路由核",
      detail: "视口推进聚焦关键算子，外沿引线同步切换",
      side: "right",
      at: 1.8,
    },
  ],
}
```

- `stops[].crop`：`0..1` 归一化矩形（或配 `intrinsicWidth` / `intrinsicHeight` 传像素坐标），省略时全图适配。细节推近只做一次、起止停稳，缩放比宜 ≤1.6；推近时长为 `params.enterDuration × 1.3`（需 ≥1.2s 时局部覆盖）。
- `stops[].anchor`：`0..1` 归一化锚点（或舞台像素坐标），自动投影到对应侧视口**外边框**作为引线起点，避免压入画面内部。

## 场景判断

# Component：detail-callout（局部放大 + 外置标注）

保留来源素材全貌，用一个局部窗口或标记指出重点区域，解释文字放在素材外面。

## 适用场景和触发信号

- 单个素材，旁白明确在解释它的某个局部细节，且素材的重点区域有证据支持（catalog 的 `focal_region`、avoid-region 或可验证的关键区域）。
- 旁白围绕同一张技术图依次深入拆解多个局部重点时，优先合并延长为单个视觉 scene 按时间依次推进局部放大与标注，或拆成相邻无过场的 `effects/effects.md` 连续 scene 并依次 zoom in 到图片不同区域，一次讲透一个区域。
- 素材是技术架构图 / 流程图 / 图表 / figure，且旁白引用其中某个具体模块或数据点。

## 区域尺寸建议

- 局部窗口要大到能看清所指内容：建议窗口不小于内容区短边的 1/3。
- 外置 callout 列与素材并排时，callout 区宽度建议占内容区的 1/4–1/3，每条 callout 一到两行。
- callout 不压素材关键内容；局部窗口的裁切不意外切掉结构（例如坐标轴、图例）。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **地图路线 + 同轴高程/误差证据**
  - **横屏**
    - 先展示真实地图与起终点标注，路线经 `effects/path-scrub/path-scrub.md` 沿轨迹推进并带样本移动点；随后扩展或同屏并列**共享同一距离横轴**的原始/重建高程曲线与逐点误差带（曲线不超过两种色，误差区浅填，显著异常峰值须标出）；最后放大中位误差或样本数结论并保留坐标与曲线作背景证据。严禁对地图做破坏地名可读性的 3D 倾斜。
  - **竖屏**
    - 地图在上（内容区全宽），高程曲线与逐点误差带在下方并共享同一距离横轴（横轴宽度与地图一致）；中位误差或样本数结论放大后放曲线下方通栏，并保留坐标与曲线作背景证据；严禁破坏地名可读性的 3D 倾斜不变。
- **通用摆法（兜底）**
  - **横屏**
    - 素材在左或居中保持全貌，关键区域加框 / marker；右侧或下方外置信息解释这个重点。
    - 讲多个重点时按旁白顺序逐个加 marker，一次一个。
    - 动效与配色：局部框与引线用 `effects/effects.md` 生长，标注卡 `effects/effects.md` 入场，一次只亮一个 marker。pin / marker 用 `--c-focus`，说明文字保持 `--c-ink` / `--c-ink2`。
  - **竖屏**
    - 局部窗口 / 素材 slab 在上，一次一个 callout 在下，纵向堆叠。
    - 避免窄 side rail：竖屏的 callout 上下排列比左右排列更易读。
    - 动效与配色（竖屏）：竖屏局部窗口 / 素材 slab 在上、callout 在下纵向堆叠：局部框与引线仍用 `effects/effects.md` 生长，标注卡 `effects/effects.md` 入场，一次只亮一个 marker；避免窄 side rail，callout 上下排列比左右更易读。pin / marker `--c-focus`、说明文字 `--c-ink` / `--c-ink2` 不变。

## 动效候选与应避免

候选：focal shift（焦点移动到重点区域）+ 一次一个外置 callout 出现；marker draw、connector draw、rack focus。

避免：callout 覆盖素材关键区域；多个 marker 同时亮起分不清主次；用作者临时标记代替素材本身的关键区域证据。

## 用色

- 标注一律放在素材外置信息区；pin / marker 可用 `--c-focus` 或真实状态色，说明文字保持 `--c-ink` / `--c-ink2`。
- 各主题只写和通用写法不同的地方：

| 主题 | 标注用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | pin / 边框按语义用 `--c-focus` / `--c-warning` / `--c-danger`。 |
| producthunt | pin 用 `--c-focus` 或 `--c-info`；`--c-highlight` 只作非唯一的外形点缀。 |

## 可选参考实现

以下仅是一种可运行示例；不读取或复制它，也可以按上述思路自主实现。

- `effects/focus-callout/`（文档见 `effects/focus-callout/focus-callout.md`）：主视口局部聚焦与外边框锚定 `pathLength="1"` 引线标注，标注卡置于外置信息带，不遮挡素材内部关键区域。
