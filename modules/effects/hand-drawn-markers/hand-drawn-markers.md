---
id: hand-drawn-markers
scope: intra-scene
status: verified
energy: moderate
runtime: module
helpers: [markers.mjs]
tags: [highlighter, circle, burst, underline, frame]
summary: 实测关键词几何后依次展示五种实心手绘强调。
cases:
  - when: 旁白需要highlighter局部强调
    task: 用highlighter引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [highlighter]
    sources: [motion-list]
  - when: 旁白需要circle局部强调
    task: 用circle引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [circle]
    sources: [motion-list]
  - when: 旁白需要burst局部强调
    task: 用burst引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [burst]
    sources: [motion-list]
  - when: 旁白需要underline局部强调
    task: 用underline引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [underline]
    sources: [motion-list]
  - when: 旁白需要frame局部强调
    task: 用frame引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [frame]
    sources: [motion-list]
---

# 手绘关键词标注

## 1. 触发信号与边界
旁白说“注意这里”“确认”“关键数字”时可使用。
这是局部观察提示，不是跨场转场，也不是常驻字幕。
默认数据明确标为 illustrative，不代表真实财报或审批结果。
条款精读保留平视布局，不加旋转、不截断关键文字。

## 2. 参数与主题契约
| 参数 | 默认 | 范围 / 作用 |
|---|---|---|
| duration | 3.5 | 局部秒，必须大于 0 |
| params.variant | 逐个展示 | highlighter, circle, burst, underline, frame |
| params.seed | 19 | 固定整数，初始化一次 |
| --c-canvas | 主题 | 整幅背景 |
| --c-ink | 主题 | 标题与指针 |
| --c-ink2 | 主题 | 解释性文字 |
| --c-muted | 主题 | 辅助信息 |
| --c-focus | 主题 | 强调色与粒子 |
| --font-sans | 主题 | 正文与按钮 |
| --font-mono | 主题 | 眉题和页脚 |
| --action-depth | 主题 | 按压底影深度 |
| --action-radius | 主题 | 实心按钮圆角 |
| --action-shadow-color | 主题 | 底影填充色 |
| --c-positive-solid | 主题 | 完成状态填充色 |

## 3. 承重 DOM 与通道所有权
```text
#root                  固定 1920 × 1080，无 transform
├─ .eyebrow             静态眉题
├─ h1                   静态标题
├─ 内容层               负责可读文案，不负责运动
├─ 叠加层               绝对坐标，pointer-events:none
│  ├─ 目标图形           自己独占 scale 通道
│  └─ 反馈图形           自己独占位移与透明度
└─ footer               示例声明与辅助说明
```
父层不叠加 GSAP transform，避免子层坐标被重复变换。
浏览器舞台缩放由宿主处理，测量时除回舞台缩放因子。
所有图形无 CSS border，所有可见 SVG 路径 stroke:none。

## 4. 核心机制与协同接缝
初始化创建 paused timeline；不注册任何窗口全局时间线。
ready 等待 document.fonts.ready 后才测量文字或按钮。
测量仅在 setup 发生，seek 不调用布局测量。
正文的五个 data-word 是唯一定位锚点。
data.title 可替换标题，data.words 数组可替换五个关键词。
先写入文案，再统一读取五个 getBoundingClientRect。
位置公式：x=(word.left-root.left)*scaleX。
高度与宽度同样乘以舞台反缩放因子。
每个矩形向外扩展，避免粗笔覆盖文字笔画。
复用 addHandDrawnMarker 生成固定种子抖动中心线。
荧光笔原生就是填充多边形，保持其不规则外沿。
其余中心线 setup 时按约 3px 间距采样。
沿相邻采样点切线求单位法向量。
两侧点为 p ± normal*3，反向拼接得到实心 ribbon。
把 helper 的中心线移出 DOM，所有可见填充轮廓 stroke 为 none。
可见填充轮廓而非描边，双笔粗框也保留两笔轮廓。
时间进度 p=clamp((t-at)/draw,0,1)。
userSpaceOnUse SVG clipPath 的矩形宽度逐渐擦入实心轮廓。
at=.25+i*.48，draw=.38，五次强调顺序明确。
最后一笔 2.55 秒完成，剩余时间保持可读定格。
highlighter 使用 .24 填充透明度，其余为不透明实心轮廓。
文字层位于笔迹之上，保持阅读优先。
variant 指定单一变体时，五个目标使用同一种标记。

## 5. 可改写原生代码骨架
```js
import { init } from './hand-drawn-markers.mjs';
// 先把相邻 HTML 的静态 template 克隆到宿主。
const instance = init(root, {
  params: { seed: 29 },
  data: {},
  duration: 3.5,
  gsap,
});
await instance.ready;
// 每帧传局部秒，必须同时驱动 seek 的显式状态恢复。
instance.seek(0);
instance.seek(1.5);
instance.seek(0);
// 场景卸载后不再调用 seek。
instance.destroy();
```
返回 timeline 供宿主观察，但最终状态以 seek(t) 为准。
destroy 杀死 timeline 并清空 root 子节点。
ready 完成前销毁会阻止后续异步 DOM 创建。
模块不安装事件监听器、ticker、定时器或外部网络请求。

## 6. Top 5 翻车点与验证
1. 字体未加载就测量：必须 await ready，不能缓存回退字体尺寸。
2. 反向只倒放 tween：显式 seek 必须重写波纹、透明度与裁切。
3. 把定位和缩放写在同一父层：父层定位，子图形缩放。
4. 把随机数放在逐帧函数：只允许 setup 固定种子预采样。
5. 未给完成态阅读时间：末尾至少保留 .2 秒静止段。

### 交付与验证记录
浏览器测试：tests/test_effects_t09.py。
测试涵盖顺序、反向和乱序 seek：DOM 完全一致，SVG AA 边缘允许微小像素误差。
初始帧复查确保无波纹、粒子或未开始笔迹残留。
销毁测试检查 root 不再保留子节点。
真实视频：plans/effect-renders/hand-drawn-markers.mp4。
统一通过 module-catalog.py render-preview 渲染。
交付尺寸为 1920×1080，帧率为 30fps。
ffprobe_valid、deterministic、non_static、non_blank 必须全部为 true。
视频仅为本地产物，不加入 Git。
