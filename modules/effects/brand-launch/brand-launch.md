---
id: brand-launch
family: effects
kind: effects
layer: effects
scope: pack
runtime: recipe
status: ready
energy: [high]
tags: [brand, product, launch, montage]
aliases: [品牌发布, 产品发布, '#16']
summary: '15–30s 品牌产品快节奏发布片：官网核验真实素材、强节奏推进与产品证据揭晓。'
requires: [real_screenshot]
helpers: []
files: []
cases:
  - when: '15–30s 高能量品牌产品发布，需要真实产品证据与节奏推进'
    task: '产品亮相、能力证据与品牌收束'
    requires: [real_screenshot]
    avoid: '长篇原理解释或无法核验产品素材'
    aliases: [产品发布]
    sources: ['#16']
---

# #16 品牌产品发布片（体裁包）

适用于 15–30s，明确 high 能量而非长篇讲原理。仅为选型 pack：没有 JSON 与固化场景代码，**不得注册进 video_contract.available_templates**。

## 素材真实性先行

从品牌官网/官方产品页核验产品名、外观、logo、卖点和当前版本；记录来源 URL 与核验日期。使用真实产品图、官方片段或真实界面，保留原比例与功能事实，不生成虚假界面或凭空写性能指标。用户必用素材先分配到场；离线 logo 经安装工具获取，不把主题品牌色当产品证据。

## 节拍与段落（按真实配音/cue 调整）

- 0–3s：单一产品轮廓或关键动作形成钩子，不先堆卖点。
- 3–10s：产品亮相与核心能力，用真实截图焦点揭晓；强拍给明确状态变化。
- 10–22s：2–3 个短证据镜头，匹配剪辑接续形状/方向；每镜只讲一个卖点，保留足够阅读窗口。
- 22–30s：回到完整产品和官方名称；CTA 仅在用户要求且链接已核验时出现。

15s 版本压缩镜头数量，不加速配音或把字缩小。无旁白字卡可参考 shared/principles.md 的 #31 估时；有旁白必须用真实时间窗。

## 推荐 effects 组合（候选而非必选）

B 对每个子场独立查 catalog：产品物证优先 focus-callout，真实数据增长可选 chart-build，流程能力可选 flow-path，连接生态可选 topology-graph。每场最多 1 个主效果 + 1 个解决不同问题的局部技巧，真实产品本身足够清楚时不加效果。pack 子场景算主配方，不叠第二套完整场景。转场只连接既有动作与视觉锚点，不能掩盖证据不足。
