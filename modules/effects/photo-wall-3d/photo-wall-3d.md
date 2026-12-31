---
id: photo-wall-3d
scope: scene
status: verified
energy: [moderate]
runtime: module
helpers: [deterministic.mjs]
tags: [native, local-time, solid, t13]
cases:
  - when: "倾斜照片与界面瀑布流"
    task: "#13 倾斜照片与界面瀑布流"
    requires: [local-timeline, reviewed-copy]
    avoid: "无依据的证据展示与长文本精读"
    aliases: [motion-13, photo-wall-3d]
    sources: ["motion-list.md#13", "photo-wall-3d.md#motion-13"]
summary: "倾斜照片与界面瀑布流；离线确定性原生模块。"
---

# 倾斜照片与界面瀑布流

## 触发信号与边界
适合素材概览，不适合精读条款；内置卡片只是多色实心示意界面。
演示数据用于说明机制，不代表事实、用户行为或统计结果。
真实素材需由上游归档并核对授权，禁止临时联网替换。
旁白没有对应语义时，不因视觉热闹而添加本效果。

## 可调参数表
| 参数 | 默认与范围 | 约束 |
| --- | --- | --- |
| duration | 3秒；建议3–8秒 | 宿主传入局部秒 |
| stage | 1920×1080 | 宿主等比缩放 |
| data / params | cards: 本地卡片标题；params.speeds / directions: 每列速度与方向 | 输入只作显示，不执行 |
| --c-canvas | 主题背景 | 实心填充 |
| --c-ink | 主题主文字 | 保证对比度 |
| --c-ink2 | 主题次级色 | 次级实心结构 |
| --c-focus | 主题强调 | 不写品牌色常量 |
| --font-sans | 本地无衬线 | 禁止网络字体 |
| --font-mono | 本地等宽 | 数字开启tabular-nums |
| element count | 默认演示规模 | 大数据在setup裁剪 |
| easing | 局部闭式函数 | 不依赖ticker |
| scale limit | 宿主1倍 | 不自动推镜 |

## 承重 DOM 与渲染分层树
```text
root: 固定舞台、裁切与主题继承
  heading: 静态叙事标题
  mask > wall > column > card > bar
  caption: 示意性质说明
```
root不承担相机transform，防止裁切边界跟着内容漂移。
每个运动节点只有一个驱动写transform。
文案包装层与运动包装层分离，防止字号变化影响运动公式。
装饰图形统一stroke:none，不以细边框制造结构。
默认实心填色，层次来自面积、留白与主题色对比。
字幕由宿主单独提供，不把本模块标题当作常驻字幕。

## 核心机制与协同接缝
<a id="motion-13"></a>
### 数学与时间
每列重复四卡周期，offset = positiveModulo(t * speed * direction, 1056)。
倾斜由wall独占；每列只拥有translateY。顶部底部mask保持在倾斜外层。
局部秒先夹紧到[0,duration]，再计算归一化p。
所有像素结果由当前t与输入数据唯一决定。
从终点倒跳到起点也必须完整覆盖上一次状态。
不使用历史帧速度积分，不累积位移或随机游走。
周期性运动只在有限模块时长内有效。
终点后宿主停止调用，不创建常驻后台动画。

### 初始化时机
init同步返回实例并创建paused GSAP timeline。
可直接seek驱动闭式通道，timeline保持暂停，不启动ticker。
setup等待document.fonts.ready，尺寸相关内容只在此阶段测量。
标题跑马灯单份宽度在字体ready后getBoundingClientRect一次。
聊天行高度也只在字体ready后读取一次，播放不逐帧强制布局。
无尺寸依赖的SVG与刻度直接使用设计空间常量。
宿主需await instance.ready后截图或渲染。
若ready之前destroy，异步回调不应再修改节点。

### 叙事与组合
先校准真实旁白锚点，再调速度和阅读保持时间。
同一拍只让一个主体承担叙事焦点。
开场当前主体完整，不为下一拍内容留下空槽。
结尾保留可读状态，不强制加入CTA。
背景、标题、装饰与主体沿用同一主题token。
场景进入与退出由外部转场处理，模块不接管全局镜头。
过渡时不要让两套驱动同时写同一节点transform。
缺少真实素材时明确保留示意标识。

## 可改写原生代码骨架
```js
import { init } from './photo-wall-3d.mjs';
// 宿主从同名html的template克隆DOM后调用。
const instance = init(root, {
  params: {},
  data: {},
  duration: 3,
  gsap,
});
await instance.ready;
instance.seek(0);
instance.seek(2.4);
instance.seek(.3); // 不依赖先前播放历史
instance.destroy();
```
源码同目录html与mjs是可运行实现，不需要构建器。
不请求CDN，不创建外部站点iframe，不发送显示文案。
无额外音轨；音频由宿主已有混音负责。
销毁时kill局部timeline并清空root，重复销毁无副作用。
不要把实例注册到全局动画表或共享可变状态。

## Top 5 翻车点
1. 反向seek残留：每次必须重写所有时间相关属性。
2. 字体未就绪：截图早于ready会导致测量与换行错误。
3. transform争用：相机、列运动和局部主体分层拥有通道。
4. 证据误读：示意文案不能冒充聊天记录、采访或真实产品输出。
5. 裁切与密度：先检查完整主体，再提高数量、速度或倾角。

## 自动化与交付
执行tests/test_effects_t13.py，使用require_chrome环境。
低清测试为1.2秒、10fps、640×360真实H.264编码。
高清交付为3秒、30fps、1920×1080。
检查ffprobe_valid、deterministic、non_static、non_blank全为true。
倒跳与乱序跳转必须回到同一像素结果。
交付路径plans/effect-renders/photo-wall-3d.mp4，视频不加入Git。
人工复核颜色对比、示意标记、主体边界与运动连续性。
