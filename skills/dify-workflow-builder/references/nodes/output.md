# Output Nodes

Terminal nodes that produce workflow results. Every workflow must have at least one.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

---

## end

**Purpose:** Final output node for `workflow` mode. Collects and returns results.
**Execution Type:** RESPONSE
**Since:** Pre-1.0
**Mode:** `workflow` only

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `outputs` | `list[OutputVariableEntity]` | Yes | — | Output variable mappings |

**OutputVariableEntity fields:**

| Field | Type | Description |
|-------|------|-------------|
| `variable` | string | Output variable name |
| `value_type` | OutputVariableType | Type of the output value |
| `value_selector` | Sequence[str] | Source variable selector |

**OutputVariableType values:** `string`, `number`, `integer`, `secret`, `boolean`, `object`, `file`, `array`, `array[string]`, `array[number]`, `array[object]`, `array[boolean]`, `array[file]`, `any`, `array[any]`

**Target handles:** `target`

### YAML Example

```yaml
- data:
    type: end
    title: End
    outputs:
      - variable: result
        value_type: string
        value_selector:
          - "1732000003"
          - text
      - variable: metadata
        value_type: object
        value_selector:
          - "1732000003"
          - usage
  height: 90
  id: "1732000099"
  position: { x: 980, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## answer

**Purpose:** Streaming response node for `advanced-chat` mode.
**Execution Type:** RESPONSE
**Since:** Pre-1.0
**Mode:** `advanced-chat` only

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `answer` | `string` | Yes | — | Answer template with variable references |

**Template syntax:** `{{#node_id.variable_name#}}`

**Handles:** `target`, `source` (can be chained or terminal)

### YAML Example

```yaml
- data:
    type: answer
    title: Answer
    answer: "{{#1732000003.text#}}"
  height: 107
  id: "1732000099"
  position: { x: 980, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```
