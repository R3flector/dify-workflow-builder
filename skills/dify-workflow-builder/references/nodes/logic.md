# Logic Nodes

Branching, code execution, data transformation, and external API nodes.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

---

## if-else

**Purpose:** Conditional branching based on variable conditions.
**Execution Type:** BRANCH
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `logical_operator` | `"and" \| "or" \| None` | No | `"and"` | Legacy: top-level operator |
| `conditions` | `list[Condition] \| None` | No | `None` | Legacy: simple conditions |
| `cases` | `list[Case] \| None` | No | `None` | New: multi-case conditions |

**Case:**

| Field | Type | Description |
|-------|------|-------------|
| `case_id` | string | Unique ID — used as `sourceHandle` in edges! |
| `logical_operator` | `"and" \| "or"` | How conditions combine |
| `conditions` | `list[Condition]` | Conditions for this case |

**Condition** (from `core/workflow/utils/condition/entities.py`):
- `variable_selector`: list[str] — source variable
- `comparison_operator`: string — see Enums reference for full list
- `value`: string — comparison value

**Source handles:** `{case_id}` for each case, `"false"` for else branch
**Target handles:** `target`

### YAML Example

```yaml
- data:
    type: if-else
    title: Check Language
    cases:
      - case_id: "case-english"
        logical_operator: and
        conditions:
          - variable_selector:
              - "1732000001"
              - language
            comparison_operator: is
            value: English
      - case_id: "case-russian"
        logical_operator: and
        conditions:
          - variable_selector:
              - "1732000001"
              - language
            comparison_operator: is
            value: Russian
  height: 126
  id: "1732000005"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## code

**Purpose:** Execute Python 3 or JavaScript code.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `variables` | `list[VariableSelector]` | Yes | — | Input variable bindings |
| `code_language` | `"python3" \| "javascript"` | Yes | — | Language |
| `code` | `string` | Yes | — | Source code |
| `outputs` | `dict[str, Output]` | Yes | — | Output type declarations |
| `dependencies` | `list[Dependency] \| None` | No | `None` | External packages |

**VariableSelector:**
- `variable`: string — local variable name in code
- `value_selector`: Sequence[str] — source variable path

**Output:**
- `type`: SegmentType — string, number, object, boolean, array[string], array[number], array[object], array[boolean]
- `children`: dict \| None — for nested object types

**Dependency:**
- `name`: string — package name
- `version`: string — package version

**Source handles:** `source`
**Outputs:** Named outputs as declared in `outputs` dict

### YAML Example

```yaml
- data:
    type: code
    title: Process Data
    variables:
      - variable: input_text
        value_selector:
          - "1732000001"
          - query
    code_language: python3
    code: |
      import json
      result = input_text.upper()
      word_count = len(input_text.split())
      return {"result": result, "word_count": word_count}
    outputs:
      result:
        type: string
      word_count:
        type: number
  height: 98
  id: "1732000004"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## template-transform

**Purpose:** Jinja2 template rendering.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `variables` | `list[VariableSelector]` | Yes | — | Template variable bindings |
| `template` | `string` | Yes | — | Jinja2 template |

**Source handles:** `source`
**Outputs:** `output` (string)

### YAML Example

```yaml
- data:
    type: template-transform
    title: Format Output
    variables:
      - variable: name
        value_selector:
          - "1732000004"
          - result
    template: "Hello, {{ name }}! Welcome to our service."
  height: 98
  id: "1732000006"
  position: { x: 680, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## http-request

**Purpose:** Make HTTP requests to external APIs.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `method` | string | Yes | — | get, post, put, patch, delete, head, options (case-insensitive) |
| `url` | `string` | Yes | — | Request URL (supports variable interpolation) |
| `authorization` | `HttpRequestNodeAuthorization` | Yes | — | Auth configuration |
| `headers` | `string` | Yes | — | Headers as key:value text |
| `params` | `string` | Yes | — | Query parameters as key:value text |
| `body` | `HttpRequestNodeBody \| None` | No | `None` | Request body |
| `timeout` | `HttpRequestNodeTimeout \| None` | No | platform defaults | Timeout config |
| `ssl_verify` | `bool \| None` | No | platform default | SSL verification |

**HttpRequestNodeAuthorization:**
- `type`: `"no-auth"` | `"api-key"`
- `config`: `{type: "basic"|"bearer"|"custom", api_key: str, header: str}` | None

**HttpRequestNodeBody:**
- `type`: `"none"` | `"form-data"` | `"x-www-form-urlencoded"` | `"raw-text"` | `"json"` | `"binary"`
- `data`: Sequence of `{key, type: "file"|"text", value, file}`

**HttpRequestNodeTimeout:**
- `connect`: int (seconds)
- `read`: int (seconds)
- `write`: int (seconds)

**Source handles:** `source`
**Outputs:** `status_code` (number), `body` (string), `headers` (string)

### YAML Example

```yaml
- data:
    type: http-request
    title: Call API
    method: post
    url: "https://api.example.com/process"
    authorization:
      type: api-key
      config:
        type: bearer
        api_key: "{{#env.API_KEY#}}"
        header: ""
    headers: "Content-Type: application/json"
    params: ""
    body:
      type: json
      data:
        - key: ""
          type: text
          value: '{"query": "{{#1732000001.query#}}"}'
    timeout:
      connect: 10
      read: 60
      write: 10
  height: 98
  id: "1732000008"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## tool

**Purpose:** Container for plugin-based tools from Dify marketplace.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields (from ToolEntity)

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `provider_id` | `string` | Yes | — | Plugin provider ID |
| `provider_type` | `ToolProviderType` | Yes | — | `plugin`, `api`, `workflow` |
| `provider_name` | `string` | Yes | — | Provider name (redundancy) |
| `tool_name` | `string` | Yes | — | Tool identifier |
| `tool_label` | `string` | Yes | — | Display name (redundancy) |
| `tool_configurations` | `dict[str, Any]` | Yes | — | Tool-specific static config |
| `credential_id` | `string \| None` | No | `None` | Credential reference |
| `plugin_unique_identifier` | `string \| None` | No | `None` | Plugin UUID (redundancy) |

### Fields (from ToolNodeData)

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `tool_parameters` | `dict[str, ToolInput]` | Yes | — | Tool parameter values |
| `tool_node_version` | `string \| None` | No | `None` | Parameter parsing version |

**ToolInput:**
- `value`: Any | list[str] — the value or variable selector
- `type`: `"mixed"` | `"variable"` | `"constant"`
  - `"mixed"`: value is a template string with `{{#...#}}` references
  - `"variable"`: value is `list[str]` variable selector
  - `"constant"`: value is a literal

**Source handles:** `source`
**Outputs:** Depend on the specific tool

### YAML Example

```yaml
- data:
    type: tool
    title: Web Search
    provider_id: google
    provider_type: plugin
    provider_name: google
    tool_name: google_search
    tool_label: Google Search
    tool_configurations: {}
    tool_parameters:
      query:
        type: variable
        value:
          - "1732000001"
          - query
      num_results:
        type: constant
        value: 5
    tool_node_version: "1"
  height: 98
  id: "1732000009"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## list-operator

**Purpose:** Filter, sort, limit, and extract from lists.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `variable` | `Sequence[str]` | Yes | — | Source list variable selector |
| `filter_by` | `FilterBy` | Yes | — | Filter configuration |
| `order_by` | `OrderByConfig` | Yes | — | Sort configuration |
| `limit` | `Limit` | Yes | — | Limit configuration |
| `extract_by` | `ExtractConfig` | No | disabled | Extract single element |

**FilterBy:**
- `enabled`: bool (default: false)
- `conditions`: Sequence[FilterCondition]
  - `key`: string — field path
  - `comparison_operator`: FilterOperator
  - `value`: string | Sequence[str] | bool

**FilterOperator (16 values):**
- String: `contains`, `not contains`, `start with`, `end with`, `is`, `is not`, `in`, `not in`, `empty`, `not empty`
- Number: `=`, `≠`, `<`, `>`, `≥`, `≤`

**OrderByConfig:**
- `enabled`: bool (default: false)
- `key`: string
- `value`: `"asc"` | `"desc"` (default: `"asc"`)

**Limit:**
- `enabled`: bool (default: false)
- `size`: int (default: -1, meaning no limit)

**ExtractConfig:**
- `enabled`: bool (default: false)
- `serial`: string (default: `"1"`, 1-based index)

### YAML Example

```yaml
- data:
    type: list-operator
    title: Top 5 Results
    variable:
      - "1732000002"
      - result
    filter_by:
      enabled: true
      conditions:
        - key: score
          comparison_operator: "≥"
          value: "0.5"
    order_by:
      enabled: true
      key: score
      value: desc
    limit:
      enabled: true
      size: 5
    extract_by:
      enabled: false
      serial: "1"
  height: 98
  id: "1732000032"
  position: { x: 680, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```
