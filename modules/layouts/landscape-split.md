# landscape-split

画布 1920×1080

## 区域

| 区域 | kind | 位置（左, 上） | 尺寸（宽×高） |
| --- | --- | --- | --- |
| ground | reserved | 0, 0 | 1920×1080 |
| header | content | 48, 42 | 1824×72 |
| main | content | 48, 136 | 1320×760 |
| side | content | 1400, 136 | 472×760 |
| caption-bar | reserved | 420, 966 | 1080×54 |
| caption-text | reserved | 420, 966 | 1080×54 |

可选 footer 进度条必须显式落盘 regions。同场单变双主体应优先连续 main 区内重排。
仅在两栏长时间同时核对时使用。全宽态必须合并 main 并移除 side，否则 24px 栏缝会触发 outside_content_regions。
