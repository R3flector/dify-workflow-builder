# Variable Nodes

Nodes for merging branch outputs and managing session state.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

---

## variable-aggregator

**Purpose:** Merge variables from different branches into a single output.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `output_type` | `string` | Yes | — | Output variable type |
| `variables` | `list[list[str]]` | Yes | — | List of variable selectors to merge |
| `advanced_settings` | `AdvancedSettings \| None` | No | `None` | Grouping config |

**AdvancedSettings:**
- `group_enabled`: bool
- `groups`: list[Group]
  - `Group.output_type`: SegmentType
  - `Group.variables`: list[list[str]]
  - `Group.group_name`: string

**Source handles:** `source`
**Outputs:** `output` (type matches `output_type`)

**NOTE:** `variable-assigner` (legacy enum value) is an alias for this node, NOT the v2 assigner.

### YAML Example

```yaml
- data:
    type: variable-aggregator
    title: Merge Results
    output_type: string
    variables:
      - - "1732000010"
        - text
      - - "1732000011"
        - text
    advanced_settings: null
  height: 98
  id: "1732000012"
  position: { x: 680, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## assigner (variable-assigner v2)

**Purpose:** Perform operations on conversation variables (session-persistent state).
**Execution Type:** EXECUTABLE
**Since:** v1.1
**Node type in DSL:** `assigner`

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `version` | `string` | Yes | `"2"` | Must be `"2"` |
| `items` | `Sequence[VariableOperationItem]` | No | `[]` | Operations to perform |

**VariableOperationItem:**

| Field | Type | Description |
|-------|------|-------------|
| `variable_selector` | Sequence[str] | Target conversation variable |
| `input_type` | InputType | `"variable"` or `"constant"` |
| `operation` | Operation | Operation to perform (see below) |
| `value` | Any | Value or variable selector |

**Operation enum (11 values):**

| Operation | Applies to | Description |
|-----------|-----------|-------------|
| `over-write` | All types | Replace value entirely |
| `clear` | All types | Set to empty/null |
| `append` | array, string | Add element to array or concat string |
| `extend` | array | Merge another array |
| `set` | object | Set object key |
| `+=` | number | Add to number |
| `-=` | number | Subtract from number |
| `*=` | number | Multiply number |
| `/=` | number | Divide number |
| `remove-first` | array | Remove first element |
| `remove-last` | array | Remove last element |

**InputType:** `"variable"` | `"constant"`

**IMPORTANT:** This node operates on `conversation_variables` defined at workflow level. These are session-persistent (survive across conversation turns in advanced-chat mode).

### YAML Example

```yaml
# First, define conversation_variables at workflow level:
workflow:
  conversation_variables:
    - id: "conv-var-uuid"
      name: history
      value_type: array[object]
      value: []

# Then use assigner to modify:
- data:
    type: assigner
    title: Save to History
    version: "2"
    items:
      - variable_selector:
          - conversation
          - history
        input_type: variable
        operation: append
        value:
          - "1732000003"
          - text
  height: 98
  id: "1732000013"
  position: { x: 680, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```
