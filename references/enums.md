# Enums Reference

All enum values from Dify source code (`api/core/workflow/enums.py` and related files).

## NodeType (29 values)

**Source:** `api/core/workflow/enums.py`

| Enum Name | DSL Value | Category |
|-----------|-----------|----------|
| `START` | `start` | Entry |
| `END` | `end` | Response |
| `ANSWER` | `answer` | Response |
| `LLM` | `llm` | Processing |
| `KNOWLEDGE_RETRIEVAL` | `knowledge-retrieval` | Data |
| `KNOWLEDGE_INDEX` | `knowledge-index` | Data |
| `IF_ELSE` | `if-else` | Branching |
| `CODE` | `code` | Processing |
| `TEMPLATE_TRANSFORM` | `template-transform` | Processing |
| `QUESTION_CLASSIFIER` | `question-classifier` | Branching |
| `HTTP_REQUEST` | `http-request` | External |
| `TOOL` | `tool` | External |
| `DATASOURCE` | `datasource` | Data |
| `VARIABLE_AGGREGATOR` | `variable-aggregator` | Variables |
| `LEGACY_VARIABLE_AGGREGATOR` | `variable-assigner` | Variables (legacy) |
| `LOOP` | `loop` | Container |
| `LOOP_START` | `loop-start` | Internal |
| `LOOP_END` | `loop-end` | Internal |
| `ITERATION` | `iteration` | Container |
| `ITERATION_START` | `iteration-start` | Internal |
| `PARAMETER_EXTRACTOR` | `parameter-extractor` | Processing |
| `VARIABLE_ASSIGNER` | `assigner` | Variables (v2) |
| `DOCUMENT_EXTRACTOR` | `document-extractor` | Processing |
| `LIST_OPERATOR` | `list-operator` | Processing |
| `AGENT` | `agent` | Processing |
| `TRIGGER_WEBHOOK` | `trigger-webhook` | Trigger |
| `TRIGGER_SCHEDULE` | `trigger-schedule` | Trigger |
| `TRIGGER_PLUGIN` | `trigger-plugin` | Trigger |
| `HUMAN_INPUT` | `human-input` | Interaction |

### Trigger Nodes
Nodes where `is_trigger_node` = True: `trigger-webhook`, `trigger-schedule`, `trigger-plugin`

### Start Nodes (Entry Points)
Nodes where `is_start_node` = True: `start`, `datasource`, `trigger-webhook`, `trigger-schedule`, `trigger-plugin`

## NodeExecutionType (5 values)

| Value | Description | Nodes |
|-------|-------------|-------|
| `executable` | Regular nodes that execute and produce outputs | llm, code, http-request, tool, knowledge-retrieval, etc. |
| `response` | Stream outputs to user | answer, end |
| `branch` | Choose different execution paths | if-else, question-classifier |
| `container` | Manage subgraphs | iteration, loop |
| `root` | Workflow entry points | start, triggers, datasource |

## ErrorStrategy (2 values)

| Value | Description |
|-------|-------------|
| `fail-branch` | Route to fail-branch edge on error |
| `default-value` | Use configured default values on error |

**WARNING:** Values `"abort"` and `"retry"` do NOT exist. Some third-party skills incorrectly document these.

## FailBranchSourceHandle (2 values)

| Value | Description |
|-------|-------------|
| `fail-branch` | Edge handle for error path |
| `success-branch` | Edge handle for success path |

## WorkflowType (3 values)

| Value | Description |
|-------|-------------|
| `workflow` | One-shot workflow |
| `chat` | Conversational workflow (maps to advanced-chat mode) |
| `rag-pipeline` | RAG indexing pipeline |

## WorkflowExecutionStatus (7 values)

| Value | Description | Terminal? |
|-------|-------------|-----------|
| `scheduled` | Queued for execution | No |
| `running` | Currently executing | No |
| `succeeded` | Completed without errors | Yes |
| `failed` | Completed with errors | Yes |
| `stopped` | Manually stopped by user | Yes |
| `partial-succeeded` | Errors occurred but were handled (fail-branch/default-value) | Yes |
| `paused` | Paused for human input | No |

### State Transitions
```
[*] → scheduled → running → succeeded → [*]
                         → failed → [*]
                         → stopped → [*]
                         → partial-succeeded → [*]
                         → paused → running (resumed)
                                  → stopped
scheduled → stopped
```

## WorkflowNodeExecutionStatus (8 values)

| Value | Description |
|-------|-------------|
| `pending` | Scheduled but not executing |
| `running` | Currently executing |
| `succeeded` | Completed successfully |
| `failed` | Failed with error |
| `exception` | Unexpected exception |
| `stopped` | Manually stopped |
| `paused` | Paused for input |
| `retry` | Legacy: being retried |

## OutputVariableType (15 values)

| Value | Description |
|-------|-------------|
| `string` | Text value |
| `number` | Float/int |
| `integer` | Integer only |
| `secret` | Encrypted string |
| `boolean` | True/false |
| `object` | JSON object |
| `file` | Single file |
| `array` | Generic array |
| `array[string]` | String array |
| `array[number]` | Number array |
| `array[object]` | Object array |
| `array[boolean]` | Boolean array |
| `array[file]` | File array |
| `any` | Any type |
| `array[any]` | Array of any |

## DefaultValueType (7 values)

Used in `error_strategy: "default-value"` configurations:

| Value | Description |
|-------|-------------|
| `string` | Text fallback |
| `number` | Numeric fallback |
| `object` | JSON object fallback |
| `array[number]` | Number array fallback |
| `array[string]` | String array fallback |
| `array[object]` | Object array fallback |
| `array[file]` | File array fallback |

## Operation (11 values) — Variable Assigner v2

**Source:** `api/core/workflow/nodes/variable_assigner/v2/enums.py`

| Value | Applies To | Description |
|-------|-----------|-------------|
| `over-write` | All types | Replace entire value |
| `clear` | All types | Set to empty/null |
| `append` | array, string | Add element or concat |
| `extend` | array | Merge another array |
| `set` | object | Set object key |
| `+=` | number | Add |
| `-=` | number | Subtract |
| `*=` | number | Multiply |
| `/=` | number | Divide |
| `remove-first` | array | Remove first element |
| `remove-last` | array | Remove last element |

## InputType (2 values) — Variable Assigner v2

| Value | Description |
|-------|-------------|
| `variable` | Value is a variable selector (list[str]) |
| `constant` | Value is a literal |

## FilterOperator (16 values) — List Operator

**Source:** `api/core/workflow/nodes/list_operator/entities.py`

### String Operators
| Value | Description |
|-------|-------------|
| `contains` | String contains substring |
| `not contains` | String does not contain |
| `start with` | String starts with |
| `end with` | String ends with |
| `is` | Exact match |
| `is not` | Not exact match |
| `in` | Value in list |
| `not in` | Value not in list |
| `empty` | Value is empty |
| `not empty` | Value is not empty |

### Number Operators
| Value | Description |
|-------|-------------|
| `=` | Equal |
| `≠` | Not equal |
| `<` | Less than |
| `>` | Greater than |
| `≥` | Greater than or equal |
| `≤` | Less than or equal |

## SupportedComparisonOperator — Knowledge Retrieval Metadata Filtering

Extends FilterOperator with time operators:

| Value | Description |
|-------|-------------|
| `before` | Time is before |
| `after` | Time is after |
| *(plus all FilterOperator values)* | |

## ErrorHandleMode (3 values) — Iteration

| Value | Behavior |
|-------|----------|
| `terminated` | Stop on first error (default) |
| `continue-on-error` | Continue, null for failed items |
| `remove-abnormal-output` | Continue, remove failed items |

## LoopCompletedReason (2 values)

| Value | Description |
|-------|-------------|
| `loop_break` | Break condition was met |
| `loop_completed` | Maximum iterations reached |

## Method — Trigger Webhook

| Value |
|-------|
| `get` |
| `post` |
| `head` |
| `patch` |
| `put` |
| `delete` |

## ContentType — Trigger Webhook

| Value |
|-------|
| `application/json` |
| `multipart/form-data` |
| `application/x-www-form-urlencoded` |
| `text/plain` |
| `application/octet-stream` |

## SystemVariableKey (14 values)

| Key | Description |
|-----|-------------|
| `query` | User's message (advanced-chat only) |
| `files` | Uploaded files |
| `conversation_id` | Conversation ID (advanced-chat only) |
| `user_id` | User ID |
| `dialogue_count` | Turn count (advanced-chat only) |
| `app_id` | Application ID |
| `workflow_id` | Workflow ID |
| `workflow_run_id` | Execution run ID |
| `timestamp` | Unix timestamp |
| `document_id` | Document ID (RAG Pipeline) |
| `original_document_id` | Original document ID (RAG Pipeline) |
| `batch` | Batch ID (RAG Pipeline) |
| `dataset_id` | Dataset ID (RAG Pipeline) |
| `datasource_type` | Datasource type (RAG Pipeline) |
| `datasource_info` | Datasource info (RAG Pipeline) |
| `invoke_from` | Invocation source (RAG Pipeline) |
