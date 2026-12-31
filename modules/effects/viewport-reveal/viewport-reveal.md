---
id: "viewport-reveal"
scope: "scene"
status: "verified"
runtime: "module"
energy: ["calm", "moderate"]
helpers: []
tags: ["media", "offline", "deterministic"]
cases: [{"when": "Read at a human scale.", "task": "素材比例极端（超长、超宽、超高），完整放不下也缩不得，用一个沿长轴移动的视口逐步展示， traversal 本身就是这个 scene 的主要呈现。", "avoid": "不可压小关键证据；不使用装饰性描边或无限运动", "requires": ["本地归档素材或明确标注的示意数据"], "aliases": ["viewport-reveal"], "sources": []}]
summary: "Read at a human scale."
---
# Component：viewport-reveal（视口揭示）

素材比例极端（超长、超宽、超高），完整放不下也缩不得，用一个沿长轴移动的视口逐步展示， traversal 本身就是这个 scene 的主要呈现。

## 适用场景和触发信号

- 单个 tall / ultra-tall / ultra-wide 素材，完整适配后不可读，但沿长轴或重点区域阅读是合理的呈现方式。
- 有素材的重点区域证据（catalog 里的 `focal_region`、start / mid / end 关键区域说明或 avoid-region）；旁白的讲解顺序正好沿长轴推进。
- `material-catalog.json` 中素材 `layout_affordance` 含 `"viewport_reveal"`，或 media-first 遇到极端比例素材时改选本 component。

## 区域尺寸建议

- 视口按素材的重点区域与当前 scene 内容区尺寸（见 `layouts/layouts.md` 或 `scene-config.json`）定大小：建议视口的短边不小于内容区对应边的 1/2，窗口内的一切（含叠上去的文字）保持可读。
- 尺寸不匹配的素材（`video-first` / `media-first` 超限 `1.2×` 才铺满时改用本 component）：视口左右铺满画布（不留 padding / margin），上下让出保留区（横屏导航栏与字幕条、竖屏主展示区下沿），见 `layouts/layouts.md` 的「全屏素材场景」与 `layouts/layouts.md` 的「通栏素材场景」（带主持人时见 `layouts/layouts.md` 与 `layouts/layouts.md`）；该 scene 在 `layout.regions` 落盘覆盖视口的内容区。视口内素材按可读缩放沿长轴 pan，不受 `1.2×` 约束；不配视口外信息列，短标签 / 关键区域 marker 叠在视口内的角落（不压当前讲解的局部）。
- 其余素材：视口之外建议配一个外置信息区（文本列、callout 列），与 reveal 的 start / mid / end 关键区域对应。

## 横屏摆法

- 尺寸不匹配的素材（见「区域尺寸建议」）：视口左右铺满画布、上下让出导航栏与字幕条（见 `layouts/layouts.md` 的「全屏素材场景」），不配右侧外置信息列。
- 竖长素材：左侧或居中放大视口，右侧外置信息列；视口沿纵向 pan。
- 超宽素材：横向视口沿长轴 pan，或改用 `effects/band/band.md`（能形成足够高的信息带时）。
- 单个 reveal 帧只要求当前窗口清晰、没有意外裁掉关键结构；start / mid / end 或证明序列合起来覆盖所有必要结构。

## 竖屏摆法

- 尺寸不匹配的素材（见「区域尺寸建议」）：视口宽度占满画布、纵向守主展示区下沿（见 `layouts/layouts.md` 的「通栏素材场景」），不配外置文本列。
- 横图：横向 reveal，宽度撑满内容区，高度按可读性定。
- 竖图：宽度驱动，纵向 reveal 沿长轴覆盖重点。
- 文本列规划 3–4 个信息单元、每个带 detail / value，填满列宽列高，不只放标题加短标签；单元对应 reveal 的关键区域。

## 动效候选与应避免

网页 / 榜单：新采集的素材已是独立关键块（`dom-block-screenshot`），可按 `dom_semantics.children[].bbox` 定子区域；旧工作区长图按 catalog `regions` 或 `capture.elements[].bbox` 定正文裁剪与起止区域（归一化坐标乘实际 PNG 宽高）。禁整页微缩上屏；单区域直接定位，跨区域 / 榜单巡讲固定可读缩放并用可 seek 的 GSAP `ease: "none"` 沿长轴慢滚（按展示 px/s 计速，条目间停约 1s，首尾停稳），保留相邻上下文，可配位置 marker。

避免：按 cue 逐条 zoom；真实滚动网页或二次录屏；只扫局部却称讲完整图；3D 倾斜或过小缩放。

## 用色

- 外观全部来自所选主题的 token；视口实心底 / 当前位置 marker 可用 `--c-focus` 或 `--c-border`。
- 外置信息区按 `effects/` 对应信息形态的建议用色。

## 实现方式

- 裁剪容器（`overflow: hidden`）+ 固定可读缩放图片的 GSAP 沿长轴位移（写入可 seek 的 `timeline`）。

## V2 运行接口与验收

宿主克隆同名 HTML template 后调用 `init(root, {params, data, duration, gsap})`，等待 ready。
返回 timeline、ready、seek(t)、destroy()；随机逆跳重建全部状态，无外部网络与时钟依赖。
颜色来自 --c-canvas / --c-card / --c-focus / --c-focus-tint / --c-ink / --c-ink2，所有块为实心无边框。
默认图形是明确标注的本地示意，不冒充真实产品证据。data.imageSrc 可替换本地主图；comparison 使用 data.images。
video-first 可用 data.videoSrc 接入 muted playsinline 视频；ready 等待元数据，seek 返回视频定位完成 Promise。
comparison 的 params.mode=sequence 改为分时等尺度展示。viewport-reveal 的 params.axis=x 支持超宽横向素材。
竖屏由 params.width / height 决定，将外置说明移至主图下方；字幕安全区由宿主布局分配。
continuation 用 camera.mjs 连续总览 → A → B，不插入过场；说明始终位于裁剪视口之外。
viewport-reveal 固定缩放，以线性时间段移动，首尾和中部停顿；不做逐条 zoom。
预览通过 render-preview 验证 ffprobe_valid / deterministic / non_blank / non_static。
