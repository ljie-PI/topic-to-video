# Component：product-card（产品身份卡）

产品、repo、paper 或项目的身份卡：名字、一句话定位、关键指标。

## 适用场景和触发信号

- 旁白在介绍一个产品 / repo / paper 的身份：名字、tagline、类别、关键指标。
- 典型信息要素：name、tagline、category、metric。
- 长视频里出现章节切换、「接下来、第 N 部分」时，也可用同一套身份卡形态做章节标题卡。

## 区域尺寸建议

- 身份卡需要足够的字号落差：名字最大（建议 60px 以上），tagline 次之，指标和标签再次。
- 卡内元素多时优先纵向堆叠：标签 → 名字 → tagline → topic / metric → CTA；横屏可名字居左、指标居右。

## 多方案形态（任选其一）

按贴合度优先选具体配方；都不贴合时才用末尾的通用摆法（兜底）。任选一套，禁止堆叠。

- **平台 / 版本 / 入口 chip 行**
  - **横屏**
    - 置于身份卡下方或右侧的 `4–6` 枚小 chip（仅图标宽 `40–48px`，图+文宽 `96–160px`，高 `36–44px`，圆角 `10–12px`，间距 `8–12px`），覆盖四类形态：平台图标行、文字标签（`测试版 · Mac · Windows`）、版本演进（`v3 → v4`，箭头用 `motions/draw-connector.md`）、能力入口行。统一单色 `--c-ink` / `--c-focus`（主角项用 `--c-focus-tint` 底 + `1.5px --c-focus` 描边），同行不混排图标 chip 与长文字 chip；整行 `motions/rise-fade.md` + `motions/stagger-reveal.md`（`0.05–0.07s`）。
  - **竖屏**
    - chip 行移到身份卡正下方并强制换行成两行（每行 `2–3` 枚），仅图标 chip 保持 `40–48px`、图+文 chip 收窄到 `88–140px`；整行左对齐跟随名字左边界，不居中；版本演进这类带箭头的 chip 压成单枚 `v3→v4` 或改为纵向两枚；入场仍用 `motions/rise-fade.md` + `motions/stagger-reveal.md`，错峰拉长到 `0.08–0.1s` 让两行依次落位。
- **通用摆法（兜底）**
  - **横屏**
    - 大号产品卡放主展示区，配一个次要元素（logo 卡、短 metric）在副展示区。
    - 名字太长时自动缩小字号（例如 72px 缩到能放下的尺寸），不换行溢出。
    - 动效与配色：卡面 `motions/rise-fade.md` 入场，次要元素 `motions/stagger-reveal.md` 错峰跟随。名字用 `--c-ink`，eyebrow / 关键词用 `--c-focus`，tagline 用 `--c-ink2`。
  - **竖屏**
    - 纵向堆叠：名字、tagline、指标逐层向下，避免贴顶小字。
    - 指标超过 2 个时只保留最重要的，其余交给相邻 scene。
    - 动效与配色（竖屏）：竖屏把次要元素收成名字下方的纵向堆叠：卡面仍用 `motions/rise-fade.md` 入场，次要元素 `motions/stagger-reveal.md` 错峰可拉长到 `0.08–0.1s` 让各层依次落位。名字 `--c-ink`、eyebrow / 关键词 `--c-focus`、tagline `--c-ink2` 不变。

## 动效候选与应避免

候选：card morph anchor（卡从锚点展开）、anchored expand、surface assemble（卡面逐块拼合）；有品牌资产时可用 Lottie。

避免：没有产品行为的空泛 3D spin；名字和指标同时抢焦点的复合动效。

## 用色

- 通用：`--c-ink` 标题；可挑一个 `--c-focus` 关键词、短 eyebrow 或身份标记；指标数字按主题指标色。
- 各主题只写和通用写法不同的地方：

| 主题 | 身份卡用色 |
| --- | --- |
| default | 无特殊覆盖。 |
| github | eyebrow 按身份用 `--c-focus` / `--c-positive` / `--c-done`；仓库路径用 `--font-mono` + `--c-ink`。 |
| producthunt | 产品名用 `--c-ink`；发布 / 排名 / CTA 文字用 `--c-focus`；`--c-highlight` 只做 upvote 形状和标记；tagline 用 `--c-ink2`。 |

## 已有实现

- `templates/github-trending/project-cover.md`：上榜项目的封面场景，绿色排名标签、仓库路径、一句话介绍、star 数滚动、语言和 Star 按钮。
