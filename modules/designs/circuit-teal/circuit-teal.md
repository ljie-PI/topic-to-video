# 设计主题：circuit-teal（深青电路验证）

深青黑底、浅青芯片线框、陶土色电路走线与高对比白字验证规格；接近硬件实验室的工程质感，用于芯片、FPGA/GPU 协同与硬件算力剖析。源自 `MM` S19–S22（见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **深青黑底 `#07181d`**：极淡背景方格，明显弱于前景电路走线。
- **浅青线框 + 陶土走线**：芯片与焊盘用浅青 `#82ced0` 线框，信号总线用陶土色 `#d78c7d`（`--c-highlight`）与浅青区分。
- **白色验证结论**：核心频率、向量规模与逐比特一致结论使用粗白或浅青大字。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #07181d;  --c-card: #0e2930;  --c-surface: #153940;  --c-border: #39636a;
  --c-ink: #e9f2f1;     --c-ink2: #98b4b1;  --c-muted: #668582;
  --c-focus: #82ced0;   --c-focus-tint: #153c42;
  --c-info: #82ced0;    --c-warning: #f0bc72;  --c-danger: #ed8c82;
  --c-positive: #74d2aa;  --c-positive-solid: #5ac096;  --c-positive-tint: #11382e;  --c-positive-text: #aef0d2;
  --c-highlight: #d78c7d; --c-done: #74d2aa;
  --c-chrome: #0a1318;  --c-chrome-ink: #e9f2f1;  --c-chrome-muted: #8ea9a6;  --c-chrome-active: #82ced0;
  --c-tile0: #163d45;   --c-tile1: #103138;  --c-tile2: #0c262c;  --c-tile3: #07181d;  --c-tile4: #040e12;
  --ground: repeating-linear-gradient(0deg, rgba(130, 206, 208, 0.05) 0 1px, transparent 1px 48px), repeating-linear-gradient(90deg, rgba(130, 206, 208, 0.05) 0 1px, transparent 1px 48px), #07181d;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/circuit-teal-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "circuit-teal-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 硬件绘图规范

- 芯片直角或 `4–8px` 小圆角，焊盘以规律短矩形排布，丝印与端口名全部采用 `IBMPlexMono`。
- 信号沿真实端口走线单向或闭环推进，拒绝无端口乱飞光线。

## 4. 避免

- 不引入与硬件机制无关的赛博朋克多色霓虹；不让芯片图形与大号结论数字同时抢占视觉重心。
