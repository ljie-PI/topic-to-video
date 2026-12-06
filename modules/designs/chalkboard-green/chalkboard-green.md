# 设计主题：chalkboard-green（黑板绿板书）

深墨绿黑板底 + 粉笔白字 + 淡黄/珊瑚粉笔标记；适合在讲解风险、权限边界、安全规则或核心忠告时整章切入。源自 `v4` 权限章节（见 `modules/source-scene.md`）。

---

## 1. 配色

### 1.1 颜色角色

- **黑板绿底 `#2c443c`**：带克制木色外框（可选 `24–32px` `#6c4424` 边框或内框线）与微弱擦痕质感。
- **粉笔白 `#f2f2ec`**：替代刺眼纯白，框图与箭头用 `2–3px` 略圆端点线条。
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

## 3. 版式建议

- 顶部保留章节编号与关键词导航，主体放 2–3 个简洁粉笔框 + 指向箭头，每框一行结论 + 一行短注。
- 整章使用以维持语气统一，避免单页突然闪回白底。

## 4. 避免

- 不在黑板面上直接粘贴高对比写实截图（与板书质感冲突，应改为线稿或概念卡片）。
- 不用纯白 `#ffffff` 或 `1px` 尖硬工业细线。
