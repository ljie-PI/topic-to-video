# 设计主题：clay-serif（陶土红杂志风）

温暖亲和的陶土红底配高对比纯白圆角卡片与强对比黑白交替标题；适合面向大众受众的功能更新与创作类产品解读。源自 `v5`（见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **陶土红画布 `#cc745c`**：营造温暖杂志感，封面大标题可白/深墨交替落底。
- **纯白圆角卡 `#fcfcfc`**：正文、平台 chips 与功能演示全部落在圆角 `16–20px` 白卡中，带极淡 `0 8px 24px rgba(0,0,0,0.12)` 阴影。
- **强调红/暖黄**：只用于小面积勾选、进度与关键数字。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #cc745c;  --c-card: #fcfcfc;  --c-surface: #f4e6e0;  --c-border: #e3cec6;
  --c-ink: #1e1e1e;     --c-ink2: #5a4a44;  --c-muted: #947e76;
  --c-focus: #b83b27;   --c-focus-tint: #f7dfd8;
  --c-info: #2e6796;    --c-warning: #a36a08;  --c-danger: #b8322a;
  --c-positive: #2d7350;  --c-positive-solid: #3a8761;  --c-positive-tint: #e3f1ea;  --c-positive-text: #1f573b;
  --c-highlight: #d99116; --c-done: #b83b27;
  --c-chrome: #231b19;  --c-chrome-ink: #fcfcfc;  --c-chrome-muted: #c4b2ac;  --c-chrome-active: #ecac3c;
  --c-tile0: #f4c8bc;   --c-tile1: #e09682;  --c-tile2: #cc745c;  --c-tile3: #a85640;  --c-tile4: #703526;
  --ground: linear-gradient(160deg, #cc745c 0%, #c46c54 100%);
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/clay-serif-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "clay-serif-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 排版与形状基线

- 标题区字号 `64–80px`、字重 `700`，封面可用第一行白色 + 第二行 `#1e1e1e` 形成双色呼应；标签行用白色 `22–24px` 粗体。
- 平台 chip 用白底圆角 `10px`，单行 `4–6` 个；编号徽标用 `24px` 实心圆 + 白字。

## 4. 避免

- 不在陶土红底上直接排布深色正文；正文必须置于白卡上保证阅读对比度。
