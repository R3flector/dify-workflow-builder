# Workflow Structure Reference

DSL top-level structure for Dify v1.12+ (version 0.5.0).

## Complete DSL Template

```yaml
app:
  mode: advanced-chat             # "workflow" or "advanced-chat"
  name: "My Workflow"
  description: "Description of what this workflow does"
  icon: "🤖"                      # Emoji or URL
  icon_background: "#FFEAD5"      # Hex color
  use_icon_as_answer_icon: false  # Use app icon as answer avatar
dependencies: []                   # Plugin dependencies
kind: app                          # Always "app"
version: "0.5.0"                   # Current DSL version
workflow:
  conversation_variables: []       # Session-persistent variables
  environment_variables: []        # Environment variables
  features: {}                     # Feature configuration
  graph:
    edges: []                      # Node connections
    nodes: []                      # Node definitions
    viewport:
      x: 0
      y: 0
      zoom: 1
```

## Version

**Current:** `0.5.0`
**Source:** `api/services/app_dsl_service/service.py` → `CURRENT_DSL_VERSION`

Previous versions: `0.1.0`, `0.1.1`, `0.1.2`, `0.1.3`, `0.1.4`, `0.1.5`, `0.2.0`, `0.3.0`, `0.4.0`, `0.5.0`

Always use `"0.5.0"` for new workflows.

## App Modes

| Mode | DSL Use | Entry Node | Response Node | Memory | System Vars |
|------|---------|------------|---------------|--------|-------------|
| `workflow` | Yes | `start` | `end` | No | `sys.files`, `sys.user_id`, `sys.app_id`, `sys.workflow_id`, `sys.workflow_run_id`, `sys.timestamp` |
| `advanced-chat` | Yes | `start` | `answer` | Yes | All above + `sys.query`, `sys.conversation_id`, `sys.dialogue_count` |
| `completion` | Legacy | — | — | — | — |
| `chat` | Legacy | — | — | — | — |
| `agent-chat` | Legacy | — | — | — | — |
| `channel` | Special | — | — | — | — |
| `rag-pipeline` | Special | — | — | — | — |

**For DSL workflow generation, only use `workflow` or `advanced-chat`.**

## Conversation Variables

Session-persistent variables that survive across turns in `advanced-chat` mode. Modified via `assigner` (v2) nodes.

```yaml
workflow:
  conversation_variables:
    - id: "uuid-string"
      name: "variable_name"
      value_type: "string"           # string, number, object, array[object], array[string], array[number]
      value: ""                      # Initial value
      description: "Purpose of this variable"
```

**Supported types:** `string`, `number`, `object`, `array[object]`, `array[string]`, `array[number]`

Referenced in variable selectors as: `["conversation", "variable_name"]`

## Environment Variables

Workflow-scoped variables for configuration. Three types:

```yaml
workflow:
  environment_variables:
    - id: "uuid-string"
      name: "API_KEY"
      value_type: secret              # Encrypted in DSL
      value: ""
      description: "API key for external service"
    - id: "uuid-string"
      name: "BASE_URL"
      value_type: string
      value: "https://api.example.com"
    - id: "uuid-string"
      name: "MAX_RETRIES"
      value_type: number
      value: 3
```

**Types:** `string`, `number`, `secret` (encrypted in export)

Referenced in templates as: `{{#env.VARIABLE_NAME#}}`

## Features Configuration

```yaml
workflow:
  features:
    file_upload:
      enabled: false
      allowed_file_extensions: []     # e.g. [".pdf", ".docx"]
      allowed_file_types:             # image, document, audio, video, custom
        - image
        - document
      allowed_file_upload_methods:    # local_file, remote_url
        - local_file
        - remote_url
      max_file_upload_limit: 5
      number_limits: 1                # Files per upload
    opening_statement: ""             # Initial message (advanced-chat only)
    retriever_resource:
      enabled: false                  # Show citation sources
    sensitive_word_avoidance:
      enabled: false
    speech_to_text:
      enabled: false
    suggested_questions: []           # Initial suggested questions
    suggested_questions_after_answer:
      enabled: false
    text_to_speech:
      enabled: false
```

## Node Structure in Graph

```yaml
graph:
  nodes:
    - data:
        type: string                  # Node type from NodeType enum
        title: string                 # Display name
        desc: string | null           # Optional description
        selected: false               # UI state (always false in DSL)
        # ... type-specific fields ...
      height: number                  # Node height in pixels
      width: number                   # Node width (typically 244)
      id: string                      # Unique ID (timestamp-based string)
      position:
        x: number
        y: number
      positionAbsolute:               # Same as position for top-level nodes
        x: number
        y: number
      parentId: string | undefined    # Set for nodes inside containers (iteration/loop)
      sourcePosition: right
      targetPosition: left
      type: custom                    # Always "custom" for ReactFlow
```

**Node ID format:** String of digits, typically `str(int(time.time() * 1000))[-10:]`

**parentId:** Only set for nodes inside iteration or loop containers. Points to the container node ID.

## Edge Structure in Graph

```yaml
graph:
  edges:
    - data:
        sourceType: string            # Source node's type
        targetType: string            # Target node's type
        isInIteration: false          # True if inside iteration container
        isInLoop: false               # True if inside loop container
      id: string                      # Unique edge ID
      source: string                  # Source node ID
      sourceHandle: string            # Output handle identifier
      target: string                  # Target node ID
      targetHandle: target            # Always "target"
      type: custom                    # Always "custom"
      zIndex: 0
```

See [Edge Types](edge_types.md) for detailed sourceHandle patterns.

## Dependencies

Plugin dependencies for the workflow:

```yaml
dependencies:
  - type: plugin
    value:
      identifier: "langgenius/openai:1.5.0"
  - type: plugin
    value:
      identifier: "langgenius/google:1.2.0"
```

## Dataset ID Encryption

When exporting DSL, `dataset_ids` in knowledge-retrieval nodes are encrypted with AES-CBC. When generating DSL for import, use the actual dataset UUIDs from your Dify instance. The encrypted IDs will be decrypted during import.
