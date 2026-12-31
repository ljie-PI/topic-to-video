# 设计主题

设计主题规定全片静态外观：颜色、字体、字号、背景与造型；不规定动效。

## 选择与落盘契约（`composition/design.json`）

Phase 8 读完旁白、素材、叙事规划与 `composition_requests` 后按内容选注册 preset，无专类匹配时选 `default`。用户点名主题时按作用范围采用，单场覆盖须记录 storyboard，不传播全片。仅用户明确要求库外视觉风格时采用 `custom`。

产物根字段恰好为 `version: 1`、`source`、`preset`、`tokens`、`min_font_px`。preset 的 tokens 与字号下限必须匹配主题文档；兼容仅含原 30 token 的旧产物（已有值仍须匹配）。custom 的 preset 为 null，包含全部必选 token，字号下限为正整数，ui 至少 20px。字体维护配置不写入产物。

| 主题 | 文档 | 造型身份与适用内容 |
|---|---|---|
| default | `designs/default/default.md` | 燕麦编辑：柔色块与短宽字下高亮；通用讲解评论 |
| producthunt | `designs/producthunt/producthunt.md` | 暖商积木：实心文本块与黑色硬底影；发布、榜单、增长 |
| editorial-paper | `designs/editorial-paper/editorial-paper.md` | 杂志刊物：裸排、粗标尺、印章与旁注；横评专题 |
| pastel-chapter | `designs/pastel-chapter/pastel-chapter.md` | 糖果胶囊：白胶囊与饱满色块；分类科普 |
| github | `designs/github/github.md` | 现代开发者：终端块、功能面与块光标；开源代码 |
| neon-plum | `designs/neon-plum/neon-plum.md` | 暗场舞台：大色块、主角字与遮罩切面；发布快讯 |
| blueprint-grid | `designs/blueprint-grid/blueprint-grid.md` | 工程架构：实心功能块与负形通道；系统机制 |
| chalkboard-green | `designs/chalkboard-green/chalkboard-green.md` | 手推黑板：直排板书与反白带；论文推导 |

## 主题变量约定

保留原 30 个 token 的语义，其中 25 个必选，5 个 tile 可选。未知变量（如 `--c-accent`、`--cb-bgg`）严格报错。

| 必选变量 | 用途 |
|---|---|
| `--c-canvas` / `--c-card` / `--c-surface` | 画布 / 面板 / 功能面底色 |
| `--c-border` | 有独立语义的边界与分隔，不是自动描边 |
| `--c-ink` / `--c-ink2` | 主字 / 次字 |
| `--c-muted` | 仅 34px 以上弱化数字或装饰，不承载正文 |
| `--c-focus` / `--c-focus-tint` | 当前焦点 / 焦点浅底 |
| `--c-info` / `--c-warning` / `--c-danger` | 信息 / 警示 / 失败 |
| `--c-positive` / `--c-positive-solid` / `--c-positive-tint` / `--c-positive-text` | 增长数字 / 标记 / 标签底 / 标签字 |
| `--c-highlight` / `--c-done` | 标记 / 完成 |
| `--c-chrome` / `--c-chrome-ink` / `--c-chrome-muted` / `--c-chrome-active` | 顶底栏默认底 / 主字 / 次字 / 当前标记 |
| `--ground` | 整片背景（纹理、渐变与底色） |
| `--font-sans` / `--font-mono` | 正文 / 代码标识符字体栈 |

中性色承担普通信息，每帧一个主焦点，语义色只表达真实信息，不以色相代替层级。

### 可选扩展造型变量白名单

不改变上述核心 token 语义；扩展变量按语义角色选择性消费，不自动套给全屏元素。

| 角色 | 可选变量 |
|---|---|
| 方格转场 | `--c-tile0`～`--c-tile4`：缺省由 `tile-wipe` 派生 |
| 字幕栏 | `--cb-bg`、`--cb-border`、`--cb-radius`、`--cb-shadow` |
| 导航栏 | `--nb-bg`、`--nb-border-bottom`、`--nb-shadow` |
| 元素与重点块 | `--el-radius`、`--el-shadow`、`--el-border`、`--el-rule` |
| 可点击/受力控件 | `--action-depth`、`--action-radius`、`--action-shadow-color` |

未声明扩展时字幕栏回退 `--c-chrome` / none / 0px / none，导航栏回退 `--c-chrome` / none / none。文字始终用对应 chrome ink，浅色底或透明底须核对实际合成背景，对比度至少 4.5:1。

## 共享排版、形状与通用元素基线

### 字号阶梯（1920×1080）与字号下限

- 正文 26–28px / 400–500；强调正文 30–36px；小标题 44–48px；标题 56–60px；大标题约 72px。常规标题与正文比例 **1.6×–2.2×**，不机械叠用所有档位。
- 普通核心数字与同框标签比例 **2.0×–3.0×**，等宽数字 `font-variant-numeric: tabular-nums`。单点震撼数字与普通指标解耦：**120–136px 配 36–44px 说明**，不配 26px 蚂蚁字。竖屏大数字 88–104px，标题约横屏 ×0.85，正文下限不变。
- 阅读下限读取 `min_font_px.reading`；界面小字须标记 `data-text-role="ui"`，读取 `min_font_px.ui` 且不得低于 20px。字幕读取 scene 的 `layout.caption.font_size_px`，不占主题字号下限。
- 图标与 logo 随行字号约 0.8–0.9 倍，区域主图形不超过区域短边 30% 或 160px，封面一次大 logo 可至 240px；不抢说明文字。溢出先精简与重排，不能缩至下限以下。

### 实心无边框图形（Solid Borderless）

- **默认不透明实心无边框**：SVG 用 `fill` + `stroke="none"`，Canvas 纯填充，HTML 容器 `border: 0`；图标优先实心剪影。节点、数据柱、状态块和标签不自动附带 1px 外框、端口小圆环、顶边白高光、斜线或弥散投影。
- 纸纹、粉笔擦痕、工程网格等主题底纹只留在 `#ground`；元素内部不重复纸纹、噪声或假毛玻璃。主题的硬底影是重点块/受力控件的专属语义，不是全屏通用装饰。
- **线仅在有独立语义时绘制**：数据走势、地图路线、标注引线、坐标标尺、推导括号保留简洁实线与实心端点。SVG viewBox 与宿主尺寸 1:1，或显式 non-scaling-stroke；Canvas 从 getComputedStyle 读取主题色。不得以描边给所有形状“补清晰度”。
- 真实界面截图、原始图表与第三方品牌资产保持原貌，不强制改成主题形状。

### 四种语义角色

1. **常规正文**：默认裸排或极净布局，用留白、对齐与字重组织，不全员盒子。
2. **重点结论/标题块**：仅这些位置承载主题差异造型（短宽带、硬底影、印章、胶囊、切面等）。
3. **真实证据**：干净承托，保留原图和原界面，不抢戏、不遮挡关键信息。
4. **可点击/受力控件**：仅有交互/受力语义者使用 action 变量，按压时位移并缩短底影，释放复原；普通论据块不伪装按钮。

非当前内容靠中性面、留白与次级字重退让，不压低整组 opacity 破坏 4.5:1 文字对比度。顶底栏不预设死黑；高度、位置与单双行由当前 layout 决定。

## 单文件主题契约与字体维护（`<主题>.md`）

每套主题只有一个 `:root` CSS 代码块作为 tokens 来源（完整必选核心，可带白名单扩展），与一个 JSON 配置块，JSON 恰含 `min_font_px` 与 `fonts`。fonts 字段为 `css_filename`、`rename`、`css2_families`。字体与字号配置块不可删除。

字体 CSS 在 `resources/fonts/shared/<来源哈希>.css` 去重，WOFF2 在 `resources/fonts/files/`，许可证在 `resources/fonts/licenses/`。安装离线字体：

```bash
bash scripts/fonts-download.sh <目标目录> --theme modules/designs/<主题>
```

工程 head 引入 `assets/fonts/<主题>-fonts.css`。custom 可复用现有字体资源，token 字体名必须与实际 CSS 一致，不联网依赖或使用未打包字体。维护字体来源后运行并提交变更：

```bash
bash scripts/fonts-download.sh --refresh --theme <主题>
```

模板可在主题后覆盖少量已有语义变量，不得替换语义或引入未知 design token。
