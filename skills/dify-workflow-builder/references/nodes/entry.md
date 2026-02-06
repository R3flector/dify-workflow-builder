# Entry Nodes

Entry point nodes for Dify workflows. Every workflow must have exactly one.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

---

## start

**Purpose:** Workflow entry point. Defines user input variables.
**Execution Type:** ROOT
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `variables` | `Sequence[VariableEntity]` | No | `[]` | Input variable definitions |

**VariableEntity fields:**

| Field | Type | Values |
|-------|------|--------|
| `type` | string | `text-input`, `paragraph`, `select`, `number`, `file`, `file-list` |
| `variable` | string | Variable name (used in selectors) |
| `label` | string | Human-readable label |
| `required` | bool | Whether input is required |
| `max_length` | int | Max length for text-input/paragraph |
| `options` | list[str] | Options for select type |

**Source handles:** `source`
**Outputs:** Each variable defined becomes an output (referenced as `["start_node_id", "variable_name"]`)

### YAML Example

```yaml
- data:
    type: start
    title: Start
    variables:
      - type: text-input
        variable: query
        label: User Query
        required: true
        max_length: 256
      - type: select
        variable: language
        label: Output Language
        required: true
        options:
          - English
          - Russian
          - Chinese
  height: 118
  id: "1732000001"
  position: { x: 80, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## trigger-webhook

**Purpose:** HTTP callback trigger for webhook-initiated workflows.
**Execution Type:** ROOT
**Since:** v1.10

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `method` | `Method` | No | `"get"` | HTTP method |
| `content_type` | `ContentType` | No | `"application/json"` | Request content type |
| `headers` | `Sequence[WebhookParameter]` | No | `[]` | Expected headers |
| `params` | `Sequence[WebhookParameter]` | No | `[]` | Expected query parameters |
| `body` | `Sequence[WebhookBodyParameter]` | No | `[]` | Expected body parameters |
| `status_code` | `int` | No | `200` | Response status code |
| `response_body` | `string` | No | `""` | Response body template |
| `webhook_id` | `string \| None` | No | `None` | Set internally |
| `timeout` | `int` | No | `30` | Timeout in seconds |

**Method:** `get`, `post`, `head`, `patch`, `put`, `delete`

**ContentType:** `application/json`, `multipart/form-data`, `application/x-www-form-urlencoded`, `text/plain`, `application/octet-stream`

**WebhookParameter:** `{name: str, required: bool}`

**WebhookBodyParameter:** `{name: str, type: "string"|"number"|"boolean"|"object"|"array[string]"|"array[number]"|"array[boolean]"|"array[object]"|"file", required: bool}`

### YAML Example

```yaml
- data:
    type: trigger-webhook
    title: Webhook Trigger
    method: post
    content_type: application/json
    headers: []
    params: []
    body:
      - name: event_type
        type: string
        required: true
      - name: payload
        type: object
        required: true
    status_code: 200
    response_body: '{"status": "accepted"}'
    timeout: 30
  height: 98
  id: "1732000035"
  position: { x: 80, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## trigger-schedule

**Purpose:** Cron/schedule-based workflow trigger.
**Execution Type:** ROOT
**Since:** v1.10

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `mode` | `string` | No | `"visual"` | `"visual"` or `"cron"` |
| `frequency` | `string \| None` | No | `None` | `hourly`, `daily`, `weekly`, `monthly` |
| `cron_expression` | `string \| None` | No | `None` | Cron expression (for cron mode) |
| `visual_config` | `dict \| None` | No | `None` | Visual mode configuration |
| `timezone` | `string` | No | `"UTC"` | Timezone |

**VisualConfig:**

| Field | Type | Description |
|-------|------|-------------|
| `on_minute` | int (0-59) | For hourly: minute of the hour |
| `time` | string | For daily/weekly/monthly: "2:30 PM" format |
| `weekdays` | list[str] \| None | For weekly: sun, mon, tue, wed, thu, fri, sat |
| `monthly_days` | list[int \| "last"] \| None | For monthly: 1-31 or "last" |

---

## trigger-plugin

**Purpose:** Plugin event-based workflow trigger.
**Execution Type:** ROOT
**Since:** v1.10

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `plugin_id` | `string` | Yes | — | Plugin identifier |
| `provider_id` | `string` | Yes | — | Provider identifier |
| `event_name` | `string` | Yes | — | Event name |
| `subscription_id` | `string` | Yes | — | Subscription identifier |
| `plugin_unique_identifier` | `string` | Yes | — | Plugin UUID |
| `event_parameters` | `Mapping[str, TriggerEventInput]` | No | `{}` | Event parameters |

**TriggerEventInput:**
- `value`: Any | list[str]
- `type`: `"mixed"` | `"variable"` | `"constant"`
- **NOTE:** Trigger node only supports `type: "constant"`
