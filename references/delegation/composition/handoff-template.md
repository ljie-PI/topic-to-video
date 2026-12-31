# Phase 8 分批短 handoff

默认 `--batch global`；单场 `--batch scene --scene-id <id>`；总装 `--batch assemble`。
本模板只消费确定性摘要；不得自行扩展全量阅读链。固定五节便于派发器消费。

```markdown
# composition-handoff — {{topic_name}}

## Coding Agent

{{coding_agent}}
{{coding_model_instruction}}

## Inputs

{{batch_inputs}}

## Outputs

{{batch_outputs}}

## Required References

{{required_references}}

这是发现入口，不是采用清单。候选来自预编译 modules/catalog.json；不用阅读目录正文发现候选。

## Additional Instructions

{{additional_instructions}}
```
