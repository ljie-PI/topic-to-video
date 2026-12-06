# 设计主题：paper-blue（浅色网格纸 + 蓝）

冷静克制的 40px 方格纸底 + 深墨文字 + 鲜明工程蓝焦点；高密度框线与连线页用网格与描边分层而非色彩堆叠。源自 `v1`（见 `modules/source-scene.md`）。共享变量语义、字号阶梯与通用元素基线见 [`../designs.md`](../designs.md)。

---

## 1. 配色

### 1.1 颜色角色

- **焦点（工程蓝 `#4c6cfc`）**：当前激活卡片、主连线、关键条形与序号徽标。
- **网格纸底**：`#fcfcfc` 底上叠加 40px 极淡 `#f5f5f5` 网格，不承担分隔线功能。
- **无投影层次**：以 `1.5–2px` 描边粗细和浅蓝底区分主次，不用厚阴影。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #fcfcfc;  --c-card: #ffffff;  --c-surface: #f4f4f4;  --c-border: #e4e4e4;
  --c-ink: #242424;     --c-ink2: #595e66;  --c-muted: #8a9099;
  --c-focus: #3b58e8;   --c-focus-tint: #ecf4fc;
  --c-info: #2f66c8;    --c-warning: #9a6700;  --c-danger: #c43d47;
  --c-positive: #2d7a53;  --c-positive-solid: #388e62;  --c-positive-tint: #e6f4ec;  --c-positive-text: #1f5c3d;
  --c-highlight: #a87e28; --c-done: #3c74dc;
  --c-chrome: #1e2024;  --c-chrome-ink: #ffffff;  --c-chrome-muted: #aeb4be;  --c-chrome-active: #7a94ff;
  --c-tile0: #f0f2f6;   --c-tile1: #d9e4fb;  --c-tile2: #a5bff7;  --c-tile3: #6a8cf2;  --c-tile4: #3b58e8;
  --ground: repeating-linear-gradient(0deg, rgba(0, 0, 0, 0.03) 0 1px, transparent 1px 40px), repeating-linear-gradient(90deg, rgba(0, 0, 0, 0.03) 0 1px, transparent 1px 40px), #fcfcfc;
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/paper-blue-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "paper-blue-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 背景与变体

- 40px 方格网对齐画布左上角，全片静止，不随翻页移动。
- 强卡片使用 `2px --c-ink` 描边与 `16px` 圆角；轻卡片使用 `1.5px --c-border` 与 `12px` 圆角；焦点卡用 `--c-focus-tint` 底与 `2px --c-focus` 描边。
- 需要单页深色像素场景或重分隔时，可局部覆盖为深蓝底 `#1c2434`（白字 + `--c-focus` + `1px` 虚线框格），不扩散至全片。

## 4. 避免

- 不把焦点蓝铺满整页背景；未聚焦卡片回归灰阶与细框。
- 不叠加重阴影；层级由描边粗细、留白和浅蓝底完成。
