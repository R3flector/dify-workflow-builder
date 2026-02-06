# Variables Reference

Complete guide to variable types, selectors, system variables, and node outputs in Dify workflows.

## Variable Types (SegmentType)

| Type | Value | Description |
|------|-------|-------------|
| `string` | `"string"` | Text value |
| `number` | `"number"` | Integer or float |
| `boolean` | `"boolean"` | True/false |
| `object` | `"object"` | JSON object |
| `file` | `"file"` | Single file |
| `array[string]` | `"array[string]"` | String array |
| `array[number]` | `"array[number]"` | Number array |
| `array[object]` | `"array[object]"` | Object array |
| `array[boolean]` | `"array[boolean]"` | Boolean array |
| `array[file]` | `"array[file]"` | File array |
| `any` | `"any"` | Any type |
| `array[any]` | `"array[any]"` | Array of any type |

## Start Node Variable Types (InputVarType)

| Type | Value | Description |
|------|-------|-------------|
| `text-input` | `"text-input"` | Single-line text input |
| `paragraph` | `"paragraph"` | Multi-line text |
| `select` | `"select"` | Dropdown selection |
| `number` | `"number"` | Numeric input |
| `file` | `"file"` | Single file upload |
| `file-list` | `"file-list"` | Multiple file upload |

## Variable Selector Syntax

### In YAML (list format)
```yaml
variable_selector:
  - "node_id"
  - "variable_name"
```

### In Templates (double-hash format)
```
{{#node_id.variable_name#}}
```

### System Variables
```yaml
# In selector:
variable_selector:
  - sys
  - query

# In template:
{{#sys.query#}}
```

### Environment Variables
```yaml
# In template:
{{#env.API_KEY#}}
```

### Conversation Variables
```yaml
# In selector (for assigner v2):
variable_selector:
  - conversation
  - variable_name
```

## System Variables

### Available in Both Modes (workflow & advanced-chat)

| Variable | Selector | Type | Description |
|----------|----------|------|-------------|
| `sys.files` | `["sys", "files"]` | array[file] | Uploaded files |
| `sys.user_id` | `["sys", "user_id"]` | string | Current user ID |
| `sys.app_id` | `["sys", "app_id"]` | string | Application ID |
| `sys.workflow_id` | `["sys", "workflow_id"]` | string | Workflow ID |
| `sys.workflow_run_id` | `["sys", "workflow_run_id"]` | string | Current execution ID |
| `sys.timestamp` | `["sys", "timestamp"]` | number | Unix timestamp |

### Available in advanced-chat Mode Only

| Variable | Selector | Type | Description |
|----------|----------|------|-------------|
| `sys.query` | `["sys", "query"]` | string | User's message text |
| `sys.conversation_id` | `["sys", "conversation_id"]` | string | Conversation session ID |
| `sys.dialogue_count` | `["sys", "dialogue_count"]` | number | Number of turns in session |

### RAG Pipeline System Variables

| Variable | Selector | Description |
|----------|----------|-------------|
| `sys.document_id` | `["sys", "document_id"]` | Document ID |
| `sys.original_document_id` | `["sys", "original_document_id"]` | Original document ID |
| `sys.batch` | `["sys", "batch"]` | Batch identifier |
| `sys.dataset_id` | `["sys", "dataset_id"]` | Dataset ID |
| `sys.datasource_type` | `["sys", "datasource_type"]` | Datasource type |
| `sys.datasource_info` | `["sys", "datasource_info"]` | Datasource metadata |
| `sys.invoke_from` | `["sys", "invoke_from"]` | Invocation source |

## Environment Variables

Defined at workflow level:

```yaml
workflow:
  environment_variables:
    - id: "uuid"
      name: "API_KEY"
      value_type: secret            # Encrypted
      value: "sk-..."
    - id: "uuid"
      name: "BASE_URL"
      value_type: string
      value: "https://api.example.com"
    - id: "uuid"
      name: "TIMEOUT"
      value_type: number
      value: 30
```

**Types:** `string`, `number`, `secret`

**Access:** `{{#env.VARIABLE_NAME#}}`

## Conversation Variables

Session-persistent variables for `advanced-chat` mode. Modified via `assigner` (v2) nodes.

```yaml
workflow:
  conversation_variables:
    - id: "uuid"
      name: "chat_history"
      value_type: "array[object]"
      value: []
      description: "Stores conversation history"
    - id: "uuid"
      name: "user_preference"
      value_type: "string"
      value: ""
      description: "User's language preference"
```

**Supported types:** `string`, `number`, `object`, `array[object]`, `array[string]`, `array[number]`

**Access in selectors:** `["conversation", "variable_name"]`

**Modification:** Only via `assigner` (v2) node with operations like `over-write`, `append`, `clear`, etc.

## Node Output Variables

### start
Outputs match the defined `variables`:
- Each variable name becomes an output: `["start_node_id", "variable_name"]`

### end
No outputs (terminal node). Collects outputs via `outputs` field.

### answer
No outputs. Renders the `answer` template string to the user.

### llm
| Output | Type | Description |
|--------|------|-------------|
| `text` | string | Generated text |
| `reasoning_content` | string | Reasoning/thinking content (if model supports it) |
| `usage` | object | Token usage info (prompt_tokens, completion_tokens, total_tokens) |

### knowledge-retrieval
| Output | Type | Description |
|--------|------|-------------|
| `result` | array[object] | Retrieved documents/chunks |

### code
Outputs match the declared `outputs` dict:
- Each key becomes an output variable with the declared type

### template-transform
| Output | Type | Description |
|--------|------|-------------|
| `output` | string | Rendered template result |

### http-request
| Output | Type | Description |
|--------|------|-------------|
| `status_code` | number | HTTP status code |
| `body` | string | Response body |
| `headers` | string | Response headers |

### question-classifier
No direct outputs. Routes to different branches via `sourceHandle` = `ClassConfig.id`.

### if-else
No direct outputs. Routes to branches via `sourceHandle` = `case_id` or `"false"`.

### parameter-extractor
| Output | Type | Description |
|--------|------|-------------|
| `{param_name}` | varies | Each declared parameter |
| `__reason` | string | LLM reasoning for extraction |
| `__is_success` | boolean | Whether extraction succeeded |

### variable-aggregator
| Output | Type | Description |
|--------|------|-------------|
| `output` | varies | Merged variable (type matches `output_type`) |

### assigner (v2)
No direct outputs. Modifies conversation_variables in-place.

### document-extractor
| Output | Type | Description |
|--------|------|-------------|
| `text` | string | Extracted text content |

### list-operator
| Output | Type | Description |
|--------|------|-------------|
| `result` | array or single | Filtered/sorted/extracted result |

### iteration
| Output | Type | Description |
|--------|------|-------------|
| `output` | array | Collected results from each iteration |

### loop
| Output | Type | Description |
|--------|------|-------------|
| Defined in `outputs` | varies | Configured output mappings |

### agent
| Output | Type | Description |
|--------|------|-------------|
| `text` | string | Agent's final text response |
| `files` | array[file] | Generated files (if any) |
| `json` | object | Structured output (if any) |

### tool
Outputs depend on the specific tool. Common:
| Output | Type | Description |
|--------|------|-------------|
| `text` | string | Tool text result |
| `json` | array or object | Structured tool result |
| `files` | array[file] | Generated files |

### human-input
Outputs match `required_variables`:
| Output | Type | Description |
|--------|------|-------------|
| `{variable_name}` | varies | Each required variable provided by human |

### Trigger nodes
Outputs match their parameter definitions:
- `trigger-webhook`: Headers, params, body fields as outputs
- `trigger-schedule`: No outputs (just triggers execution)
- `trigger-plugin`: Event parameters as outputs

## File Upload Configuration

```yaml
workflow:
  features:
    file_upload:
      enabled: true
      allowed_file_extensions:
        - ".pdf"
        - ".docx"
        - ".txt"
      allowed_file_types:
        - image              # jpg, png, gif, webp, svg
        - document           # pdf, doc, docx, txt, md, csv, xlsx, pptx
        - audio              # mp3, wav, m4a, ogg, webm
        - video              # mp4, mov, avi, webm
        - custom             # Custom extensions
      allowed_file_upload_methods:
        - local_file         # Upload from device
        - remote_url         # Fetch from URL
      max_file_upload_limit: 5
      number_limits: 1
```

When file upload is enabled, files are accessible via `sys.files` system variable.
