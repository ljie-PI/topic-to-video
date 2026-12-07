# 设计主题

设计主题规定全片或场景的静态外观基线：配色、字体、字号、背景、形状与图标风格。

## 选择与落盘契约（`composition/design.json`）

- **在 Phase 8 根据内容选择，默认从库内注册 preset 中选择**：composition agent 读完旁白、叙事规划、素材与 `composition_requests` 后，默认从下表选择与全片内容气质最匹配的注册 preset（无特定专题匹配时选通用的 `default`）。用户在 `composition_requests` 点名注册主题时按作用范围采用（限定到单个 scene 时，全片仍按内容选基线 preset，只在该 scene 根作用域覆盖相应 token 并在 storyboard 记录，不自动传播到其他 scene）；仅当用户在 `composition_requests` 中明确要求库内 preset 无法覆盖的库外视觉风格时，才生成 `custom` design。
- **落盘 `composition/design.json`**：根字段恰好为 `version: 1` / `source` / `preset` / `tokens` / `min_font_px`。`source: "preset"` 时记录注册名，`tokens` 与 `min_font_px` 必须与所选 `<主题>.md` 中的声明完全一致；`source: "custom"` 时 `preset` 为 `null`，仍须写完整共享 tokens 与正整数 `reading` / `ui` 下限（`ui` 不低于 20px）。`fonts` 维护清单不写入该产物。

### 现有主题

| 主题 | 文档 | 气质与适用内容 |
|---|---|---|
| default | `designs/default/default.md` | 暖燕麦棉纸 + 低饱和墨灰与灰薰衣草；内容优先、界面退后的安静编辑风，无特定专题时的通用默认 |
| github | `designs/github/github.md` | 冷灰棉纸 + 低饱和 GitHub 灰、蓝、绿；技术解读、开源仓库与工程页面感 |
| producthunt | `designs/producthunt/producthunt.md` | 粉调亚麻纸 + 低饱和墨蓝、陶土橙与 maker 绿；新产品发布、SaaS 与周榜的温暖对话感 |
| paper-blue | `designs/paper-blue/paper-blue.md` | 40px 浅方格纸 + 深墨 + 工程蓝；论文/系统原理与高密度框线图解（源自 `v1`） |
| brand-gradient | `designs/brand-gradient/brand-gradient.md` | 粉橙暖色对角渐变 + 纯白卡片；产品发布会与强情绪开场清单（源自 `v2`） |
| blueprint-sketch | `designs/blueprint-sketch/blueprint-sketch.md` | 深蓝图纸 + 48px 白网格 + 白色线稿与暖黄编号；结构拆解与硬件清单章节 |
| dark-dev | `designs/dark-dev/dark-dev.md` | 近黑分层面板 + 焦点紫；IDE、渲染器、终端与开发者性能评测（源自 `v3`） |
| cream-orange | `designs/cream-orange/cream-orange.md` | 暖米纸底 + 焦糖橙光晕焦点；官方文档解读、方法论与长文拆解（源自 `v4`） |
| chalkboard-green | `designs/chalkboard-green/chalkboard-green.md` | 深墨绿黑板 + 粉笔白/淡黄；权限边界、风险警示与制度板书章节（源自 `v4`） |
| clay-serif | `designs/clay-serif/clay-serif.md` | 陶土红杂志底 + 高对比白卡；消费级/创作类新功能大众解读（源自 `v5`） |
| pastel-chapter | `designs/pastel-chapter/pastel-chapter.md` | 淡蓝/粉/黄/紫换气底色 + 白卡；章节内容页节奏换气（源自 `v1`/`v4`） |
| signal-white | `designs/signal-white/signal-white.md` | 极简工程白底 + 粗黑标题 + 信号蓝路径；大模型架构与基准报告（源自 `GLM`） |
| blueprint-grid | `designs/blueprint-grid/blueprint-grid.md` | 深蓝 56px 细网格 + 青色主路径 + 明黄焦点标记；门控、KV 缓存与底层机制剖析 |
| editorial-paper | `designs/editorial-paper/editorial-paper.md` | 暖米杂志纸 + 暗红标尺 + 近直角白卡；审美品评、演示打分与横评榜单（源自 `QW`） |
| neon-plum | `designs/neon-plum/neon-plum.md` | 近黑梅紫 + 粉紫轨迹 + 暗红中心微光；大模型发布与训练/推理全链路解析（源自 `MM`） |
| circuit-teal | `designs/circuit-teal/circuit-teal.md` | 深青黑底 + 浅青芯片线框 + 陶土走线；芯片、FPGA/GPU 协同与硬件算力验证（源自 `MM`） |

前三个基础主题共用静态纸纹基底（`textures/paper.jpg`），其余 13 个主题以纯 CSS 背景、网格或渐变实现（不依赖额外大体积贴图文件）；所有 16 个注册主题共享完全一致的 30 个主题变量名与本地打包字体池。widget、参考实现、转场和模板不认识具体颜色和字体，只读下面这套**主题变量**。

## 主题变量约定

### 颜色

| 变量 | 用途 |
|---|---|
| `--c-canvas` | 画布底色（背景贴图下面的底） |
| `--c-card` | 卡片、面板的底 |
| `--c-surface` | 面板标题栏、按钮、分段控件的底 |
| `--c-border` | 边框和分隔线 |
| `--c-ink` | 主文字 |
| `--c-ink2` | 次要文字 |
| `--c-muted` | 只用于大号的弱化数字（34px 以上）或装饰，不承载正文 |
| `--c-focus` | 焦点色：正在讲的东西、链接、当前项 |
| `--c-focus-tint` | 焦点色的浅底：高亮行、小标签 |
| `--c-info` | 信息语义：提示、进行中、中性数据标记 |
| `--c-warning` | 警示语义：延迟、部分完成、风险 |
| `--c-danger` | 危险语义：失败、禁止、破坏性状态 |
| `--c-positive` | 指标和增长的数字 |
| `--c-positive-solid` | 指标色标签的边和圆点 |
| `--c-positive-tint` | 指标色标签的底 |
| `--c-positive-text` | 指标色标签里的文字 |
| `--c-highlight` | 被标记、被收藏的状态（如实心星） |
| `--c-done` | 已完成（如步骤对勾） |
| `--c-chrome` | 界面条：顶部导航栏、底部字幕条 |
| `--c-chrome-ink` | 界面条上的主文字 |
| `--c-chrome-muted` | 界面条上的次要文字 |
| `--c-chrome-active` | 界面条上的当前项标记（如标签下划线） |
| `--c-tile0` … `--c-tile4` | 方格转场的五档颜色，从最浅到最深 |
| `--ground` | 整个画面的背景（贴图、渐变加底色） |

用色原则：中性纸墨承担背景、常规容器和普通内容，每一帧只保留一个由 `--c-focus` 承担的主焦点。语义色（`--c-info` / `--c-warning` / `--c-danger` / `--c-positive`）只表达真实信息语义，优先落在小圆点、关键数字、小徽标或单根细线上，不铺成大面积装饰，同一元素不叠加多种语义色。具体比例由主题规定，不用色相差异替代内容层级。

### 字体

| 变量 | 用途 |
|---|---|
| `--font-sans` | 正文字体栈 |
| `--font-mono` | 代码、文件名用的等宽字体栈 |

## 共享排版、形状与通用元素基线

各注册主题默认继承以下基线，`<主题>.md` 只记录本主题的专属设定与差异：

### 字号阶梯（1920×1080）与字号下限

| 级别 | 字号 / 字重 | 典型用途 |
|---|---|---|
| 特大数字 | 128–150px / 650–700 | 封面核心数字、转场卡片大标签 |
| 开场标题 | 140px / 650，字距 -0.01em | 开场大标题 |
| 大标题 | 72px / 400 + 650 | 封面主名称 / 产品名（过长时自动缩小，最小 36px） |
| 标题 | 56–60px / 600–650 | 页眉行标题、一句话介绍 |
| 小标题 | 44–48px / 550–600 | 标题条名称、转场卡片标题 |
| 强调正文 | 30–36px / 500–600 | 步骤标题、tagline、指标说明 |
| 正文 | 26–28px / 400–500 | 描述、列表文字、标签页（28px / 500–600） |
| 界面小字 | 20–26px / 400–500 | 面板标题栏、按钮、小标签、IDE/终端代码行（须加 `data-text-role="ui"`） |

- **竖屏缩放**：竖屏画布（1080×1920、1080×1440）开场标题、大标题、标题、小标题四档按上表 `× 0.85`（取整到偶数），特大数字收至 `88–104px`；强调正文、正文、界面小字及字号下限不变。
- **数字对齐**：排名、计数、日期、标签等需要逐位对齐的数字一律用等宽数字（`font-variant-numeric: tabular-nums`）。
- **单个元素的尺度上限**：图标 / logo 与指标数字必须与名称 / 说明同框，不得单个元素占满整个区域——
  - 图标 / logo：行内用「所在行字号 × 0.8–0.9」；区域主图形边长 `≤ min(区域短边 × 30%, 160px)`，整片仅一次的封面大 logo `≤ 240px`；
  - 指标数字：字号 `≤ min(阶梯上限, 2.5 × 同框说明字号, 区域高 × 12%)`；封面核心数字只守阶梯上限（横屏 `128–150px`、竖屏 `88–104px`）。
- **字号下限与溢出处理**：`check-composition` 按 `min_font_px.reading` 与 `min_font_px.ui` 检查：界面小字只适用于带 `data-text-role="ui"` 的元素，任何主题（含 custom）`ui` 下限不得低于 **20px**（HyperFrames 对 28px 以下文字报警告时，阅读文字须处理，界面小字可忽略）；字幕字号由各 scene 的 `layout.caption.font_size_px` 决定，不占主题下限。文字放不下时缩小字号，不要溢出；素材说明放在素材外，不压住素材关键区域。

### 纸面、形状、图标与通用元素

- **纸面、透纸双层卡片与几何印刷底纹**：1920×1080 纸纹贴图静态铺满 `#ground`（`center / cover`，竖屏放大裁中间，不平铺），全屏 `#ground` 不铺满屏重网格或满屏饱和色块（唯一满屏色块是方格转场，格子 48px、圆角 9px；药丸圆角统一 999px）。自绘 SVG / Canvas 2D 舞台背景保持 `transparent`，**不在元素内部重复贴 `paper.jpg` 或叠加 `<feTurbulence>` 高频颗粒噪点**（防止重复纹理造成视觉打滑及 H.264 编码涂抹），需要容器、边界或印刷质感时，可按内容选用以下制图工艺；说明文字和简单关系也可以直接排在纸面上，不要求额外增加承载框：
  1. **按需轻框的半透明纸卡**：只有对象确有界面、面板或实体边界时才使用卡片。采用 `84%–90%` 半透明 `--c-card`（如 `color-mix(in srgb, var(--c-card) 86%, transparent)`，不用 `100%` 实色盖死底层 `#ground` 纸纹），配 `1px --c-border` 外框、顶边 `1px` 半透明白内高光（约 `65%–70%` 不透明度）与双层克制纸感轻投影（`0 1px 2px` 近距勾边 + `0 6px 16px` `4%–6%` 墨色微抬升）；结构分区优先使用留白、标题栏或小标记，不默认叠加左侧粗竖条；
  2. **矢量几何印刷底纹**：需要底纹时可在图表、拓扑与流程图内部衬四周径向渐隐（mask fade）的十字准星微点阵；损耗区、余量槽位、旧方案阻塞段或对照底带可用 **45° 细斜线阴影**（SVG `<pattern>` 或 Canvas 斜线填充，`1px` 线宽、`18%–25%` 不透明度的 `--c-border` 或对应语义色），H.264 压缩不糊且具纸本印刷感；
  3. **按需端口与同色低透明渐变**：只在真实连线进出节点的位置加半径 `2.5–3px`、`1px` 描边的外浅内实心端口圆环（port ring）；折线下方、焦点柱体或重点区域可衬同色系低透明线性渐变（`16%–22% → 0%`）；不用重度弥散阴影、毛玻璃模糊、霓虹外发光或高饱和花哨渐变；
  4. **保对比度的主次景深退让**：分步推进时，非当前步骤/已讲完节点通过中性浅底（如半透明 `--c-surface`）、`1px --c-border` 细框、收起抬升投影与 `--c-ink2` 标题来实现视觉退后，**不靠压低整组 `opacity` 把副文案冲淡到 `4.5:1` 对比度以下**；当前激活节点保持 `--c-focus-tint` 浅底、`1.25–1.5px` 焦点描边与轻抬升投影。
- **兼顾 H.264 压缩的精细线宽阶梯与 1:1 `viewBox`**（按视觉层级区分线宽，防 `yuv420p` 编码断线）：
  - **主面板外框**：`1px --c-border`；**主干焦点路径**：`1.5–1.75px --c-focus`（真实异常语义可用对应细线色）；
  - **小节点框、数据柱与标签描边**：`1px --c-border`（激活态 `1.25–1.5px --c-focus`）；有填充的柱体可取消边框；
  - **内部坐标刻度、辅助网格与引导虚线**：`1px --c-border` / `--c-ink2`。
  - **SVG 与 Canvas 2D / Three.js 规范对齐**：所有 SVG 舞台须采用与宿主容器像素宽高 **1:1 对应的 `viewBox`**（如宿主 `W×H` px 则设 `viewBox="0 0 W H"`），或在缩放图元上显式声明 `vector-effect: non-scaling-stroke`，禁止在小 `viewBox` 上画粗描边后再放大导致线条发虚变粗；内联 SVG 的 `fill` / `stroke` / `font-family` 也必须写 `var(--c-*)` / `var(--font-*)`，禁写死 `#hex` 色值；`Canvas 2D` 与 `Three.js` 经 `getComputedStyle` 读取 `:root` 主题变量以严格遵循相同的填充、边框、字体、字号下限与线宽阶梯。
- **面板栏与界面条**：面板顶部标题栏用 `--c-surface`（或 `86%` 半透明 `--c-surface`）底 + 下边 `1px` 线，高 56–60px；界面条用 `--c-chrome` 深色底（横屏顶部导航栏与单行底部字幕条各高 72px、上下对称；竖屏讲解布局顶部导航栏高 88px，右侧显示当前章节、底边是整片进度线，底部双行字幕条高 144px，高度以当前 scene 布局区域为准），主字 `chrome-ink`、次字 `chrome-muted`、当前项下划线 6px `chrome-active`。
- **图标**：16×16 线性图标，`fill: currentColor`，尺寸为所在行字号的 0.8–0.9 倍，颜色跟随文字或真实语义色。
- **高亮行、指标药丸与步骤时间线**：高亮行用 `--c-focus-tint` 底 + 左侧 4px `--c-focus` 竖条，行首编号/排名变焦点色；指标小标签用 `positive-tint` 底 / `positive-solid` 边 / `positive-text` 字（不直接用 `--c-positive` 做标签字），焦点小标签用 `focus-tint` 底 + `focus` 字；步骤时间线与流转路径主干用 `1.25–1.5px` 线串联节点，当前步填 `--c-focus`、已完成步骤回归中性并以小对勾或圆点标记。
- **模板叠加**：模板可在主题 `:root { … }` 之后追加 `:root { … }` 增补或覆盖少量专属变量（如 GitHub 模板把方格换成贡献图绿），不能替换主题语义。

## 单文件主题契约与字体维护（`<主题>.md`）

每个注册主题由 `modules/designs/<主题>/<主题>.md` 单文件同时定义说明与机器配置：

1. **第 1 节唯一 `:root` CSS 代码块**（` ```css :root { … } ``` `）：完整定义共享主题变量，既是复制到工程 `index.html` 的样式，也是脚本提取 `tokens` 的唯一来源。
2. **第 2 节唯一字体与字号配置代码块**（` ```json { … } ``` `）：只放 `min_font_px` 与 `fonts` 两个字段（不含 `tokens` 或字幕字号）：

```json
{
  "min_font_px": {"reading": 26, "ui": 20},
  "fonts": {
    "css_filename": "<主题>-fonts.css",
    "rename": {"Google 家族名": "主题字体别名"},
    "css2_families": ["Family+Name:wght@400;700"]
  }
}
```

仓库已将各主题字体提交在 `resources/fonts/`：每套**字体来源**（`css2_families` + `rename`）只存一份 CSS 于 `resources/fonts/shared/<来源哈希>.css`，声明同一套字体的主题共用这一份，不再按主题各拷一份；安装时仍按各主题自己的 `css_filename` 落盘，所以工程侧 `<link href="assets/fonts/<主题>-fonts.css">` 不变。共用的 WOFF2 存在 `resources/fonts/files/`（按 URL 哈希去重，SIL OFL 1.1 许可在 `resources/fonts/licenses/`）。视频工程安装已提交字体（不联网、不用系统字体）：

```bash
bash scripts/fonts-download.sh <目标目录> --theme modules/designs/<主题>
```

装入工程后在 `index.html` 的 `<head>` 用 `<link rel="stylesheet" href="assets/fonts/<css_filename>">` 引入。按用户要求生成 custom design 时可复用某个现有主题字体包作为资源，但 token 字体名必须匹配实际 CSS，复用字体资源不等于采用该 preset 的视觉设计。

新建主题、更新字体版本或补齐缺失字体时，修改 `<主题>.md` 的 `fonts` 块（`css2_families` 为 Google Fonts css2 `family=` 参数列表，`rename` 为家族名重命名映射，不改名填 `{}`），运行维护命令重新拉取并清理未引用的池文件后提交：

```bash
bash scripts/fonts-download.sh --refresh --theme <主题>
```

`--refresh` 写的是该主题**字体来源**对应的 `resources/fonts/shared/<来源哈希>.css`，所以改动 `css2_families` 或 `rename` 会换一个新键（旧来源的 CSS 若不再被任何主题引用，连同它独占的池文件会在 prune 时清掉）；只改 `css_filename` 不影响共享 CSS，只改安装后的文件名。

## Custom design 配色草案

以下草案仅在用户在 `composition_requests` 中明确要求库外风格、需要生成 custom design 时作为配色参考；它们不是注册 preset，未获用户明确要求时不主动采用。采用时须换算成完整的共享 `--c-*` / `--font-*` / `--ground` token 集合写入 `composition/design.json`，字体须复用仓库已有资源且与实际 CSS 一致（未入库字体名不能直接当作可用依赖）。若将来正式迁入主题目录，按上节写成 `designs/<名>/<名>.md` 并运行 `--refresh` 提交字体。

### Warm Editorial（杂志跨页、精致、新闻感）

```
--bg:        #f6f1e7
--surface:   #fffefb
--overlay:   #ece4d2
--text:      #2c2826
--muted:     #6b5f57
--subtle:    #aaa092
--line:      #c9bfae

--accent-1:  #c8521c   /* terracotta — hero accent */
--accent-2:  #4a6741   /* moss — secondary */
--accent-3:  #8a5a44   /* cocoa — tertiary */
--accent-4:  #d6a634   /* mustard — emphasis */
```

字体建议：serif + sans + mono 三件套（不要混搭两种 sans-serif），实际采用时映射为仓库已入库字体。

### Dark Premium（科技、深邃、高级）

```
--bg:        #0a0e1a
--surface:   #131826
--overlay:   #1c2237
--text:      #e8ecf4
--muted:     #9aa3b8
--subtle:    #5e6884
--line:      #2a3147

--accent-1:  #6366f1   /* indigo — hero */
--accent-2:  #06b6d4   /* cyan — secondary */
--accent-3:  #f59e0b   /* amber — emphasis */
--accent-4:  #ec4899   /* pink — rare CTA */
```

字体建议：无衬线标题/正文 + 等宽代码，实际采用时映射为仓库已入库字体。
