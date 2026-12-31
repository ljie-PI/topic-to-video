---
id: text-depth-3d
scope: opening-hook
status: ready
energy: high
runtime: module
helpers: []
tags: [typography, deterministic, opening, t10]
aliases: []
cases:
  - when: "递减透明立体堆叠与遮罩主标题"
    task: "#19 递减透明立体堆叠与遮罩主标题"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading, unsupported-claims]
    aliases: ["motion-19"]
    sources: ["motion-list.md#19", "text-depth-3d.md#default"]
  - when: "主视觉大字动态排版"
    task: "#95 主视觉大字动态排版"
    requires: [short-copy, local-timeline]
    avoid: [dense-reading]
    aliases: ["motion-95"]
    sources: ["motion-list.md#95", "text-depth-3d.md#mechanism-95"]
summary: "递减透明立体堆叠与遮罩主标题；覆盖 #19, #95。"
---

# 递减透明立体堆叠与遮罩主标题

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
| params.layers | 7 / 3–12 | 整数层数 |
| params.dx / dy | 3 / 3px | 同向偏移 |
| data.text | BEYOND THE FLAT | 建议单行短标题 |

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
从后至前创建 N 层相同文本，前层最后绘制且为主语义文本。
层索引 i 的最终偏移为 (i*dx,i*dy)，默认 dx=dy=3px。
背层透明度 max(.12,.8-i*.09)，前层保持完全不透明。
层数限制在 3–12，默认七层；过多层会让字间缝隙消失。
每层延迟 (N-1-i)*.045 秒，后层先入场，前层最后落稳。
进入进度 p 经 1-(1-p)^3 缓动，控制偏移增长与 65px 下落。
同一进度驱动 inset 右侧遮罩擦除，形成 Mask Reveal。
背层 aria-hidden 避免重复朗读，文本使用 900 字重。

## 可改写原生代码骨架
```js
import { init } from './text-depth-3d.mjs';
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
命令：python scripts/module-catalog.py render-preview text-depth-3d \
  --output plans/effect-renders/text-depth-3d.mp4 \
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

<a id="mechanism-95"></a>
### #95 · 主视觉大字动态排版
沿用本模块的局部时间与默认演示数据，调用方只替换对应文本或参数。
