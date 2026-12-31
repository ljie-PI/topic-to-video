---
id: "video-first"
scope: "scene"
status: "verified"
runtime: "module"
energy: ["calm", "moderate"]
helpers: []
tags: ["media", "offline", "deterministic"]
cases: [{"when": "See the workflow in motion.", "task": "一个视频 clip 是这个 scene 的主证据：行为、演示、时间变化靠视频本身表达，文字只留短解释。", "avoid": "不可压小关键证据；不使用装饰性描边或无限运动", "requires": ["本地归档素材或明确标注的示意数据"], "aliases": ["video-first"], "sources": []}]
summary: "See the workflow in motion."
---
# Component：video-first（视频优先）

一个视频 clip 是这个 scene 的主证据：行为、演示、时间变化靠视频本身表达，文字只留短解释。

## 适用场景和触发信号

- 单个主视频，且没有命中更高优先级的特殊呈现；视频的行为 / 时间变化是主证据，文本只作短解释。
- `material-catalog.json` 中素材 `layout_affordance` 含 `"video_first"`，或旁白在描述一段演示、一个动态过程。
- 近静止的视频在运动上可以按静态图片处理，但版面仍可保持 video-first。

## 区域尺寸建议

- 横屏：**只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才做全屏**——左右铺满画布（`x = 0–1920`，不留 padding / margin），上下让出导航栏与字幕条（见 `layouts/layouts.md` 的「全屏素材场景」）；该 scene 在 `layout.regions` 落盘覆盖素材的内容区。其余视频按内容区可用宽高摆放，留少量位置给短 label / 状态说明；尺寸不匹配改用 `effects/viewport-reveal/viewport-reveal.md`。
- 竖屏：**只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才做通栏**——宽度占满画布（`x = 0–1080`，左右不留 padding / margin），纵向守主展示区下沿（见 `layouts/layouts.md` 的「通栏素材场景」；带主持人时见 `layouts/layouts.md`）；该 scene 在 `layout.regions` 落盘覆盖素材的内容区。横视频放中上部、竖视频可近全幅；尺寸不匹配改用 `effects/viewport-reveal/viewport-reveal.md`。
- 复杂结构性的信息（表格、流程图等）建议拆到相邻 scene，不要压在视频上。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **真实片段能力蒙太奇**
  - **横屏**
    - 多个真实生成/录屏案例按旁白顺序连续全幅播放，严格保持原比例，每个片段仅在边缘保留一行极短案例/来源标签（不盖主体），片间采用硬切或 `0.2–0.5s` 短溶解（画面动态快时优先硬切），**严禁**为每段叠加缩放旋转或粒子干扰观众判断真实质量；无声素材须明确配音/旁白处理，不伪装同期声。
  - **竖屏**
    - 只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才宽度占满画布（左右不留 padding / margin）、纵向守主展示区下沿（见 `layouts/layouts.md` 的「通栏素材场景」），尺寸不匹配改用 `effects/viewport-reveal/viewport-reveal.md`：横视频放中上部 wide media slab、竖视频近全幅，严格保持原比例连续播放；每段的一行极短案例 / 来源标签改放画面下方外置带（不压主体），不再贴底部边缘；硬切或 `0.2–0.5s` 短溶解、严禁叠加缩放旋转粒子、无声素材须明确配音处理的规则不变。
- **通用摆法（兜底）**
  - **横屏**
    - 视频主体优先，占据内容区大部分面积；文本控制为短标签、关键数字或一句短结论。
    - 只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才左右铺满画布（不留 padding / margin）、上下让出导航栏与字幕条（见 `layouts/layouts.md` 的「全屏素材场景」）；尺寸不匹配改用 `effects/viewport-reveal/viewport-reveal.md`。
    - 文字与视频的比例失衡时，优先减文字而不是缩小视频。
    - 动效与配色：视频自身承担主要运动，外置短标签 `effects/brand-launch/brand-launch.md` 入场即可。overlay 文字用 `--c-chrome-ink`（深底）或 `--c-ink`（浅底），状态标签用真实语义色。
  - **竖屏**
    - 只有能在不超过 `1.2×` 等比 `cover` 放大内铺满的素材才宽度占满画布（左右不留 padding / margin），纵向守主展示区下沿（见 `layouts/layouts.md` 的「通栏素材场景」）；尺寸不匹配改用 `effects/viewport-reveal/viewport-reveal.md`。横视频放上部或中上部的 wide media slab，下面接解释区。
    - 也可做安全的近全幅背景，前景只放极少量 shrink-to-fit 的短 overlay。
    - overlay 只放短标签 / 状态 / 时间点 callout，不放长段文字。
    - 动效与配色（竖屏）：竖屏横视频放中上部 wide media slab、竖视频可近全幅：视频自身承担主要运动，外置短标签 `effects/brand-launch/brand-launch.md` 入场并放画面下方外置带（不压主体），不再贴底部边缘。overlay 文字 `--c-chrome-ink`（深底）或 `--c-ink`（浅底）、状态标签用真实语义色不变。

## 动效候选与应避免

候选：视频承担主要运动，辅以短 label、状态变化、局部 emphasis；视频本身的播放、缩放、滚动就是节奏。

避免：叠加长段 overlay 或持续文字条盖住主体；为视频再套一层与语义无关的装饰动效；把近静止视频当动态素材滥用运动。

## 用色

- 外观全部来自所选主题的 token；overlay 文字用 `--c-chrome-ink`（深底）或 `--c-ink`（浅底），保证与视频画面有足够对比。
- 状态 label 用真实语义色（`--c-info` / `--c-warning` / `--c-danger`），不做装饰性换色。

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
