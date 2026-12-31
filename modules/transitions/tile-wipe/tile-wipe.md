---
id: tile-wipe
family: transitions
runtime: module
status: verified
energy: medium
tags: [tile-wipe]
cases:
  - when: "motion-list #75"
    task: "origin: 'center' 从中心按距离波纹覆盖再溶解；省略预告卡，不需要章节预告文字。"
    requires: [outgoing, incoming]
    avoid: "Continuous reading"
    aliases: ["motion-75"]
    sources: ["motion-list.md#75"]
summary: "tile-wipe 场景与使用说明"
---

# 转场：tile-wipe（方格转场）

**用在两个场景交接处**：切点前约 0.45 秒，方格从起点（默认人物笔记本）向外一圈圈点亮；在切点时刻完全盖住画面遮蔽新旧场景切换，期间可在中央亮出下一段预告卡片（如“#1 某某项目”）；切点后约 0.55 秒，方格收回起点露出新场景。方格从顶部导航栏和底部字幕条下方穿过，两条界面栏始终可见。

**转场本身没有任何具体内容**：
- 切点和卡片文字在拼视频时传入。
- 方格颜色读主题的 `--c-tile0`–`--c-tile4`，卡片配色和字体也都读主题变量。

这一类视频想让方格带特定含义时，由模板覆盖方格颜色。比如 `github-trending` 模板把方格换成贡献图的绿色。

## 文件

- `transitions/tile-wipe/tile-wipe.md`：本文档。
- `transitions/tile-wipe/tile-wipe.html`：静态标记和样式。
- `transitions/tile-wipe/tile-wipe.mjs`：导出 `init`（接口见 `modules.md` 的「模块初始化接口」）。

## 依赖（来自设计主题，视频的 `index.html` 必须提供）

| 变量 | 用在哪里 |
|---|---|
| `--c-tile0` … `--c-tile4` | 方格五档颜色 |
| `--c-card` | 方格缝隙后面的底板、卡片底 |
| `--c-border` | 卡片边框和分隔线 |
| `--c-ink` / `--c-ink2` | 卡片大标签 / 附加信息 |
| `--c-focus` | 卡片标题 |
| `--c-positive` | 附加信息里的强调数字 |
| `--font-sans` | 字体 |

## 安装

1. 把 `transitions/tile-wipe/` 整目录复制到视频工程的 `transitions/tile-wipe/`，并保留相邻 `transitions/shared/` 工具目录。
2. 在根节点加挂载点：
   - `data-composition-id="tile-wipe"`，`data-composition-src="transitions/tile-wipe/tile-wipe.html"`；
   - `data-start="0"`，时长为整片；
   - `style="z-index: 10"`：在场景之上，在界面条和人物之下。
3. 在工程里调 `init`：传入参数和切点数据，拿到暂停的 timeline 后按局部秒 seek。接线示例见 `modules.md` 的「模块初始化接口」。

## 参数（`init` 的 `params`）

| 参数 | 默认 | 说明 |
|---|---|---|
| `width`, `height` | 挂载根节点宽高（回退 `1920, 1080`） | 画布铺格宽高，单位 px。正常挂载在全画布宿主上时自动读取宿主尺寸，也可显式覆盖 |
| `region` | 省略（全画布） | 可选局部区域 `{ x, y, width, height }` 或 `[x, y, width, height]`：只在指定矩形内铺格、裁切底板并避开外部常驻区域（如只盖 `main` 区，不盖侧栏/主持人和上下界面条） |
| `left`, `right`, `top`, `bottom` | `0`, `width`, `72`, `height` | 铺设的上下左右边界，单位 px（传 `region` 时以 `region` 为准）；`top` 默认取导航栏区下沿，`bottom` 取底部字幕条区上沿 |
| `originX`, `originY` | 1504, 968（传 `region` 时取区域右下 78%/88%） | 方格扩散的起点，单位 px：人物区左上角 + `0.5 × 边长`、`+ 0.775 × 边长`（竖屏取值见 `layouts/portrait-presenter.md`） |
| `cardX`, `cardY` | 240, 410（传 `region` 时取区域 12%/38%） | 预告卡片左上角，单位 px。内置卡片（150px 大标签 + 单行标题）按 1920px 横屏尺寸设计；1080px 竖屏画布或窄局部区域建议省略 `cuts[].label` 只做纯方格转场，若出卡须减小 `cardX`（如 `70`）并控制文案长度以免横向越界 |
| `data` | `"cuts"` | 工程数据（`window.VIDEO`）里哪个键是切点，adapter 取出后作为 `init` 的 `data` |

## 数据（`init` 的 `data`，工程里通常来自 `window.VIDEO.cuts`）

```js
cuts: [
  { at: 20.7,                       // 切点，视频秒（本转场常驻挂在 0 秒，即局部秒）；等于下一个场景的 data-start
    label: "#1",                    // 卡片左侧的大字；不填就不出卡片，只有方格
    title: "storytold / ",          // 标题（常规字重）
    emphasis: "artcraft",           // 接在标题后面的加粗部分
    meta: [                         // 标题下的一行附加信息，每项可带：
      { dot: "#dea584", text: "Rust" },          //   dot：前面的小色点
      { strong: "+20,267", text: "star 本周" },  //   strong：强调数字（指标色）
    ] },
]
```

## 时间线

| 时间 | 发生什么 |
|---|---|
| `at - 0.45` | 方格开始点亮 |
| `at` | 完全盖住画面 |
| `at - 0.03` 到 `at + 0.45` | 卡片显示 |
| `at + 0.55` | 方格开始收回起点，约 0.4 秒收完 |

## 配合其他模块

- 新场景开头约 0.55 秒被方格盖着，所以场景里第一个元素最好在 0.55 秒之后出现。
- 导航栏的下划线在 `at - 0.1` 秒开始移动，正好在盖住期间完成，`tabs[].at` 用同一个时间就行。
- 人物在切点前约 0.85 秒开始打字（`presenter.typing`），看起来就像方格是从他的笔记本里冒出来的。

## T16 变体

origin: 'center' 从中心按距离波纹覆盖再溶解；省略预告卡，不需要章节预告文字。
