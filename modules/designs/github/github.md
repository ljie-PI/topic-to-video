# 设计主题：github（纸本）

冷灰棉纸配低饱和 GitHub 灰与蓝，状态色只作微小点缀，干净的技术页面与开发者工具感；适合开源仓库、代码、终端与协作流程类选题。GitHub 专属品牌元素（Octocat 标志、语言色点、仓库卡片、Star 按钮、贡献图配色等）归模板，不放进本主题。共享变量语义、字号阶梯、纸面与通用元素基线见 [`../designs.md`](../designs.md)。

背景贴图在 `designs/github/textures/`（默认冷灰棉纸 `paper.jpg`，变体淡灰绿石板 `slate.jpg`，均 1920×1080），使用时复制到视频工程的 `assets/textures/`。主题变量代码见 1.4，字体与字号配置见第 2 节。

---

## 1. 配色

### 1.1 颜色角色

- **主焦点（蓝）**：正在讲的内容、当前步骤、主路径、链接与关键高亮，统一使用 `--c-focus` / `--c-focus-tint`。
- **中性完成态**：讲完的内容回归无框中性浅底与 `--c-ink2` 文字，只用极小对勾或圆点辅助识别，不再铺紫色框。
- **点缀语义色**：绿只用于关键增长数字或成功小标记；黄只用于收藏、警示等小状态；红只用于真实失败或风险的小标记与单根细线。点缀色不承载整张卡片边框或大面积底色，同一帧最多出现一种。

配比以 **90% 中性纸墨 / 8% 蓝色主焦点 / 不超过 2% 点缀色**为目检指导；它是面积与层级的近似约束，不要求逐像素统计。

### 1.2 对比度

- 正文（26px 及以下）对背景至少 4.5:1；大字、图标、粗线至少 3:1。
- `--c-muted`（约 3.4:1）只用于 34px 以上数字；`--c-warning`（纸上 4.6:1，卡片上 4.9:1）可承载正文；`--c-highlight`（约 3.1:1）只做形状、图标和大号短字，不承载正文；`--c-chrome-muted` 约 4.8:1。

### 1.3 变体

- **slate（淡石板）**：底色 `#D4DDD7`，背景 `textures/slate.jpg`（带粉笔灰与擦痕）；`ink #1F2A25`、`ink2 #4F5E57`、`focus #2A6B88`、`positive #2D7646`、`chrome #2C3A34`、`chrome-active #F0B56A`，方格从 `#E3E9E4` 到 `#2A6B88`。

### 1.4 变量代码（复制到视频 `index.html` 的 `:root`）

```css
:root {
  --c-canvas: #f2f4f6;  --c-card: #fbfcfd;  --c-surface: #f3f5f7;  --c-border: #d3d9df;
  --c-ink: #22272e;     --c-ink2: #57606a;  --c-muted: #818a94;
  --c-focus: #2f6aa8;   --c-focus-tint: #e6eef7;
  --c-info: #0969da;    --c-warning: #986400;  --c-danger: #cf2230;
  --c-positive: #337a4c;  --c-positive-solid: #3d8757;  --c-positive-tint: #e4f0e8;  --c-positive-text: #24563a;
  --c-highlight: #a88831; --c-done: #6f5bb5;
  --c-chrome: #262b31;  --c-chrome-ink: #f6f8fa;  --c-chrome-muted: #9aa3ad;  --c-chrome-active: #e08a73;
  --cb-bg: var(--c-chrome); --cb-border: none; --cb-shadow: none;
  --nb-bg: var(--c-chrome); --nb-border-bottom: none; --nb-shadow: none;
  --el-radius: 10px; --el-border: none; --el-shadow: none;
  --c-tile0: #e4e8ec;   --c-tile1: #c9d6e3;  --c-tile2: #9db4cc;  --c-tile3: #6f92b5;  --c-tile4: #2f6aa8;
  --ground: url("assets/textures/paper.jpg") center / cover, #f2f4f6;
  --font-sans: "Noto Sans", "Noto Sans SC", sans-serif;
  --font-mono: "Noto Sans Mono", "Noto Sans SC", monospace;
}
```

---

## 2. 字体

- 只用 Noto Sans 家族：英文和数字用 `Noto Sans`，中文回落到 `Noto Sans SC`，代码和文件名用 `Noto Sans Mono`。
- 字重：正文与说明 400，标签、编号与刻度 400–500，节点标题与强调文字 550–600，大标题 600–650，核心数字通常不超过 700。
- 中文正文行高约 1.35，可用 `0.01em` 的轻微字距增加呼吸感；不通过缩小字号换取轻盈。
- **字号下限**：阅读文字不小于 26px，界面小字不小于 20px；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定（阶梯与缩放规则见 [`../designs.md`](../designs.md)）。
- 安装本主题字体后，在 `index.html` 的 `<head>` 引入 `<link rel="stylesheet" href="assets/fonts/github-fonts.css">`（安装与维护见 [`../designs.md`](../designs.md)）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "github-fonts.css",
    "rename": {},
    "css2_families": [
      "Noto+Sans:wdth,wght@62.5..100,100..900",
      "Noto+Sans+SC:wght@100..900",
      "Noto+Sans+Mono:wdth,wght@62.5..100,100..900"
    ]
  }
}
```

---

## 3. 背景与质感

冷灰棉纸 `textures/paper.jpg` 的生成参数也是其他纸感主题重新生成色版时的基准：

- 底色 `#F2F4F6`；低频斑驳约 300px 尺度、亮度 ±9；细纸齿 2–6px 尺度、±5；
- 约 5200 根淡短纤维（长 5–40px，不透明度 2.5%–7.5%，深纤维偏冷灰 `#96A0AC`）与约 500 个细杂点；
- 四角压暗约 12 级亮度，暗部偏灰蓝；最后叠加 ±2.5 颗粒（兼防 H.264 色带），输出 1920×1080 JPEG（q2）。底纹仅在 #ground，实心无边框造型与 1:1 像素 `viewBox` 遵循 [`../designs.md`](../designs.md)。

---

## 4. 造型与排字语义规则

- 正文极净裸排；重点是饱满深色实心终端块与浅灰无框功能面，10px 圆角，以实心行选区、块光标和彩色小药丸指示焦点，不套边框。
- 真实界面与代码证据保留原貌；图标优先实心剪影，数字等宽对齐。
- 顶栏干净锐利；只有可点击控件用短促按压反馈，代码选区不是按钮。
- 标题/正文 1.6×–2.2×，数字/标签 2.0×–3.0×，不靠小字号制造技术感。
