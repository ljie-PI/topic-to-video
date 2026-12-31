# 布局

## 可选布局

| layout | 画布（宽×高，px） | 字幕：宽 / 字号 / 最大行数 |
| --- | --- | --- |
| landscape-full | 1920×1080 | 1152 / 34 / 1 |
| landscape-header | 1920×1080 | 1152 / 34 / 1 |
| landscape-presenter | 1920×1080 | 1166 / 36 / 1 |
| landscape-split | 1920×1080 | 1080 / 32 / 1 |
| landscape | 1920×1080 | 1728 / 36 / 1 |
| portrait-3x4-presenter | 1080×1440 | 940 / 36 / 2 |
| portrait-3x4 | 1080×1440 | 940 / 40 / 2 |
| portrait-presenter | 1080×1920 | 940 / 38 / 2 |
| portrait | 1080×1920 | 940 / 42 / 2 |

## 示例

```json
{
  "scene_id": "demo",
  "source_scene_ids": ["scene_1"],
  "begin_s": 0,
  "end_s": 4,
  "template": null,
  "layout": {
    "preset": "landscape",
    "regions": [
      {"id": "ground", "kind": "reserved", "widget": "ground", "rect": {"x": 0, "y": 0, "width": 1920, "height": 1080}},
      {"id": "nav-bar", "kind": "reserved", "widget": "nav-bar", "rect": {"x": 0, "y": 0, "width": 1920, "height": 72}},
      {"id": "header", "kind": "content", "rect": {"x": 96, "y": 100, "width": 1728, "height": 72}},
      {"id": "main", "kind": "content", "rect": {"x": 96, "y": 196, "width": 1728, "height": 764}},
      {"id": "caption-bar", "kind": "reserved", "widget": "caption-bar", "rect": {"x": 0, "y": 1008, "width": 1920, "height": 72}},
      {"id": "caption-text", "kind": "reserved", "widget": "caption-bar", "rect": {"x": 96, "y": 1008, "width": 1728, "height": 72}}
    ],
    "caption": {"width_px": 1728, "font_size_px": 36, "max_lines": 1}
  }
}
```

[composition 基础指令第四部分](../../references/delegation/composition/base-instructions.md#四内容演绎与模板选择)
