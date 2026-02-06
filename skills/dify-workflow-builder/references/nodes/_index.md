# Node Types Index

Quick reference for all Dify workflow node types. **Read only the files relevant to your task.**

## Node Base Fields (inherited by all nodes)

```yaml
data:
  title: string                    # Required
  desc: string | null              # Optional description
  type: string                     # Node type (from NodeType enum)
  version: "1"                     # Node schema version (not DSL version!)
  selected: false                  # UI state
  error_strategy: null             # "fail-branch" | "default-value" | null
  default_value:                   # Only when error_strategy = "default-value"
    - key: "output_name"
      type: "string"              # string|number|object|array[number]|array[string]|array[object]|array[file]
      value: "fallback value"
  retry_config:
    max_retries: 0
    retry_interval: 0             # Milliseconds
    retry_enabled: false
```

## Index

| Category | File | Node Types | When to read |
|----------|------|------------|--------------|
| Entry | [entry.md](entry.md) | `start`, `trigger-webhook`, `trigger-schedule`, `trigger-plugin` | Always — every workflow needs an entry point |
| Output | [output.md](output.md) | `end`, `answer` | Always — every workflow needs output |
| AI | [ai.md](ai.md) | `llm`, `agent`, `question-classifier`, `parameter-extractor` | LLM calls, classification, structured extraction |
| Data | [data.md](data.md) | `knowledge-retrieval`, `knowledge-index`, `datasource`, `document-extractor` | RAG, external data sources, file processing |
| Logic | [logic.md](logic.md) | `if-else`, `code`, `template-transform`, `http-request`, `tool`, `list-operator` | Branching, code execution, API calls, data transforms |
| Flow | [flow.md](flow.md) | `iteration`, `loop`, `human-input` | Batch processing, retry loops, human approval |
| Variables | [variables_nodes.md](variables_nodes.md) | `variable-aggregator`, `assigner` | Merging branches, session state management |
