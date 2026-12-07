# 布局：演示与评分重排模式（landscape-demo-review）

支持全宽实机演示与「左演示 + 右评分侧栏」原地重排的评测布局（源自 `QW` S01–S12，见 `modules/source-scene.md`）。所有区域数值与同目录 `landscape-demo-review.json` 严格一一对应。

画布 1920×1080，30 fps。

## 区域

| 区域 | 位置（左, 上） | 尺寸（宽×高） | 放什么 | 由谁填 |
|---|---|---|---|---|
| 背景 | 0, 0 | 1920×1080 | 杂志纸纹或浅色静态背景 | 视频的 `index.html`（`--ground`） |
| 页眉区 | 36, 24 | 1848×60 | 暗红章节号、章节标题与右上项目标识 | 场景内容 |
| 主展示区 | 36, 104 | 1280×872 | 演示浏览器/视频框（全宽演示态可延展占满 `width=1848`）或证据缩略图 | 场景内容 |
| 副展示区 | 1340, 104 | 544×872 | 单项评分板、纵向榜单或点评结论卡（全宽演示态隐藏） | 场景内容 |
| 字幕条 | 96, 1000 | 1728×44 | 底部紧凑短字幕 / 来源条 | widget `caption-bar` |
| 字幕文字区 | 96, 1000 | 1728×44 | 单行短字幕或结论注记 | widget `caption-bar` |

## 双态重排要点

- 实机演示阶段：`main` 容器框从全宽 `x=36, y=104, width=1848, height=872` 满幅播放（`side` 隐藏）；进入评分时通过 `transitions/demo-review-dock/` 平滑缩至 `1280×872` 停靠左侧，同时 `side` 评分纸卡展开。
- 缩放实机录屏必须等比保留画面（多余边以背景色留白），严禁拉伸变形；回顾画廊可将全宽区域平分为 2–4 个等比缩略框（配合 `transitions/recap-gallery/`）。

### 全宽演示态必须同步加宽 `main.rect`

preset 的两个内容区之间留了 `24px` 栏间距：`main` 止于 `x = 1316`，`side` 起于 `x = 1340`。因此 `landscape-demo-review.json` 的 `main ∪ side` **并不连续**，只隐藏 `side` 并不能让全宽帧合法：一个 `x=36, y=104, 1848×872` 的演示框会露出 `x = 1316–1340` 这条 `24px` 竖带，`check-composition` 判 `outside_content_regions` 越界。

凡是包含全宽演示态的 scene，都要在该 scene 的 `layout.regions` 里把 `main` 改成全宽并去掉隐藏的 `side`（检查一律以落盘的 `regions` 为准，不从 preset 名猜坐标）：

```json
{"id": "main", "kind": "content", "rect": {"x": 36, "y": 104, "width": 1848, "height": 872}}
```

- 停靠态（`main` `1280×872` + `side` `544×872`）保持 preset 原样，不要加宽。
- 同一支视频里全宽态与停靠态分属不同视觉 scene 时，各 scene 分别落盘自己的 `regions`；`demo-review-dock` 转场负责两者之间的画面过渡，不改变区域契约。
- 全宽态的 scene 因此与 `landscape-demo-review.json` 不再逐项相同，`storyboard.md` 里要写明原因。

