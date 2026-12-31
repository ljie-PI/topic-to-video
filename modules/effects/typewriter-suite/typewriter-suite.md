---
id: typewriter-suite
scope: opening-hook
status: ready
energy: high
runtime: module
helpers: [../shared/kinetic-text.mjs]
tags: [typography, deterministic, opening, t10]
aliases: []
cases:
  - when: "双色光标与离散纠错宣言"
    task: "#25 双色光标与离散纠错宣言"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-25"]
    sources: ["motion-list.md#25", "typewriter-suite.md#default"]
  - when: "离散打错退格重打"
    task: "#30 离散打错退格重打"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-30"]
    sources: ["motion-list.md#30", "typewriter-suite.md#mechanism-30"]
  - when: "多行打字机组合"
    task: "#32 多行打字机组合"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-32"]
    sources: ["motion-list.md#32", "typewriter-suite.md#mechanism-32"]
  - when: "多句双色硬切宣言"
    task: "#54 多句双色硬切宣言"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-54"]
    sources: ["motion-list.md#54", "typewriter-suite.md#mechanism-54"]
summary: "双色光标与离散纠错宣言；覆盖 #25, #30, #32, #54。"
---

# 双色光标与离散纠错宣言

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
| data.keyframes | 八个离散状态 | 按 at 升序 |
| keyframes[].at | 本地秒 | 以旁白锚点替换 |
| keyframes[].accentRange | [start,end) | JS 字符偏移 |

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

## 核心机制与协同接缝
buildDiscreteTyping 按时间反查最后一条 keyframe，文字是状态而不是差量。
默认 MAKE IT RAEL 展示错误，退至 MAKE IT R 后重打 REAL。
每个状态携带 accentRange=[start,end)，强调词与光标同时换色。
blinkHz=1.5 的有限本地时钟生成方波，不依赖浏览器动画时钟。
多行状态用换行字符与 pre-wrap 保留，整句状态保证逆跳复原。
1.65 秒 LESS NOISE 与 2.15 秒 MORE SIGNAL 是双色硬切，不交叉淡化。
传入旁白时间戳时直接替换 keyframes.at，不猜测旁白节奏。
无需 TextPlugin，离散表也能批量粘贴、退格与暂停。

## 可改写原生代码骨架
```js
import { init } from './typewriter-suite.mjs';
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
命令：python scripts/module-catalog.py render-preview typewriter-suite \
  --output plans/effect-renders/typewriter-suite.mp4 \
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

<a id="mechanism-30"></a>
### #30 · 离散打错退格重打
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。

<a id="mechanism-32"></a>
### #32 · 多行打字机组合
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。

<a id="mechanism-54"></a>
### #54 · 多句双色硬切宣言
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。
