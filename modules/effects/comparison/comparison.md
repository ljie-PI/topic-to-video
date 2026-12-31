---
id: "comparison"
scope: "scene"
status: "verified"
runtime: "module"
energy: ["calm", "moderate"]
helpers: []
tags: ["media", "offline", "deterministic"]
cases: [{"when": "Same scale. Clear difference.", "task": "两个及以上素材按时间或同屏排列比较：同屏放得下且可读就并排，放不下就逐个 / 分组过。", "avoid": "不可压小关键证据；不使用装饰性描边或无限运动", "requires": ["本地归档素材或明确标注的示意数据"], "aliases": ["comparison"], "sources": []}]
summary: "Same scale. Clear difference."
---
# Component：comparison（多素材对比）

两个及以上素材按时间或同屏排列比较：同屏放得下且可读就并排，放不下就逐个 / 分组过。

## 适用场景和触发信号

- 恰好两个需要同等比较的素材，且同屏能满足可读性 → 同屏对比（pair）。
- 三个及以上素材，或两个素材同屏不可读 → 按时间逐个 / 分组比较（sequence）。
- 旁白出现「相比、对比、before / after、旧方案 / 新方案、vs」；`material-catalog.json` 中素材 `layout_affordance` 含 `"comparison_pair"` 或 `"comparison_sequence"`。

## 区域尺寸建议

- 同屏对比时两个素材保持统一高度或统一可读尺度，各自宽度等比；任何一个素材缩到不可读就改 sequence。
- sequence 一次只突出一个或少量一组素材；不默认三等分或小宫格。
- 同屏不可读时的优先处理：分时 → 拆 scene，而不是继续压小。

## 横屏摆法

- pair：左右并排最常见，共享同一基线；上下排列适合一高一矮的两张图。
- sequence：carousel / 分时轮换，必要时拆成多个 scene，每个 scene 用自己的主呈现（media-first、video-first 等）。

## 竖屏摆法

- pair：优先上下排列；左右窄列在竖屏里通常不可读。
- sequence：一次一个，纵向全幅展示单个素材。

## 动效候选与应避免

候选：mirrored reveal（两侧对称入场）、shared-axis 同步运动、同步 scrub、FLIP 位置交换；sequence 用分页、carousel、固定锚点轮换。

避免：两侧无因果关系的相反方向乱飞；两个素材保持不对等的可读权重；把两个素材压小硬塞同屏。

## 用色

- 外观全部来自所选主题的 token；两个对比侧建议共享同一套中性色，差异用 marker 或实心底表达，不给某一侧铺大面积 accent。
- 各主题的写法见 `effects/benchmark-review/benchmark-review.md`，其中的对比矩阵用色同样适用于素材对比。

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
