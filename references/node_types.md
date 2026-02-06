# Node Types Reference

Complete registry of all Dify workflow node types with exact field definitions from Pydantic source models.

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

---

## llm

**Purpose:** Call a Large Language Model with configurable prompts, context, and vision.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `model` | `ModelConfig` | Yes | — | Model configuration |
| `prompt_template` | `Sequence[ChatMessage]` or `CompletionTemplate` | Yes | — | Prompt messages |
| `context` | `ContextConfig` | Yes | — | Knowledge context injection |
| `prompt_config` | `PromptConfig` | No | `{}` | Jinja2 variable bindings |
| `memory` | `MemoryConfig \| None` | No | `None` | Conversation memory (advanced-chat) |
| `vision` | `VisionConfig` | No | disabled | Vision/image processing |
| `structured_output` | `Mapping[str, Any] \| None` | No | `None` | JSON Schema for structured output |
| `structured_output_switch_on` | `bool` | No | `false` | Enable structured output (alias: `structured_output_enabled`) |
| `reasoning_format` | `"separated" \| "tagged"` | No | `"tagged"` | Reasoning output handling |

**ModelConfig:**

| Field | Type | Description |
|-------|------|-------------|
| `provider` | string | e.g. `openai`, `anthropic` |
| `name` | string | e.g. `gpt-4o`, `claude-sonnet-4-5-20250929` |
| `mode` | LLMMode | `chat` or `completion` |
| `completion_params` | dict | temperature, max_tokens, top_p, etc. |

**ContextConfig:**

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | bool | Enable context injection |
| `variable_selector` | list[str] \| None | Source of context (typically knowledge-retrieval output) |

**VisionConfig:**

| Field | Type | Default |
|-------|------|---------|
| `enabled` | bool | `false` |
| `configs.variable_selector` | Sequence[str] | `["sys", "files"]` |
| `configs.detail` | string | `"high"` |

**MemoryConfig:** Used in `advanced-chat` mode for conversation history.

**reasoning_format:**
- `"tagged"`: Original text with `<think>` tags + `reasoning_content` field (backward compatible)
- `"separated"`: Clean text without tags + `reasoning_content` field (recommended for new workflows)

**Source handles:** `source`
**Outputs:** `text` (string), `reasoning_content` (string, if supported), `usage` (object)

### YAML Example

```yaml
- data:
    type: llm
    title: Generate Response
    model:
      provider: openai
      name: gpt-4o
      mode: chat
      completion_params:
        temperature: 0.7
        max_tokens: 2048
    prompt_template:
      - role: system
        text: "You are a helpful assistant."
      - role: user
        text: "{{#1732000001.query#}}"
    prompt_config:
      jinja2_variables: []
    memory: null
    context:
      enabled: false
      variable_selector: null
    vision:
      enabled: false
    structured_output: null
    structured_output_enabled: false
    reasoning_format: tagged
  height: 98
  id: "1732000003"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## knowledge-retrieval

**Purpose:** RAG search across knowledge bases.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `query_variable_selector` | `list[str] \| None \| str` | No | `None` | Query source variable |
| `query_attachment_selector` | `list[str] \| None \| str` | No | `None` | File attachment for query |
| `dataset_ids` | `list[str]` | Yes | — | Knowledge base IDs (AES-CBC encrypted in export!) |
| `retrieval_mode` | `"single" \| "multiple"` | Yes | — | Retrieval strategy |
| `multiple_retrieval_config` | `MultipleRetrievalConfig \| None` | No | `None` | Config for multiple mode |
| `single_retrieval_config` | `SingleRetrievalConfig \| None` | No | `None` | Config for single mode |
| `metadata_filtering_mode` | `"disabled" \| "automatic" \| "manual"` | No | `"disabled"` | Metadata filtering |
| `metadata_model_config` | `ModelConfig \| None` | No | `None` | Model for automatic filtering |
| `metadata_filtering_conditions` | `MetadataFilteringCondition \| None` | No | `None` | Manual filter conditions |
| `vision` | `VisionConfig` | No | disabled | Vision support |

**MultipleRetrievalConfig:**

| Field | Type | Default |
|-------|------|---------|
| `top_k` | int | — |
| `score_threshold` | float \| None | `None` |
| `reranking_mode` | string | `"reranking_model"` |
| `reranking_enable` | bool | `true` |
| `reranking_model` | RerankingModelConfig \| None | `None` |
| `weights` | WeightedScoreConfig \| None | `None` |

**NOTE:** `dataset_ids` are encrypted with AES-CBC during DSL export. When generating DSL for import, use the actual dataset UUIDs from your Dify instance.

**Source handles:** `source`
**Outputs:** `result` (array[object]), `metadata`, `score`

### YAML Example

```yaml
- data:
    type: knowledge-retrieval
    title: Search Knowledge Base
    query_variable_selector:
      - "1732000001"
      - query
    dataset_ids:
      - "dataset-uuid-here"
    retrieval_mode: multiple
    multiple_retrieval_config:
      top_k: 5
      score_threshold: 0.5
      reranking_mode: reranking_model
      reranking_enable: true
      reranking_model:
        provider: cohere
        model: rerank-english-v3.0
    metadata_filtering_mode: disabled
    vision:
      enabled: false
  height: 98
  id: "1732000002"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## knowledge-index

**Purpose:** Index content into a knowledge base (RAG Pipeline mode).
**Execution Type:** EXECUTABLE
**Since:** v1.9

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `chunk_structure` | `string` | Yes | — | `"general"` or `"parent_child"` |
| `index_chunk_variable_selector` | `list[str]` | Yes | — | Source variable for content |
| `indexing_technique` | `string \| None` | No | `None` | `"high_quality"` or `"economy"` |
| `summary_index_setting` | `dict \| None` | No | `None` | Summary indexing config |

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

## question-classifier

**Purpose:** LLM-powered intent/question classification.
**Execution Type:** BRANCH
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `query_variable_selector` | `list[str]` | Yes | — | Input query variable |
| `model` | `ModelConfig` | Yes | — | LLM model config |
| `classes` | `list[ClassConfig]` | Yes | — | Classification categories |
| `instruction` | `string \| None` | No | `None` | Additional instructions |
| `memory` | `MemoryConfig \| None` | No | `None` | Conversation memory |
| `vision` | `VisionConfig` | No | disabled | Vision support |

**ClassConfig:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Class ID — **used as sourceHandle in edges!** |
| `name` | string | Class description for LLM |

**Source handles:** `{ClassConfig.id}` for each class

### YAML Example

```yaml
- data:
    type: question-classifier
    title: Classify Intent
    query_variable_selector:
      - sys
      - query
    model:
      provider: openai
      name: gpt-4o-mini
      mode: chat
      completion_params:
        temperature: 0
    classes:
      - id: "cls-technical"
        name: "Technical support question"
      - id: "cls-billing"
        name: "Billing or account question"
      - id: "cls-general"
        name: "General inquiry"
    instruction: "Classify the user's question into the most appropriate category."
  height: 178
  id: "1732000007"
  position: { x: 380, y: 282 }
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

---

## parameter-extractor

**Purpose:** Extract structured parameters from text using LLM.
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `model` | `ModelConfig` | Yes | — | LLM model config |
| `query` | `list[str]` | Yes | — | Source text variable selector |
| `parameters` | `list[ParameterConfig]` | Yes | — | Parameters to extract |
| `instruction` | `string \| None` | No | `None` | Extraction instructions |
| `memory` | `MemoryConfig \| None` | No | `None` | Conversation memory |
| `reasoning_mode` | `"function_call" \| "prompt"` | Yes | `"function_call"` | Extraction strategy |
| `vision` | `VisionConfig` | No | disabled | Vision support |

**ParameterConfig:**

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Parameter name (reserved: `__reason`, `__is_success`) |
| `type` | SegmentType | string, number, boolean, array[string], array[number], array[object], array[boolean] |
| `options` | list[str] \| None | Enum values for select |
| `description` | string | What this parameter represents |
| `required` | bool | Whether extraction is mandatory |

**Source handles:** `source`
**Outputs:** Each parameter name + `__reason` (string) + `__is_success` (boolean)

### YAML Example

```yaml
- data:
    type: parameter-extractor
    title: Extract Order Info
    model:
      provider: openai
      name: gpt-4o
      mode: chat
      completion_params:
        temperature: 0
    query:
      - "1732000001"
      - query
    parameters:
      - name: order_id
        type: string
        description: "The order ID mentioned by the user"
        required: true
      - name: issue_type
        type: string
        options:
          - refund
          - exchange
          - tracking
          - other
        description: "Type of issue"
        required: true
      - name: priority
        type: number
        description: "Priority level 1-5"
        required: false
    reasoning_mode: function_call
    instruction: "Extract order information from the customer's message."
  height: 178
  id: "1732000014"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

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

## document-extractor

**Purpose:** Extract text content from uploaded documents (PDF, Word, etc.).
**Execution Type:** EXECUTABLE
**Since:** Pre-1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `variable_selector` | `Sequence[str]` | Yes | — | File variable selector |

**Source handles:** `source`
**Outputs:** `text` (string)

### YAML Example

```yaml
- data:
    type: document-extractor
    title: Extract Document
    variable_selector:
      - "1732000001"
      - uploaded_file
  height: 54
  id: "1732000031"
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

---

## agent

**Purpose:** Autonomous agent with tool-calling capabilities.
**Execution Type:** EXECUTABLE
**Since:** v1.0

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `agent_strategy_provider_name` | `string` | Yes | — | Strategy provider (redundancy) |
| `agent_strategy_name` | `string` | Yes | — | e.g. `function_calling`, `react`, `tod` |
| `agent_strategy_label` | `string` | Yes | — | Display name (redundancy) |
| `memory` | `MemoryConfig \| None` | No | `None` | Conversation memory |
| `tool_node_version` | `string \| None` | No | `None` | Tool parameter version |
| `agent_parameters` | `dict[str, AgentInput]` | Yes | — | Agent configuration parameters |

**AgentInput:**
- `value`: list[str] | list[ToolSelector] | Any
- `type`: `"mixed"` | `"variable"` | `"constant"`

**Common agent_parameters keys:** `model`, `tools`, `max_iterations`, `prompt`

**Source handles:** `source`
**Outputs:** `text` (string), `files` (array[file]), `json` (object) — depends on strategy

### YAML Example

```yaml
- data:
    type: agent
    title: Research Agent
    agent_strategy_provider_name: langgenius
    agent_strategy_name: function_calling
    agent_strategy_label: Function Calling
    memory:
      role_prefix:
        user: "User"
        assistant: "Assistant"
      window:
        enabled: true
        size: 10
    agent_parameters:
      model:
        type: constant
        value:
          provider: openai
          name: gpt-4o
          mode: chat
          completion_params:
            temperature: 0.7
      tools:
        type: constant
        value:
          - provider_id: google
            provider_type: plugin
            tool_name: google_search
            tool_label: Google Search
            tool_configurations: {}
      max_iterations:
        type: constant
        value: 10
    tool_node_version: "1"
  height: 178
  id: "1732000033"
  position: { x: 380, y: 282 }
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 244
```

---

## datasource

**Purpose:** Connect to external data sources via plugins.
**Execution Type:** EXECUTABLE
**Since:** v1.9

### Fields (from DatasourceEntity)

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `plugin_id` | `string` | Yes | — | Plugin identifier |
| `provider_name` | `string` | Yes | — | Provider name (redundancy) |
| `provider_type` | `string` | Yes | — | Provider type |
| `datasource_name` | `string \| None` | No | `"local_file"` | Datasource identifier |
| `datasource_configurations` | `dict \| None` | No | `None` | Static configuration |
| `plugin_unique_identifier` | `string \| None` | No | `None` | Plugin UUID (redundancy) |

### Fields (from DatasourceNodeData)

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `datasource_parameters` | `dict[str, DatasourceInput] \| None` | No | `None` | Runtime parameters |

**DatasourceInput:**
- `value`: Any | list[str]
- `type`: `"mixed"` | `"variable"` | `"constant"` | None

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

---

## Virtual/Internal Nodes (NOT created by users)

| Node Type | DSL Type | Purpose |
|-----------|----------|---------|
| iteration-start | `iteration-start` | Fake start inside iteration container |
| loop-start | `loop-start` | Fake start inside loop container |
| loop-end | `loop-end` | Fake end inside loop container |
| variable-assigner (legacy) | `variable-assigner` | Legacy alias for variable-aggregator |
