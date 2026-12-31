---
id: "logo-lockup"
scope: "scene"
status: "verified"
runtime: "module"
energy: ["calm", "moderate"]
helpers: []
tags: ["media", "offline", "deterministic"]
cases: [{"when": "ORBIT / Research workspace", "task": "开篇封面、章节引导或片尾收束中，用「标识 + 名称 + 一行定位 + 属性标签」明确介绍主体是谁。", "avoid": "不可压小关键证据；不使用装饰性描边或无限运动", "requires": ["本地归档素材或明确标注的示意数据"], "aliases": ["logo-lockup"], "sources": []}]
summary: "ORBIT / Research workspace"
---
# Component：logo-lockup（品牌标识 + 名称组合）

开篇封面、章节引导或片尾收束中，用「标识 + 名称 + 一行定位 + 属性标签」明确介绍主体是谁。

## 适用场景和触发信号

- 介绍新产品、开源项目、模型系列或发布机构的身份锚点。
- 需要把品牌标识、正式名称与 1–3 个核心属性 chip（如开源协议、版本形态）收束为一个紧凑视觉单元。

## 区域尺寸建议

- **横排**：标识高 `40–64px` + 名称 `36–48px` 粗体 + 定位行 `22–24px`，整体宽 `480–900px`。
- **竖排（封面）**：标识居中，名称在其下方 `24px`，属性 chip 排于名称右侧或下方。

## 横屏与竖屏摆法

- **横屏**：居中（封面/独立介绍页）或左对齐于 `main`（搭配右侧核心指标或截图）。
- **竖屏**：强制竖排居中，标签 chip 控制在单行 2–3 个以内。

## 动效候选与应避免

- **候选**：标识 `effects/brand-launch/brand-launch.md`（`0.3s`）→ 名称 `effects/brand-launch/brand-launch.md`（`0.1s`）→ 定位行与属性 chip `effects/brand-launch/brand-launch.md`。若名称含突出代号，可先亮代号再落稳。
- **避免**：一页塞入两个以上互不相关的 logo 组合；把 logo 放大到压过核心论点标题；给 logo 加外发光或重描边。

## 用色

常规页标识优先单色 `--c-ink`（封面可保留真实品牌色）；名称 `--c-ink`、定位行 `--c-ink2`；属性 chip 用 `--c-focus-tint` 底 + `--c-focus` 字。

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
