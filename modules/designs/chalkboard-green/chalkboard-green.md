# 设计主题：chalkboard-green（黑板绿板书）

深墨绿黑板底 + 粉笔白字 + 淡黄/珊瑚粉笔标记，板书与手推的教学感；适合论文、原理讲解、公式推导与经验复盘类选题；暗场里底最亮，长段连续讲解不刺眼。

---

## 1. 配色

### 1.1 颜色角色

- **黑板绿底 `#2c443c`**：带克制木色外框（可选 `24–32px` `#6c4424` 边框或内框线）与微弱擦痕质感。
- **粉笔白 `#f2f2ec`**：替代刺眼纯白，板书直排；推导括号与指向箭头才用简洁实线与实心端点。
- **粉笔黄/珊瑚**：`#e4dc94` 表允许/要点，`#e4a48c` 表拒绝/警示。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #2c443c;  --c-card: #344e45;  --c-surface: #253831;  --c-border: #607c72;
  --c-ink: #f2f2ec;     --c-ink2: #c4d2c8;  --c-muted: #8fa598;
  --c-focus: #e4dc94;   --c-focus-tint: #3e594f;
  --c-info: #9fd3db;    --c-warning: #e4dc94;  --c-danger: #e89f88;
  --c-positive: #9be0b5;  --c-positive-solid: #7cc99a;  --c-positive-tint: #23473a;  --c-positive-text: #c7f2d7;
  --c-highlight: #e4dc94; --c-done: #9be0b5;
  --c-chrome: #1a2420;  --c-chrome-ink: #f2f2ec;  --c-chrome-muted: #9eb0a6;  --c-chrome-active: #e4dc94;
  --cb-bg: transparent; --cb-border: none; --cb-shadow: none;
  --nb-bg: transparent; --nb-border-bottom: none; --nb-shadow: none;
  --el-radius: 0px; --el-border: none; --el-shadow: none;
  --c-tile0: #3d5b50;   --c-tile1: #344e45;  --c-tile2: #2c443c;  --c-tile3: #22352f;  --c-tile4: #182621;
  --ground: radial-gradient(ellipse at 50% 45%, #324d44 0%, #2c443c 68%, #233630 100%);
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/chalkboard-green-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "chalkboard-green-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 造型与排字语义规则

- 正文无盒子板书直排，重点用实心淡黄/粉白反白高亮带，带上配深墨绿字；不默认粉笔框，不为文字添加外框。
- 顶部章节编号与关键词导航，墨绿无底浮字字幕；粉笔擦痕仅在 #ground。整章保持语气一致。
- 真实证据原貌干净承托，可点击控件才有轻按压反馈，推导式不是按钮。
- 标题/正文 1.6×–2.2×，数字/标签 2.0×–3.0×，板书注释同样遵循阅读下限。

## 4. 避免

- 真实截图与原始图表保留原貌，不为迁就板书风格重绘证据。
- 不用纯白 `#ffffff` 或 `1px` 尖硬工业细线。
