# Flow Control Nodes

Container nodes for iteration/loops and human interaction.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

---

## iteration

**Purpose:** Iterate over a list, processing each item through a subgraph.
**Execution Type:** CONTAINER
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `start_node_id` | `string \| None` | No | `None` | Internal start node ID |
| `iterator_selector` | `list[str]` | Yes | — | Source list variable |
| `output_selector` | `list[str]` | Yes | — | Output from each iteration |
| `is_parallel` | `bool` | No | `false` | Enable parallel execution |
| `parallel_nums` | `int` | No | `10` | Max parallel workers |
| `error_handle_mode` | `ErrorHandleMode` | No | `"terminated"` | Error handling strategy |
| `flatten_output` | `bool` | No | `true` | Flatten nested arrays in output |
| `parent_loop_id` | `string \| None` | No | `None` | Redundant, not used |

**ErrorHandleMode:**

| Value | Behavior |
|-------|----------|
| `"terminated"` | Stop iteration on first error |
| `"continue-on-error"` | Continue, insert `null` for failed items |
| `"remove-abnormal-output"` | Continue, remove failed items from output |

**Contains:** Internal nodes including `iteration-start` (fake start node)
**Source handles:** `source`
**Outputs:** `output` (array)

### YAML Example

```yaml
- data:
    type: iteration
    title: Process Each Item
    iterator_selector:
      - "1732000001"
      - items
    output_selector:
      - "1732000020"
      - result
    start_node_id: "1732000019"
    is_parallel: true
    parallel_nums: 5
    error_handle_mode: continue-on-error
    flatten_output: true
  height: 178
  id: "1732000018"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 500

# Internal iteration-start node:
- data:
    type: iteration-start
    title: Iteration Start
  height: 54
  id: "1732000019"
  parentId: "1732000018"
  position: { x: 60, y: 60 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244

# Processing node inside iteration:
- data:
    type: llm
    title: Process Item
    # ... LLM config ...
  height: 98
  id: "1732000020"
  parentId: "1732000018"
  position: { x: 360, y: 60 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

**NOTE:** Internal nodes must have `parentId` set to the iteration node ID.

---

## loop

**Purpose:** Repeat a subgraph until a condition is met or max iterations reached.
**Execution Type:** CONTAINER
**Since:** v1.3

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `start_node_id` | `string \| None` | No | `None` | Internal start node ID |
| `loop_count` | `int` | Yes | — | Maximum iterations |
| `break_conditions` | `list[Condition]` | Yes | — | Exit conditions |
| `logical_operator` | `"and" \| "or"` | Yes | — | How conditions combine |
| `loop_variables` | `list[LoopVariableData] \| None` | No | `[]` | Loop-scoped variables |
| `outputs` | `dict[str, Any]` | No | `{}` | Output variable mappings |

**LoopVariableData:**

| Field | Type | Description |
|-------|------|-------------|
| `label` | string | Display name |
| `var_type` | SegmentType | string, number, object, boolean, array[*] |
| `value_type` | `"variable" \| "constant"` | How initial value is provided |
| `value` | Any \| list[str] \| None | Initial value or variable selector |

**Contains:** Internal nodes with `loop-start` and `loop-end`
**Source handles:** `source`
**LoopCompletedReason:** `"loop_break"` (condition met), `"loop_completed"` (max iterations)

### YAML Example

```yaml
- data:
    type: loop
    title: Retry Loop
    loop_count: 5
    break_conditions:
      - variable_selector:
          - "1732000030"
          - is_valid
        comparison_operator: is
        value: "true"
    logical_operator: and
    loop_variables:
      - label: attempt
        var_type: number
        value_type: constant
        value: 0
    outputs:
      final_result: {}
    start_node_id: "1732000026"
  height: 200
  id: "1732000025"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 600
```

---

## human-input

**Purpose:** Pause workflow execution for human review/input.
**Execution Type:** EXECUTABLE (pauses execution)
**Since:** v1.12

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `required_variables` | `list[str]` | No | `[]` | Variables the human must provide |
| `pause_reason` | `string \| None` | No | `None` | Message shown to the human |

**Behavior:** Sets workflow status to `PAUSED`, waits for human input, then resumes.

**Source handles:** `source`

### YAML Example

```yaml
- data:
    type: human-input
    title: Approve Action
    required_variables:
      - approved
      - feedback
    pause_reason: "Please review the generated content and approve or reject."
  height: 98
  id: "1732000034"
  position: { x: 680, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## Virtual/Internal Nodes (NOT created by users)

| Node Type | DSL Type | Purpose |
|-----------|----------|---------|
| iteration-start | `iteration-start` | Fake start inside iteration container |
| loop-start | `loop-start` | Fake start inside loop container |
| loop-end | `loop-end` | Fake end inside loop container |
| variable-assigner (legacy) | `variable-assigner` | Legacy alias for variable-aggregator |
