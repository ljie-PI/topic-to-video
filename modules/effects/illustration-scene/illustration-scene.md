---
id: illustration-scene
family: effects
runtime: document
status: planned
energy: medium
tags: [illustration-scene]
summary: "illustration-scene 场景与使用说明"
---

# Component：illustration-scene（插画 / 蓝图线稿 + 外置标注）

当核心对象具有明确空间结构（机房、机器狗、卫星、硬件架构）但缺乏可读实拍图时，以等距插画、线稿蓝图或 3D 渲染主体搭配外置编号标注呈现。

## 适用场景和触发信号

- 需要解释一个具象物理或空间系统，但照片杂乱、分辨率不足或尚无实拍。
- 强调零件/子系统与外部功能说明的一一对应。

## 区域尺寸建议

- 主体插画占 `main` 宽度 60–70%（居中或偏右），外侧留给编号引线与说明卡（每卡宽 `200–320px`，单屏 `3–6` 个标注）。
- 等距插画统一 `30°` 视角、主体高 `400–600px`；蓝图线稿线宽 `1.5–2px`、内部填充 `6–10%` 透明。

## 横屏与竖屏摆法

- **横屏**：主体居中偏右，外围 3–6 个编号徽标（`24–28px` 圆）+ 折线引线 + 外置标签卡；绝不把标签压在主体关键部位上。
- **竖屏**：主体居上半舞台，外置说明卡在下方按旁白顺序逐条切换，配合主体内对应编号亮起。

## 动效候选与应避免

- **候选**：主体 `effects/effects.md`（或线稿 `effects/effects.md` 描出）→ 标注按旁白逐一出现：`effects/effects.md` 徽标 → `effects/effects.md` 引线 → `effects/effects.md` 标签卡；切焦点时其余局部 `effects/effects.md` 退暗，需要放大剖析时做一次 `scale 1.0→1.12` 停留 `1.5–2s`。
- **避免**：标注挡住主体关键部位；同时点亮全部标注；把插画铺满背景再压一大段正文；做无意义的 3D 持续自转。

## 用色

主体线稿 `--c-ink2` / `--c-border` + `--c-card`；当前标注徽标与引线 `--c-focus`；已讲过标注退至 `--c-muted`。
