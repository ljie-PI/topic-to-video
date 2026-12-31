---
id: hero-counter-burst
scope: opening-hook
status: ready
energy: high
runtime: module
helpers: [../shared/camera.mjs]
tags: [typography, deterministic, opening, t10]
aliases: [hook-counter-burst]
cases:
  - when: "中心发散"
    task: "#24 单一指标暴涨与中心图标扩散"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-24"]
    sources: ["motion-list.md#24", "hero-counter-burst.md#center-expansion"]
  - when: "SVG 图标内部微动"
    task: "#43 单一指标暴涨与中心图标扩散"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-43"]
    sources: ["motion-list.md#43", "hero-counter-burst.md#svg-micro-motion"]
  - when: "数值随计数放大"
    task: "#27 数值随计数放大"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-27"]
    sources: ["motion-list.md#27", "hero-counter-burst.md#mechanism-27"]
  - when: "中心爆发数字开场"
    task: "#53 中心爆发数字开场"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-53"]
    sources: ["motion-list.md#53", "hero-counter-burst.md#mechanism-53"]
  - when: "单一巨型数据"
    task: "#100 单一巨型数据"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-100"]
    sources: ["motion-list.md#100", "hero-counter-burst.md#mechanism-100"]
summary: "单一指标暴涨与中心图标扩散；覆盖 #27, #24, #43, #53, #100。"
---

# 单一指标暴涨与中心图标扩散

## 触发信号与边界
适用于开场重拍、短标题揭晓与单一叙事焦点。
默认文案仅为动效演示，不作为真实产品或统计证据。
禁止在精读法规、密集表格或长段旁白上堆叠本效果。
同一镜头只保留一个视觉主语；字幕交给独立字幕轨。

## 可调参数表
| 参数 | 默认 / 范围 | 约束 |
| --- | --- | --- |
| duration | 3.5s / 建议 3–5s | 本地秒，有限长度 |
| width / height | 1920 / 1080 | 宿主等比缩放 |
| data | 见模块默认值 | 文案由调用方提供 |
| --c-canvas | 主题背景 | 不写品牌色常量 |
| --c-ink / --c-ink2 | 主次文字 | 保证对比度 |
| --c-focus | 强调色 | 只突出焦点 |
| --font-sans | 本地主题字体 | 不请求网络 |
| --font-mono | 等宽字体 | 用于乱码与打字 |
| hero / label | 108–132 / 44px | 大约 2–3× |

### 效果专属参数
| 参数 | 默认 / 范围 | 约束 |
| --- | --- | --- |
| params.startOffset | .4 / 0–.5 | 初始径向位置 |
| data.value | 128 | 有限数值，建议三位以内 |
| data.label | Faster ideas… | 44px 说明 |

## 承重 DOM 与渲染层
```text
#root（固定逻辑画布，overflow hidden）
  style（只作用于 #root 后代）
  .camera（全局空间通道）
    .stack（主标题与说明的排版）
      .hero（核心动画内容）
      .label（44px 可读说明）
  .vignette（若存在，必须是 camera 的兄弟）
```
父层管理排版，子层管理局部变换；一个 transform 通道只有一个所有者。
布局测量在字体就绪后执行，禁止每一帧读取 getBoundingClientRect。
SVG 旋转通过 transform 属性与 viewBox 中心完成，避免 bbox 原点陷阱。
非主题插图也使用实心轮廓，stroke:none 是默认造型契约。

### 图标双 wrapper 的实际承重树
```text
.camera ← 全局 scale
  .icon-pos × 4 ← 目标位置 + x/y 扩散
    .icon-entry ← scale / opacity 弹入
      svg
        .hand ← SVG transform 指针
        .pulse ← 中心缩放
        .flow ← 局部流动
  .stack ← 数字与说明
.vignette ← 镜头外的遮角
```

## 核心机制与协同接缝
Phase 1：内部 hand / pulse / flow 在 0 秒已工作，外层不可见。
Phase 2：icon-entry 独占 scale / opacity，用 back.out(1.7) 弹入。
Phase 3：COUNT_AT=.5、COUNT_DUR=1.25、COUNT_EASE=power3.out 同时驱动数字与扩散。
图标最终坐标先固定，初始位移为 -target * (1 - START_OFFSET)。
START_OFFSET=.4 表示位于中心至目标的 40%，不是剩余 40%。
Phase 4：计数在 1.75 秒结束，2 秒才开始 camera 推镜，保留 .25 秒阅读。
counter 使用固定 300px 数字槽与 tabular-nums；放大 80→120px。
四枚实心 SVG 时钟配指针、脉冲圆点与滑动短条，避免描边。

<a id="center-expansion"></a>
### 中心发散
独立调用 motion #24 时可隐藏中心数字或替换说明，保留该通道时钟。
这一变体沿用同一局部时间，不引入第二个 ticker。
保留 wrapper 分工，避免缩放覆盖位移；数据展示语义由调用方负责。

<a id="svg-micro-motion"></a>
### SVG 图标内部微动
独立调用 motion #43 时可隐藏中心数字或替换说明，保留该通道时钟。
这一变体沿用同一局部时间，不引入第二个 ticker。
保留 wrapper 分工，避免缩放覆盖位移；数据展示语义由调用方负责。

## 可改写原生代码骨架
```js
import { init } from './hero-counter-burst.mjs';
// 先把同名 HTML 的 template 克隆到宿主。
const instance = init(root, {
  params: { width: 1920, height: 1080 },
  data: {},
  duration: 3.5,
  gsap,
});
await instance.ready;
instance.seek(0);
instance.seek(1.1);
instance.seek(0.4); // 逆跳也必须复原
instance.destroy();
```
模块导出 init(root, {params,data,duration,gsap})，不安装全局注册表。
ready 等待 document.fonts.ready 后再测量与组装。
timeline 始终 paused，宿主以局部秒 seek。
destroy 杀死 timeline 并清空 root；提前销毁会阻止 ready 回调继续安装。

## Top 5 翻车点
1. 字体未加载就测量：槽宽错误，ready 必须先等待字体。
2. transform 多主人：位移与入场使用不同 wrapper，不合并。
3. 使用差量更新文字：逆跳无法回退；始终从完整状态或公式重算。
4. 增加 CSS 自动播放：导出逐帧截图与真实时间不同，禁止。
5. 文案超长：缩短文案或明确缩小主标题，不能依赖溢出裁切。

## 数据替换与可访问性
默认 data={} 也能形成完整演示，不要求外部素材。
所有业务文案通过 textContent 写入，不能当作 HTML 插值。
字号落差服从主标题与说明 2–3×，不是网页式微型脚注。
tabular-nums 是数字与混排文字的稳定基础。
保持主标题在 80% title-safe 区内，装饰可以进入 action-safe。
较长语言应先在目标本地字体下测量，必要时缩短句子。

## 验收与复现
测试入口是 tests/test_effects_t10.py 的 require_chrome 浏览器门禁。
命令：python scripts/module-catalog.py render-preview hero-counter-burst \
  --output plans/effect-renders/hero-counter-burst.mp4 \
  --duration 3.0 --fps 30 --size 1920x1080
快速回归使用 duration=1.2、fps=10、size=640x360。
ffprobe_valid、deterministic、non_static、non_blank 必须全部为 true。
正序、逆跳与随机定位不应影响相同时间的像素结果。
视频只放本地 plans/effect-renders，不纳入模块或 git。

## 修改检查表
- [ ] 更改文案后检查最长状态宽度。
- [ ] 更改颜色只覆盖主题 token。
- [ ] 所有时间戳仍位于镜头可见区间。
- [ ] 不导入 CDN，不依赖在线字体。
- [ ] 首帧与末帧都保持有意义的排版。
- [ ] 销毁实例后不留下计时器或事件监听。
- [ ] 扩展动效后重跑真实 MP4 验收。

<a id="mechanism-27"></a>
### #27 · 数值随计数放大
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。

<a id="mechanism-53"></a>
### #53 · 中心爆发数字开场
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。

<a id="mechanism-100"></a>
### #100 · 单一巨型数据
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。
