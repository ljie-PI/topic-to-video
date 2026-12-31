---
id: "media-first"
scope: "scene"
status: "verified"
runtime: "module"
energy: ["calm", "moderate"]
helpers: []
tags: ["media", "offline", "deterministic"]
cases: [{"when": "Keep the evidence in view.", "task": "一张主图（screenshot、figure、照片）是这个 scene 的核心证据，文字只作少量辅助。", "avoid": "不可压小关键证据；不使用装饰性描边或无限运动", "requires": ["本地归档素材或明确标注的示意数据"], "aliases": ["media-first"], "sources": []}]
summary: "Keep the evidence in view."
---
# Component：media-first（媒体优先）

一张主图（screenshot、figure、照片）是这个 scene 的核心证据，文字只作少量辅助。

## 适用场景和触发信号

- 单个主图片 / screenshot / figure，且没有命中更高优先级的特殊呈现（viewport-reveal、band、detail-callout 等）。
- `material-catalog.json` 中素材 `layout_affordance` 含 `"media_first"`，或旁白以「看图说话」的方式围绕一张图展开。
- 图片证据占据内容区主体，信息在外部或分时解释；跨朝向时保留 media-first 语义，另选合法的 reveal 策略。

## 区域尺寸建议

- 主图按当前 scene 内容区（见 `layouts/layouts.md` 或 `scene-config.json` 落盘的 `regions`）的可用宽高共同计算尺寸：先算内容区里能放下的最大等比矩形，再给外置信息留位置。
- 竖屏：**只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才做通栏**——宽度占满画布（`x = 0–1080`，左右不留 padding / margin），纵向守主展示区下沿（见 `layouts/layouts.md` 的「通栏素材场景」；带主持人时见 `layouts/layouts.md`）；该 scene 在 `layout.regions` 落盘覆盖素材的内容区。其余素材按内容区可用宽高摆放，比例极端时改用 `effects/viewport-reveal/viewport-reveal.md`。
- 标题、信息块不适合压得主媒体过小；文字放不下的处理顺序建议：换行（区域允许时）→ 区域内缩小 → 删减次要文字。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **桌面窗口外框 + 外置引线解读**
  - **横屏**
    - 外框圆角 `12–14px`、标题栏高 `36–44px`（左侧三枚 `12px` 交通灯圆点，间距 `8px`，可统一 `--c-muted`；居中/左对齐 `14–16px` 标题）、内容区四边 `0px` 内嵌、轻投影，窗口宽 `1000–1500px`（多图并排时两窗各 `700–900px` 等高，不做三等分小宫格）。入场 `effects/brand-launch/brand-launch.md`（可微落定 `scale 0.96→1`，不旋转），旁白指到局部时做**单次**平移/缩放（`1.0→1.15`，`0.5–0.8s`）配 `effects/brand-launch/brand-launch.md` 外置引线与 `240–360px` 标签卡；严禁窗口套窗口。
  - **竖屏**
    - 只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才把窗口宽取画布全宽（`1080px`，左右不留 padding / margin），否则回到内容区宽度；通栏时该 scene 在 `layout.regions` 把 `main` 落盘成通栏（见 `layouts/layouts.md` 的「通栏素材场景」），标题栏高 `36–44px` 与三枚交通灯保留；外置引线标签卡改为引线指向素材上 / 下方的外置信息带（内容区全宽、每条 ≤ 2 行，仍守 70px 边距），不再放右侧；入场与旁白指到局部时的单次平移 / 缩放（`1.0→1.15`，`0.5–0.8s`）不变；仍严禁窗口套窗口。
- **纸面浏览器框 + 实机演示停靠回顾**
  - **横屏**
    - 近直角（`0–8px`）`--c-card` 纸框 + 无边框实心层 + 轻微右下投影 + 内留 `8–16px` 边距（`minimal` 细框或 `browser` 极简三点顶栏），严格 `contain` / 有明确焦点的 `cover` 保原比例，不拉伸。演示期占画布宽 `85%+`；转点评/打分时借助 `transitions/card-morph-anchor/` 将**同一个媒体框**作为整体缩停至左侧约 `2/3` 宽（内部不重排），右侧滑出 `score-panel` 或结论；结尾借助 `transitions/card-morph-anchor/` 等比收拢成横排缩略画廊。
  - **竖屏**
    - 只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才让演示期媒体框占画布全宽（左右不留 padding / margin），否则回到内容区宽度；通栏时该 scene 在 `layout.regions` 把 `main` 落盘成通栏（见 `layouts/layouts.md` 的「通栏素材场景」）、高约 `55–60%`；转点评 / 打分时改为上下停靠——同一个媒体框整体缩到上方约 `2/3` 高（内部不重排），`score-panel` 或结论从下方滑出；结尾 `transitions/card-morph-anchor/` 收成纵向缩略画廊（`2–4` 个等高缩略框纵向排）；`contain` / 有明确焦点的 `cover` 保原比例不拉伸的规则不变。
- **通用摆法（兜底）**
  - **横屏**
    - 宽幅图：主体 + 外置信息区 / metadata band / 分时解释区，不要压缩素材。
    - 方形或 UI screenshot：居中或偏侧主体 + 外置信息块；信息过多时只保留最重要的信息单元。
    - 论文 figure / 表格 / 图表类素材：保留来源图形、轴线、图例、caption、关键曲线 / 行，外置解释 1–3 个结论。
    - 动效与配色：主体 `effects/brand-launch/brand-launch.md` 入场，外置信息 `effects/brand-launch/brand-launch.md` 错峰出现，指认局部时用 `effects/brand-launch/brand-launch.md` 引线。标注 pin 用 `--c-focus`，标注文字保持 `--c-ink` / `--c-ink2`，实心底用 `--c-card`。
  - **竖屏**
    - 只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才宽度占满画布（左右不留 padding / margin），纵向守主展示区下沿（见 `layouts/layouts.md` 的「通栏素材场景」）；其余素材按内容区可用宽高摆放。横图 / 横截图按原比例放上部或中上部。
    - 竖图：宽度驱动，必要时改用 `effects/viewport-reveal/viewport-reveal.md` 沿长轴 reveal。
    - 横屏竖图想做侧栏时，建议要么配足够的短 callout / data units 填满侧栏，要么收窄侧栏改用 reveal；避免只放一个小标题造成大留白。
    - 内容区先扣除底部字幕区再规划（见 `layouts/layouts.md`）。
    - 动效与配色（竖屏）：竖屏主素材放上部或中上部、外置信息改到素材下方的内容区全宽信息带：主体仍用 `effects/brand-launch/brand-launch.md` 入场，外置信息 `effects/brand-launch/brand-launch.md` 错峰出现，指认局部时用 `effects/brand-launch/brand-launch.md` 把引线指向素材上 / 下方的外置信息带（不再放右侧）。标注 pin `--c-focus`、标注文字 `--c-ink` / `--c-ink2`、边框 `--c-border` 不变。

## 动效候选与应避免

候选：camera intent、focal traversal、外置 annotation、分时信息出现。

避免：文字动画抢占或覆盖素材关键区域；主媒体不必要地压小或让位给文字；整图一次性淡入后画面静止到结束。

## 用色

- 外观全部来自所选主题的 token（`designs/designs.md`），component 本身不引入新颜色。
- 图中标注 / pin / marker 可用 `--c-focus` 或真实状态色（信息 / 警示 / 危险语义）；标注文字保持 `--c-ink` / `--c-ink2`，标注尽量放在素材外部。
- 各主题没有特殊覆盖。

## 已有实现

同目录 HTML / MJS，离线确定性 seek(t)。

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
