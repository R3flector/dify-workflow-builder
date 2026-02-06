# AI Nodes

LLM-powered processing nodes for text generation, classification, and extraction.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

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
