# Component：detail-callout（局部放大 + 外置标注）

保留来源素材全貌，用一个局部窗口或标记指出重点区域，解释文字放在素材外面。

## 适用场景和触发信号

- 单个素材，旁白明确在解释它的某个局部细节，且素材的重点区域有证据支持（catalog 的 `focal_region`、avoid-region 或可验证的关键区域）。
- 旁白围绕同一张技术图依次深入拆解多个局部重点时，优先合并延长为单个视觉 scene 按时间依次推进局部放大与标注，或拆成相邻无过场的 `components/media/continuation.md` 连续 scene 并依次 zoom in 到图片不同区域，一次讲透一个区域。
- 素材是技术架构图 / 流程图 / 图表 / figure，且旁白引用其中某个具体模块或数据点。

## 区域尺寸建议

- 局部窗口要大到能看清所指内容：建议窗口不小于内容区短边的 1/3。
- 外置 callout 列与素材并排时，callout 区宽度建议占内容区的 1/4–1/3，每条 callout 一到两行。
- callout 不压素材关键内容；局部窗口的裁切不意外切掉结构（例如坐标轴、图例）。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **地图路线 + 同轴高程/误差证据**
  - **横屏**
    - 先展示真实地图与起终点标注，路线经 `motions/path-scrub.md` 沿轨迹推进并带样本移动点；随后扩展或同屏并列**共享同一距离横轴**的原始/重建高程曲线与逐点误差带（曲线不超过两种色，误差区浅填，显著异常峰值须标出）；最后放大中位误差或样本数结论并保留坐标与曲线作背景证据。严禁对地图做破坏地名可读性的 3D 倾斜。
  - **竖屏**
    - 地图在上（内容区全宽），高程曲线与逐点误差带在下方并共享同一距离横轴（横轴宽度与地图一致）；中位误差或样本数结论放大后放曲线下方通栏，并保留坐标与曲线作背景证据；严禁破坏地名可读性的 3D 倾斜不变。
- **通用摆法（兜底）**
  - **横屏**
    - 素材在左或居中保持全貌，关键区域加框 / marker；右侧或下方外置信息解释这个重点。
    - 讲多个重点时按旁白顺序逐个加 marker，一次一个。
    - 动效与配色：局部框与引线用 `motions/draw-connector.md` 生长，标注卡 `motions/rise-fade.md` 入场，一次只亮一个 marker。pin / marker 用 `--c-focus`，说明文字保持 `--c-ink` / `--c-ink2`。
  - **竖屏**
    - 局部窗口 / 素材 slab 在上，一次一个 callout 在下，纵向堆叠。
    - 避免窄 side rail：竖屏的 callout 上下排列比左右排列更易读。
    - 动效与配色（竖屏）：竖屏局部窗口 / 素材 slab 在上、callout 在下纵向堆叠：局部框与引线仍用 `motions/draw-connector.md` 生长，标注卡 `motions/rise-fade.md` 入场，一次只亮一个 marker；避免窄 side rail，callout 上下排列比左右更易读。pin / marker `--c-focus`、说明文字 `--c-ink` / `--c-ink2` 不变。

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

- `components/media/detail-callout/reference/`（文档见 `components/media/detail-callout/reference/focus-callout.md`）：主视口局部聚焦与外边框锚定 `pathLength="1"` 引线标注，标注卡置于外置信息带，不遮挡素材内部关键区域。
