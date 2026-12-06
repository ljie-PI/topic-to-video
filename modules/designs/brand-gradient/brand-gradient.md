# 设计主题：brand-gradient（品牌暖色渐变）

红粉到浅橙的 135° 暖色海报渐变配高对比纯白卡片与深墨正文；适合产品发布、能力清单与强情绪开场。信息密集的技术拆解页应切换至 `blueprint-sketch`。源自 `v2`（见 `modules/source-scene.md`）。共享基线见 [`../designs.md`](../designs.md)。

---

## 1. 配色

### 1.1 颜色角色

- **暖色海报底**：`#e4546c → #ec7464 → #f4b494` 对角渐变，可叠低速漂移深色柔光团块（见 `motions/bg-drift.md`）。
- **高对比白卡**：正文、指标、勾选行统一落在 `#fcfcfc` 白卡内，避免正文直压渐变损失对比度。
- **直接白字封面**：封面大标题（72–96px）可直接压在渐变上。

### 1.2 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #e4546c;  --c-card: #fcfcfc;  --c-surface: #fce4dc;  --c-border: #e5cfc9;
  --c-ink: #242424;     --c-ink2: #6b4a4a;  --c-muted: #9e7672;
  --c-focus: #c73c56;   --c-focus-tint: #fce4dc;
  --c-info: #3a6899;    --c-warning: #9e6514;  --c-danger: #b53445;
  --c-positive: #2d7854;  --c-positive-solid: #398c64;  --c-positive-tint: #e5f3eb;  --c-positive-text: #1f5a3e;
  --c-highlight: #d97c2b; --c-done: #c73c56;
  --c-chrome: #241c1c;  --c-chrome-ink: #ffffff;  --c-chrome-muted: #c9b5b3;  --c-chrome-active: #f4b494;
  --c-tile0: #fce4dc;   --c-tile1: #f4b494;  --c-tile2: #ec7464;  --c-tile3: #e4546c;  --c-tile4: #8c273b;
  --ground: linear-gradient(135deg, #e4546c 0%, #ec7464 52%, #f4b494 100%);
  --font-sans: "NotoSansSC", sans-serif;
  --font-mono: "IBMPlexMono", "NotoSansSC", monospace;
}
```

---

## 2. 字体

- 标题、正文、屏幕文字与字幕统一使用 `NotoSansSC`，代码、编号、坐标、公式与等宽数字使用 `IBMPlexMono`。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（完整字号阶梯与竖屏缩放见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/brand-gradient-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "brand-gradient-fonts.css",
    "rename": {"Noto Sans SC": "NotoSansSC", "IBM Plex Mono": "IBMPlexMono"},
    "css2_families": ["Noto+Sans+SC:wght@100..900", "IBM+Plex+Mono:wght@400;500;600;700"]
  }
}
```

---

## 3. 背景与形状基线

- 指标卡白底圆角 `16px`、无描边；计时牌近黑底 `#241c1c` + 等宽数字；勾选行白底圆角条 + 左侧 `28px` 强调色圆徽标。
- 若叠加柔和深色光斑（`#3c1c2c`，羽化 `120–200px`），漂移周期保持 `8–15s`（`motions/bg-drift.md`），不喧宾夺主。

## 4. 避免

- 不在渐变底上直接绘制细线框图或暗灰正文；图示必须落入白卡或切换蓝图主题。
- 不在同一页混用暖橙与高饱和蓝作为双强调色。
