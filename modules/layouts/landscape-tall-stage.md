# 布局：横屏超高舞台发布模式（landscape-tall-stage）

超高主舞台深度解析与发布布局（不绑定特定配色，可配任意浅/深主题）：超高主舞台 + 底部宽幅纯文本字幕 + 底部独立分段章节进度区（源自 `MM` 全片，见 `modules/source-scene.md`）。所有区域数值与同目录 `landscape-tall-stage.json` 严格一一对应。

画布 1920×1080，30 fps。

## 区域

| 区域 | 位置（左, 上） | 尺寸（宽×高） | 放什么 | 由谁填 |
|---|---|---|---|---|
| 背景 | 0, 0 | 1920×1080 | 近黑梅紫 / 深青底色与中心柔和环境微光 | 视频的 `index.html`（`--ground`） |
| 主展示区 | 48, 42 | 1824×856 | 超大型号、芯片、基准表、路由/显存图解或价格列 | 场景内容 |
| 字幕条 | 240, 918 | 1440×50 | 底部纯文本单行字幕外框（底部 `y=994..1080` 可由场景绘制独立章节进度条） | widget `caption-bar` |
| 字幕文字区 | 240, 918 | 1440×50 | 单行纯文本字幕，水平居中（最大宽 1440px） | widget `caption-bar` |

## 底部章节进度区说明

- 字幕区下方 `y = 994–1080`（`1920×86`）保留给可选的分段章节进度条（参见 `components/chrome/caption-and-progress.md` 方案 C），主舞台内容底边不得越过 `y = 898`（与字幕之间至少留 `20px` 呼吸间距）。
- `main` 可自由拆成 2–4 列或居中放大留白，不必强行塞满。

### 启用进度条前必须先落盘 `footer` 内容区

本 preset 的 `landscape-tall-stage.json` **没有**声明 `y = 994–1080` 这条区域（`main` 止于 `y = 898`，`caption-bar` / `caption-text` 止于 `y = 968`）。`check-composition` 的 `outside_content_regions` 一律以 **scene-config 里实际落盘的 `regions`** 为准，因此**任何画在这条带子里的进度条都必须先在该 scene 的 `layout.regions` 里显式补一个内容区**，否则会被判为越界：

```json
{"id": "footer", "kind": "content", "rect": {"x": 0, "y": 994, "width": 1920, "height": 86}}
```

- 只在真正画进度条的 scene 里加这条；不用进度条的 scene 保持 preset 原样即可。
- 借用 preset 名的同时增补 `regions` 是允许的（preset 只是可借用项，检查不看 preset 名猜坐标），但该 scene 的 `regions` 因此与 `landscape-tall-stage.json` 不再逐项相同，`storyboard.md` 里要写明原因。
- 进度条本体仍须完全落在上述 `footer` 矩形内；`y = 968–994` 是字幕条与进度区之间的留白，不要放内容。

