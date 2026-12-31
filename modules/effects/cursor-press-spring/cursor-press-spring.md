---
id: cursor-press-spring
scope: intra-scene
status: verified
energy: moderate
runtime: module
helpers: [markers.mjs]
tags: [ripple, press, spring-burst]
summary: 单次光标靠近、同步压缩与弹簧释放，支持固定种子光爆。
cases:
  - when: 旁白需要ripple局部强调
    task: 用ripple引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [ripple]
    sources: [motion-list]
  - when: 旁白需要press局部强调
    task: 用press引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [press]
    sources: [motion-list]
  - when: 旁白需要spring-burst局部强调
    task: 用spring-burst引导观察已存在的目标
    requires: [可读内容, 已加载主题字体]
    avoid: [虚构证据, 密集重复强调]
    aliases: [spring-burst]
    sources: [motion-list]
---

# 光标按压与释放反馈

## 1. 触发信号与边界
旁白说“注意这里”“确认”“关键数字”时可使用。
这是局部观察提示，不是跨场转场，也不是常驻字幕。
默认数据明确标为 illustrative，不代表真实财报或审批结果。
条款精读保留平视布局，不加旋转、不截断关键文字。

## 2. 参数与主题契约
| 参数 | 默认 | 范围 / 作用 |
|---|---|---|
| duration | 3 | 局部秒，必须大于 0 |
| params.variant | spring-burst | ripple, press, spring-burst |
| params.seed | 29 | 固定整数，初始化一次 |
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
data.label 与 data.doneLabel 替换操作前后文字。
params.pressAt 默认 1.05 秒，限定在可释放的时长内。
pressDuration=.18 秒，release=pressAt+.18。
复用 addCursorClickRipple 创建光标、波纹及压缩结构。
光标移动使用 smoothstep，首尾速度归零。
press 阶段线性从 1 缩至 .9；光标和按钮共享同一数值。
release 阶段使用 back.out(1.6) 的闭式多项式。
令 q=r-1；B(r)=1+2.6q³+1.6q²。
scale=.9+.1B(r)，初值恰好衔接 .9。
恢复在 .35 秒完成，此后保持 scale=1。
--rest-depth 捕获继承底影，避免自引用 CSS 变量。
当前底影=restDepth*(1-(1-scale)*7)。
释放瞬间切换到 --c-positive-solid，逆跳会还原焦点色。
波纹为单个实心圆盘，不是空心边框。
波纹透明度=.35*sin(πu)，u 在 .6 秒内从 0 到 1。
释放前和包络结束后透明度与缩放明确设为 0。
ripple 与 press 档保持克制，仅有单次波纹和同步按压。
spring-burst 档额外生成 18 个实心圆点。
createPrng 仅在 setup 消耗，seek 不消费随机序列。
粒子位置由固定角度、距离与局部时间直接求值。
粒子在 .7 秒后完全归零，不依赖上一帧积分。

## 5. 可改写原生代码骨架
```js
import { init } from './cursor-press-spring.mjs';
// 先把相邻 HTML 的静态 template 克隆到宿主。
const instance = init(root, {
  params: { seed: 29 },
  data: {},
  duration: 3,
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
测试涵盖顺序、反向和乱序 seek 的像素一致性。
初始帧复查确保无波纹、粒子或未开始笔迹残留。
销毁测试检查 root 不再保留子节点。
真实视频：plans/effect-renders/cursor-press-spring.mp4。
统一通过 module-catalog.py render-preview 渲染。
交付尺寸为 1920×1080，帧率为 30fps。
ffprobe_valid、deterministic、non_static、non_blank 必须全部为 true。
视频仅为本地产物，不加入 Git。
