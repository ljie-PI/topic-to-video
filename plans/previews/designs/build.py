#!/usr/bin/env python3
"""Build one static 1920x1080 preview page per registered design theme."""
from __future__ import annotations

import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGNS = ROOT / "modules" / "designs"
CSS_BLOCK = re.compile(r"```css\s*:root\s*\{(.*?)\}\s*```", re.S)

PAGES = {}


def page(name: str, *, title: str, kicker: str, lead: str, caption: str, body: str, cls: str = "") -> None:
    PAGES[name] = locals()


def spark(points: str, color: str = "var(--c-focus)") -> str:
    return f'''<svg width="154" height="44" viewBox="0 0 154 44" aria-hidden="true">
      <path d="M2 39H152M2 22H152M2 5H152" stroke="var(--c-border)" stroke-width="1"/>
      <polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>'''


def default_chart() -> str:
    return '''<svg width="100%" height="238" viewBox="0 0 480 238" role="img" aria-label="选择成本下降、理解效率上升的示意图">
      <defs><linearGradient id="default-area" x1="0" y1="0" x2="0" y2="1"><stop stop-color="var(--c-focus)" stop-opacity=".24"/><stop offset="1" stop-color="var(--c-focus)" stop-opacity="0"/></linearGradient></defs>
      <g fill="none" stroke="var(--c-border)" stroke-width="1"><path d="M34 24V194H454"/><path d="M34 66H454M34 108H454M34 150H454" stroke-dasharray="3 6"/></g>
      <path d="M36 168C86 164 106 154 145 143S211 131 250 112S315 102 351 80S413 56 452 38V194H36Z" fill="url(#default-area)"/>
      <path d="M36 168C86 164 106 154 145 143S211 131 250 112S315 102 351 80S413 56 452 38" fill="none" stroke="var(--c-focus)" stroke-width="4" stroke-linecap="round"/>
      <path d="M36 54C105 61 159 82 213 102S332 139 452 164" fill="none" stroke="var(--c-highlight)" stroke-width="2.5" stroke-dasharray="7 7"/>
      <circle cx="351" cy="80" r="7" fill="var(--c-card)" stroke="var(--c-positive)" stroke-width="4"/>
      <text x="34" y="222" fill="var(--c-muted)" font-size="17">功能数量</text><text x="380" y="222" fill="var(--c-muted)" font-size="17">理解效率</text>
      <text x="364" y="30" fill="var(--c-positive)" font-size="18">更清晰</text>
    </svg>'''


page(
    "default",
    title="为什么好产品都在降低选择成本",
    kicker="Editorial notes · 07",
    lead="把复杂留给系统，把清晰留给用户。",
    caption="好的界面不是给用户更多选项，而是让下一步变得显而易见。",
    cls="default-page",
    body=f'''
      <div class="heading-row"><div><div class="kicker">Editorial notes · 07</div><h1>为什么好产品都在降低选择成本</h1><p class="lead">把复杂留给系统，把清晰留给用户。</p></div><div class="edition"><strong>产品观察 / 示例内容</strong>阅读时间 06:24</div></div>
      <div class="content grid-2">
        <section class="card default-thesis">
          <div class="eyebrow">核心论点</div>
          <blockquote>功能越多，越需要一条<em>明确的默认路径</em>。</blockquote>
          <div class="default-points">
            <div class="default-point"><b>01</b><div><strong>先减少判断，再减少点击</strong><span>真正消耗用户的，往往不是操作，而是每次操作前的犹豫。</span></div></div>
            <div class="default-point"><b>02</b><div><strong>默认值是一种产品观点</strong><span>它告诉新用户：大多数人在大多数情况下应该怎样开始。</span></div></div>
            <div class="default-point"><b>03</b><div><strong>把高级选择留给需要的人</strong><span>简单不等于缺少能力，而是能力按理解成本逐步出现。</span></div></div>
          </div>
        </section>
        <div class="default-side">
          <section class="card default-chart"><div class="card-title">理解效率的变化 <span class="tag positive">默认路径</span></div>{default_chart()}<div class="palette"><i class="t0"></i><i class="t1"></i><i class="t2"></i><i class="t3"></i><i class="t4"></i></div></section>
          <section class="card default-summary"><div class="metric"><div class="metric-value positive">−42%</div><div class="metric-label">首次任务前的判断步骤</div></div><div class="metric"><div class="metric-value focus">1 条</div><div class="metric-label">推荐的新手默认路径</div></div></section>
        </div>
      </div>''',
)


repos = [
    ("01", "nova-runtime", "轻量边缘推理运行时", "Rust", "24.8k", "+2,481", "2,34 18,31 34,29 50,30 66,20 82,24 98,14 114,17 132,8 152,5"),
    ("02", "promptmesh", "可观测的 Agent 工作流", "Python", "18.3k", "+1,906", "2,36 18,35 34,28 50,31 66,25 82,19 98,21 114,12 132,13 152,7"),
    ("03", "arcdb", "面向事件分析的嵌入式数据库", "Go", "12.7k", "+1,204", "2,37 18,29 34,32 50,24 66,27 82,18 98,16 114,18 132,9 152,10"),
    ("04", "tilerender", "浏览器里的声明式图形引擎", "TypeScript", "9.6k", "+982", "2,36 18,33 34,34 50,27 66,29 82,24 98,17 114,20 132,11 152,8"),
    ("05", "swiftagent", "本地优先的任务自动化工具", "Kotlin", "7.9k", "+764", "2,35 18,36 34,29 50,30 66,23 82,26 98,19 114,15 132,16 152,9"),
]
repo_rows = "".join(
    f'''<div class="repo-row"><div class="repo-rank number">{rank}</div><div class="repo-name">{name}<small>{desc}</small></div><div class="repo-lang"><i class="lang-dot" style="background:var(--c-tile{(int(rank)%4)+1})"></i>{lang}</div><div class="repo-stars number">★ {stars}<small>本周 {delta}</small></div>{spark(points, "var(--c-positive)" if rank == "01" else "var(--c-focus)")}</div>'''
    for rank, name, desc, lang, stars, delta, points in repos
)
page(
    "github",
    title="GitHub 本周热榜",
    kicker="Open source / Weekly",
    lead="五个正在被开发者快速收藏的仓库。",
    caption="热度只是入口，真正值得关注的是项目解决了什么新问题。",
    cls="github-page",
    body=f'''
      <div class="heading-row"><div><div class="kicker">Open source / Weekly</div><h1>GitHub 本周热榜</h1><p class="lead">五个正在被开发者快速收藏的仓库。</p></div><div class="edition"><strong>DESIGN PREVIEW</strong>示例仓库与数据</div></div>
      <div class="content grid-2" style="grid-template-columns:1.75fr .72fr">
        <section class="card repo-board">{repo_rows}</section>
        <div class="trend-side"><section class="card trend-hero"><div class="eyebrow">本周趋势</div><div class="trend-big number">+38%</div><p class="lead" style="font-size:22px">本地优先与可观测性，成为新项目的共同关键词。</p><span class="tag">开发者工具</span></section><section class="card trend-notes"><div class="card-title" style="margin-top:14px">观察清单</div><div class="list-row"><span class="list-index">A</span><div>更小的部署体积<br><span class="small ink2">从云端回到本地</span></div></div><div class="list-row"><span class="list-index">B</span><div>更清晰的执行轨迹<br><span class="small ink2">Agent 不再只是黑盒</span></div></div><div class="list-row"><span class="list-index">C</span><div>更低的接入成本<br><span class="small ink2">一条命令即可开始</span></div></div></section></div>
      </div>''',
)


products = [
    ("M", "Museboard", "把零散灵感自动整理成可继续创作的故事板。", ["创作工具", "AI"], "1,842", "12 位 maker", True),
    ("F", "Focuslane", "用一条安静的时间线，安排今天真正重要的工作。", ["效率", "日历"], "1,206", "8 位 maker", False),
    ("D", "Draftly", "把访谈录音变成有结构、可编辑的内容草稿。", ["写作", "音频"], "964", "5 位 maker", False),
]
product_cards = "".join(
    f'''<section class="card product-card{' featured' if featured else ''}">{f'<span class="product-ribbon">▲ 今日精选</span>' if featured else ''}<div class="product-logo">{logo}</div><h2 class="product-name">{name}</h2><p class="product-desc">{desc}</p><div class="product-tags">{''.join(f'<span class="tag">{tag}</span>' for tag in tags)}</div><div class="product-bottom"><div class="upvotes number">▲ {votes}<small>UPVOTES</small></div><div class="maker">● {maker}</div></div></section>'''
    for logo, name, desc, tags, votes, maker, featured in products
)
page(
    "producthunt",
    title="今天，哪些新产品正在被讨论？",
    kicker="New products / Daily",
    lead="三个小而清晰的产品，以及它们试图改变的习惯。",
    caption="发布只是开始，真正的答案是用户会不会在明天再次打开它。",
    cls="product-page",
    body=f'''
      <div class="heading-row"><div><div class="kicker">New products / Daily</div><h1>今天，哪些新产品正在被讨论？</h1><p class="lead">三个小而清晰的产品，以及它们试图改变的习惯。</p></div><div class="edition"><strong>PRODUCT DISCOVERY</strong>示例产品 · 非真实榜单</div></div>
      <div class="content product-grid">{product_cards}</div>''',
)




assets = [("全球股票", "+1.8%", 82, False), ("长期国债", "+0.6%", 58, False), ("黄金", "+2.4%", 94, True), ("美元现金", "−0.3%", 34, False), ("大宗商品", "+0.9%", 66, False)]
asset_rows = "".join(
    f'<div class="asset-row{" current" if current else ""}"><span>{name}</span><div class="asset-bar"><i style="width:{width}%"></i></div><span class="number">{value}</span></div>'
    for name, value, width, current in assets
)
page(
    "editorial-paper",
    title="市场不喜欢不确定性，但喜欢重新定价",
    kicker="The weekly review · Markets",
    lead="当旧叙事失效，价格会先于共识发生变化。",
    caption="真正重要的不是这一周涨了多少，而是市场开始用什么逻辑解释世界。",
    cls="editorial-page",
    body=f'''
      <div class="heading-row"><div><div class="kicker">The weekly review · Markets</div><h1>市场不喜欢不确定性，<br>但喜欢重新定价</h1><p class="lead">当旧叙事失效，价格会先于共识发生变化。</p></div><div class="edition"><strong>专题示例 / 非实时数据</strong>COMMENTARY · 06 MIN</div></div>
      <div class="content editorial-layout"><article class="editorial-story"><p class="editorial-deck">价格波动只是表面。更深一层的变化，是投资者开始重新评估增长、通胀与安全资产之间的关系。</p><div class="editorial-columns"><p><strong>01 / 叙事让位于证据。</strong>当宏观信号彼此矛盾，单一故事很难继续解释所有资产。市场开始缩短视野，更重视可以验证的数据。</p><p><strong>02 / 防御不等于退出。</strong>现金、黄金与高质量债券同时受到关注，说明投资者并非单纯悲观，而是在为多种结果保留空间。</p><p><strong>03 / 分散重新有意义。</strong>相关性上升时，表面上的多资产并不必然分散风险。真正需要区分的是收益来源，而不是资产名称。</p><p><strong>结论。</strong>比预测下一次波动更有用的，是检查自己的解释框架：什么证据出现时，你会承认原来的判断已经失效？</p></div></article><aside class="card editorial-board"><div class="eyebrow">本周资产表现 / 示例</div><div class="editorial-score"><div><strong>防御资产</strong><div class="small ink2">相对关注度</div></div><b class="number">72</b></div>{asset_rows}<div class="rule" style="margin:16px 0"></div><div class="small ink2">编辑注：本页仅用于展示专题报道与数据排版的视觉关系。</div></aside></div>''',
)


nodes = [
    ("01", "请求排队", "等待可用批次", "done", 0, 110),
    ("02", "前缀匹配", "查找可复用状态", "done", 20, 20),
    ("03", "KV Cache", "当前讲解节点", "active", 40, 110),
    ("04", "分批调度", "合并计算任务", "", 60, 20),
    ("05", "Token 输出", "流式返回结果", "", 80, 110),
]
node_html = "".join(
    f'<div class="pipe-node {state}" style="left:{left}%;top:{top}px"><span class="pipe-id mono">{idx}</span><b>{title}</b><span>{desc}</span></div>'
    for idx, title, desc, state, left, top in nodes
)
page(
    "blueprint-grid",
    title="一次请求，如何穿过推理系统",
    kicker="System trace / 03 of 05",
    lead="把注意力放在当前正在发生的那一步。",
    caption="复用已经计算过的状态，是降低推理成本的关键一步。",
    cls="blueprint-page",
    body=f'''
      <div class="blueprint-frame"><div class="heading-row"><div><div class="kicker">System trace / 03 of 05</div><h1>一次请求，如何穿过推理系统</h1><p class="lead">把注意力放在当前正在发生的那一步。</p></div><div class="edition"><strong>MECHANISM / LIVE TRACE</strong>示例架构</div></div>
      <div class="blueprint-content"><section class="pipeline-panel"><div class="card-title">请求生命周期 <span class="tag">STEP 03</span></div><div class="pipeline"><svg class="pipe-lines" viewBox="0 0 1000 330" preserveAspectRatio="none"><path d="M92 162L292 72L492 162L692 72L892 162" fill="none" stroke="var(--c-info)" stroke-width="3"/><path d="M92 162L292 72L492 162" fill="none" stroke="var(--c-focus)" stroke-width="5"/><g fill="var(--c-highlight)"><circle cx="292" cy="72" r="6"/><circle cx="492" cy="162" r="8"/></g><path d="M92 250H892" stroke="var(--c-border)" stroke-width="1" stroke-dasharray="5 8"/></svg>{node_html}</div><div class="blueprint-stats"><div class="blueprint-stat"><b class="number">68%</b><span>前缀复用率 / 示例</span></div><div class="blueprint-stat"><b class="number">42 ms</b><span>首 Token 延迟 / 示例</span></div><div class="blueprint-stat"><b class="number">3.1×</b><span>批处理效率 / 示例</span></div></div></section><aside class="blueprint-side"><div class="eyebrow">CURRENT NODE</div><h2>KV Cache</h2><p>历史 Token 的 Key / Value 状态被保留下来。相同前缀再次出现时，不必从头计算。</p><div class="step-list"><div class="step-row done">✓ 请求已进入队列</div><div class="step-row done">✓ 已找到公共前缀</div><div class="step-row current">● 正在复用历史状态</div><div class="step-row">04 等待批次调度</div><div class="step-row">05 等待结果输出</div></div></aside></div></div>''',
)




page(
    "neon-plum",
    title="能力边界，再次被推开",
    kicker="Special event / New release",
    lead="新一代多模态模型，正式发布。",
    caption="真正值得关注的，不只是参数规模，而是复杂任务开始被完整完成。",
    cls="neon-page",
    body='''
      <div class="neon-hero"><svg class="neon-orbit" viewBox="0 0 820 540" aria-hidden="true"><defs><radialGradient id="orb"><stop stop-color="var(--c-focus)" stop-opacity=".3"/><stop offset=".7" stop-color="var(--c-focus)" stop-opacity=".06"/><stop offset="1" stop-color="var(--c-focus)" stop-opacity="0"/></radialGradient></defs><circle cx="460" cy="260" r="230" fill="url(#orb)"/><g fill="none"><ellipse cx="460" cy="260" rx="290" ry="126" stroke="var(--c-border)" stroke-width="2" transform="rotate(-16 460 260)"/><ellipse cx="460" cy="260" rx="240" ry="190" stroke="var(--c-info)" stroke-opacity=".5" stroke-width="1.5" transform="rotate(28 460 260)"/><path d="M98 342C210 90 483 52 742 196S614 507 364 423S22 250 186 134" stroke="var(--c-focus)" stroke-width="3"/></g><g fill="var(--c-focus)"><circle cx="180" cy="186" r="8"/><circle cx="672" cy="192" r="7"/><circle cx="568" cy="421" r="6"/></g><circle cx="460" cy="260" r="62" fill="var(--c-focus-tint)" stroke="var(--c-focus)" stroke-width="2"/><text x="460" y="274" text-anchor="middle" fill="var(--c-ink)" font-size="34" font-weight="650">N / 01</text></svg><div class="neon-statement"><div class="kicker">Special event / New release</div><h1>能力边界，<br>再次被推开</h1><p class="lead">新一代多模态模型，正式发布。<br>从理解信息，到完成一整段任务。</p><span class="tag" style="margin-top:24px">MULTIMODAL · AGENTIC</span></div><div class="neon-metric"><b class="number">3.2<em>×</em></b><span>复杂任务效率提升 / 示例指标</span></div><div class="neon-facts"><div class="neon-fact"><b class="number">1M</b><span>上下文窗口 / 示例</span></div><div class="neon-fact"><b class="number">42</b><span>支持工具类型 / 示例</span></div></div><div class="neon-progress"><i></i><i></i><i></i><i></i><i></i></div></div>''',
)


page(
    "chalkboard-green",
    title="从胜率到仓位：凯利公式到底在说什么",
    kicker="Board notes / Probability",
    lead="不是回答「会不会赢」，而是回答「该下多大」。",
    caption="好的仓位不是让收益最大，而是让你有机会继续参与下一次。",
    cls="chalk-page",
    body='''
      <div class="heading-row"><div><div class="kicker">Board notes / Probability</div><h1>从胜率到仓位：凯利公式到底在说什么</h1><p class="lead">不是回答「会不会赢」，而是回答「该下多大」。</p></div><div class="edition"><strong>原理手推 / 示例</strong>PROBABILITY → POSITION</div></div>
      <div class="content chalk-board"><div class="chalk-layout"><section><div class="chalk-formula mono">f* = (bp − q) / b<small>胜率、赔率与失败概率，共同决定理论仓位</small></div><div class="chalk-defs"><div class="chalk-def"><b>f*</b> — 理论投入比例</div><div class="chalk-def"><b>p</b> — 获胜的概率</div><div class="chalk-def"><b>q</b> — 失败的概率 = 1 − p</div><div class="chalk-def"><b>b</b> — 净赔率</div></div></section><aside class="chalk-example"><h2>代入一个例子</h2><p>胜率 p = 55%</p><p>净赔率 b = 1</p><p>失败概率 q = 45%</p><div class="rule" style="margin:20px 0"></div><p>f* = (1 × .55 − .45) / 1</p><strong class="mono">f* = 10%</strong></aside></div><div class="chalk-takeaway"><b>板书结论 →</b><span>公式给出的是长期理论上限；现实里还要估计误差，所以常见做法不是“满仓凯利”，而是主动降低比例。</span></div></div>''',
)


categories = [
    ("研", "学习研究", "把资料变成可以追问、验证和整理的知识。", "论文阅读 · 概念解释<br>资料汇总 · 来源核查", "12 个工具"),
    ("创", "内容创作", "从一句想法，走到可以编辑的初稿与素材。", "写作助手 · 图像生成<br>音频处理 · 视频草稿", "18 个工具"),
    ("数", "数据分析", "让表格、图表和结论之间建立可追踪的关系。", "表格清洗 · 指标计算<br>可视化 · 异常检查", "9 个工具"),
    ("自", "任务自动化", "把重复步骤串起来，让人只处理关键判断。", "工作流 · 信息监控<br>日程整理 · 工具联动", "15 个工具"),
]
category_cards = "".join(
    f'<section class="pastel-card"><span class="pastel-count number">{count}</span><div class="pastel-icon">{icon}</div><h2>{title}</h2><p>{desc}</p><div class="pastel-examples">{examples}</div></section>'
    for icon, title, desc, examples, count in categories
)
page(
    "pastel-chapter",
    title="AI 工具，不只是聊天机器人",
    kicker="A gentle guide / Chapter 02",
    lead="先按任务分类，再决定哪一种工具值得尝试。",
    caption="分类不是为了记住更多工具，而是为了更快找到适合当前任务的那一种。",
    cls="pastel-page",
    body=f'''
      <div class="heading-row"><div><div class="kicker">A gentle guide / Chapter 02</div><h1>AI 工具，不只是聊天机器人</h1><p class="lead">先按任务分类，再决定哪一种工具值得尝试。</p></div><div class="edition"><strong>入门分类 / 示例地图</strong>04 CATEGORIES</div></div>
      <div class="content pastel-grid">{category_cards}</div>''',
)


def load_theme_style(name: str) -> str:
    doc = DESIGNS / name / f"{name}.md"
    text = doc.read_text(encoding="utf-8")
    match = CSS_BLOCK.search(text)
    if not match:
        raise ValueError(f"{doc}: missing CSS token block")
    declarations = match.group(1).strip()
    declarations = declarations.replace(
        'url("assets/textures/paper.jpg")',
        f'url("../../../modules/designs/{name}/textures/paper.jpg")',
    )
    return ":root {\n" + declarations + "\n}"


def chrome(name: str, section: str) -> str:
    return f'''<header class="chrome"><div class="chrome-brand"><i class="chrome-dot"></i>TOPIC / VIDEO</div><div class="chrome-path">designs / {html.escape(name)}</div><nav class="chrome-nav"><span>{html.escape(section)}</span><span class="active">DESIGN PREVIEW</span><span class="chrome-theme mono">{html.escape(name)}</span></nav></header>'''


def render_page(name: str, spec: dict) -> str:
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=1920, initial-scale=1"><title>{html.escape(name)} · {html.escape(spec['title'])}</title><link rel="stylesheet" href="preview.css"><style>{load_theme_style(name)}</style></head>
<body class="{spec['cls']}">{chrome(name, spec['kicker'])}<main class="stage">{spec['body']}</main><footer class="footer"><i class="caption-mark"></i><span>{html.escape(spec['caption'])}</span><span class="page-number mono">DESIGN STUDY · {html.escape(name)}</span></footer></body></html>'''


def render_index() -> str:
    cards = []
    for name, spec in PAGES.items():
        match = re.search(r"--c-focus:\s*(#[0-9a-fA-F]{6})", load_theme_style(name))
        accent = match.group(1) if match else "#888888"
        cards.append(f'''<article class="card" style="--accent:{accent}"><a class="preview" href="{name}.html" aria-label="打开 {name} 预览"><iframe src="{name}.html" title="{name}" loading="lazy" tabindex="-1"></iframe></a><div class="meta"><div><span class="dot"></span><strong>{name}</strong></div><h2>{html.escape(spec['title'])}</h2><div class="links"><a href="{name}.html">打开页面 ↗</a><a href="shots/{name}.png">查看 PNG ↗</a></div></div></article>''')
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Design themes · Preview gallery</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#17171a;color:#f4f2ee;font-family:"Noto Sans CJK SC",system-ui,sans-serif}}header{{max-width:1560px;margin:auto;padding:56px 30px 32px}}.eyebrow{{color:#aaa5b5;letter-spacing:.15em;font-size:14px}}h1{{margin:10px 0;font-size:42px}}header p{{margin:0;color:#b9b5bd;font-size:18px}}main{{max-width:1560px;margin:auto;padding:0 30px 60px;display:grid;grid-template-columns:repeat(3,1fr);gap:26px}}.card{{overflow:hidden;background:#232327;border:1px solid #38383e;border-radius:14px}}.preview{{display:block;width:100%;aspect-ratio:16/9;overflow:hidden;background:#111;border-top:4px solid var(--accent)}}iframe{{display:block;width:1920px;height:1080px;border:0;transform:scale(.252);transform-origin:0 0;pointer-events:none}}.meta{{padding:18px 20px 20px}}.meta>div:first-child{{display:flex;align-items:center;gap:9px;color:var(--accent);font-family:monospace}}.dot{{width:9px;height:9px;border-radius:50%;background:var(--accent)}}h2{{margin:10px 0 18px;font-size:19px;font-weight:550}}.links{{display:flex;gap:18px}}.links a{{color:#c7c3cc;text-decoration:none;font-size:14px}}.links a:hover{{color:white;text-decoration:underline}}@media(max-width:1200px){{main{{grid-template-columns:repeat(2,1fr)}}}}@media(max-width:760px){{main{{grid-template-columns:1fr}}}}
    </style></head><body><header><div class="eyebrow">TOPIC → VIDEO / DESIGN STUDIES</div><h1>{len(PAGES)} 个主题，{len(PAGES)} 张页面</h1><p>页面直接读取各主题 Markdown 中的 CSS tokens。点击卡片打开 1920×1080 原尺寸版本。</p></header><main>{''.join(cards)}</main></body></html>'''


def main() -> None:
    available = sorted(p.name for p in DESIGNS.iterdir() if p.is_dir())
    missing = sorted(set(available) - set(PAGES))
    extra = sorted(set(PAGES) - set(available))
    if missing or extra:
        raise SystemExit(f"preview/theme mismatch: missing={missing}, extra={extra}")
    for name, spec in PAGES.items():
        (HERE / f"{name}.html").write_text(render_page(name, spec), encoding="utf-8")
        print(f"wrote {name}.html")
    (HERE / "index.html").write_text(render_index(), encoding="utf-8")
    print("wrote index.html")


if __name__ == "__main__":
    main()
