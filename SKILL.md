---
name: dify-workflow-builder
description: Generate production-quality Dify workflow DSL/YAML files with precise node schemas from Pydantic source models. Covers all 22+ node types for Dify v1.12+.
---

# Dify Workflow Builder

Expert skill for generating production-quality Dify DSL workflow files. Generates valid YAML configurations for Dify v1.12+ with precise node schemas derived from Pydantic source models.

## Quick Reference

| Reference | Description |
|-----------|-------------|
| [Node Types](references/node_types.md) | Full registry of 22+ nodes with exact Pydantic fields |
| [Workflow Structure](references/workflow_structure.md) | DSL top-level structure, app modes, features |
| [Edge Types](references/edge_types.md) | Edge patterns, sourceHandle rules, container edges |
| [Node Positioning](references/node_positioning.md) | Layout constants and algorithms |
| [Variables](references/variables.md) | Variable types, selectors, system vars, outputs |
| [Enums](references/enums.md) | All enum values from Dify source |
| [API Reference](references/api_reference.md) | Console API for DSL import/export |

## Mode Selection Guide

| Choose | When |
|--------|------|
| `workflow` | One-shot execution, batch processing, API-triggered tasks. Uses `start` → ... → `end`. |
| `advanced-chat` | Conversational UI, multi-turn dialogue, memory needed. Uses `start` → ... → `answer`. |

**Key differences:**
- `workflow` mode: No `sys.query`, no conversation memory, uses `end` node with explicit outputs
- `advanced-chat` mode: Has `sys.query`, `sys.conversation_id`, `sys.dialogue_count`, uses `answer` node for streaming response
- Only `advanced-chat` supports `conversation_variables` for session-persistent state

## Workflow Generation Process (5 Steps)

### Step 1: Define Type and Inputs

```yaml
app:
  mode: workflow | advanced-chat    # Choose based on use case
  name: "Workflow Name"
  description: "What this workflow does"
  icon: "🤖"
  icon_background: "#FFEAD5"
kind: app
version: "0.5.0"
```

Define start node variables based on user requirements:
```yaml
- data:
    type: start
    title: Start
    variables:
      - type: text-input | paragraph | select | number | file | file-list
        variable: input_name
        label: "Human-readable label"
        required: true
        max_length: 256           # for text-input/paragraph
        options: []               # for select
```

### Step 2: Design the Node Graph

Map the business logic to node types:
- **Data transformation:** code, template-transform, list-operator
- **AI processing:** llm, parameter-extractor, question-classifier, agent
- **External data:** knowledge-retrieval, http-request, tool, datasource
- **Flow control:** if-else, iteration, loop
- **Human interaction:** human-input
- **Output:** end (workflow) or answer (advanced-chat)

### Step 3: Generate Unique IDs

Every node needs a unique ID. Use the timestamp-based format:
```python
import time
node_id = str(int(time.time() * 1000))[-10:]  # e.g. "1732456789"
```

Or use `scripts/generate_id.py` for batch generation.

### Step 4: Configure Edges

Connect nodes with edges. Every edge needs:
```yaml
- data:
    sourceType: llm              # source node type
    targetType: end              # target node type
    isInIteration: false
    isInLoop: false
  id: "source_id-target_id-sourceHandle-targetHandle"
  source: "source_node_id"
  sourceHandle: source           # see sourceHandle patterns below
  target: "target_node_id"
  targetHandle: target           # always "target"
  type: custom
```

**sourceHandle patterns:**

| Node Type | Handle | Description |
|-----------|--------|-------------|
| Most nodes | `source` | Default output |
| if-else | `{case_id}` | Each case branch |
| if-else | `false` | Else branch |
| question-classifier | `{class_id}` | Each class |
| Any node with fail-branch | `success-branch` | Success path |
| Any node with fail-branch | `fail-branch` | Error path |

### Step 5: Add Positioning and Viewport

Use the layout constants from `references/node_positioning.md`:
```yaml
  position:
    x: 80     # START_INITIAL_POSITION.x for first node
    y: 282    # START_INITIAL_POSITION.y
  width: 244
  height: 98  # varies by node content
```

Each subsequent node: `x += NODE_WIDTH_X_OFFSET` (300)

## Common Workflow Patterns

### Pattern 1: Simple LLM Chain
```
start → llm → end/answer
```
Basic pattern for any LLM task. See `assets/simple_llm_workflow.yml`.

### Pattern 2: RAG (Retrieval-Augmented Generation)
```
start → knowledge-retrieval → llm → answer
```
Knowledge base search + LLM synthesis. See `assets/knowledge_rag_chatflow.yml`.

### Pattern 3: Conditional Branching
```
start → if-else → [branch A: llm-1] → end
                → [branch B: llm-2] → end
```
Route by conditions. Also works with question-classifier for intent routing. See `assets/conditional_workflow.yml`.

### Pattern 4: Error Handling
```
start → llm (error_strategy: fail-branch)
          → [success-branch] → end
          → [fail-branch] → variable-aggregator → end
```
Graceful degradation with fallback values. See `assets/error_handling_workflow.yml`.

### Pattern 5: Iteration
```
start → iteration [llm → code] → end
```
Process each item in a list. Supports parallel execution and 3 error modes. See `assets/iteration_workflow.yml`.

### Pattern 6: Loop with Break
```
start → loop [code → if-else → loop-end] → end
```
Repeat until condition met or max iterations. See `assets/loop_workflow.yml`.

### Pattern 7: Agent with Tools
```
start → agent(tools: [web-search, calculator]) → answer
```
Autonomous agent with function calling. See `assets/agent_chatflow.yml`.

### Pattern 8: Human-in-the-Loop
```
start → llm → human-input → code → end
```
Pause for human review/approval. See `assets/human_approval_workflow.yml`.

## LLM Prompt Templates

### Text-to-SQL
```
You are an expert SQL generator. Given the user's natural language question
and the database schema below, generate a valid SQL query.

Database schema:
{{#context#}}

User question:
{{#sys.query#}}

Rules:
1. Only generate SELECT queries (no INSERT, UPDATE, DELETE)
2. Use table aliases for readability
3. Include appropriate WHERE clauses
4. Return the SQL query only, no explanations
```

### Data Extraction
```
Extract the following structured data from the input text.
Return the result as a valid JSON object matching the specified schema.

Input text:
{{#1732456789.text#}}

Required fields:
- name (string): Full name of the entity
- date (string): Date in ISO 8601 format
- amount (number): Monetary amount
- category (string): One of [invoice, receipt, contract, other]

Return ONLY valid JSON, no markdown formatting.
```

### Summarization with Context
```
You are a professional summarizer. Create a concise summary of the following content,
preserving key facts and maintaining accuracy.

Context from knowledge base:
{{#context#}}

Original content:
{{#1732456789.text#}}

Requirements:
- Maximum 3 paragraphs
- Include all numerical data and dates
- Maintain the original tone
- Highlight any action items
```

## Quality Standards

### Required (MUST)
1. `version: "0.5.0"` — current DSL version
2. `mode: workflow | advanced-chat` — not `agent-chat`
3. Every node has unique `id` (string, timestamp-based)
4. Every edge references existing source and target node IDs
5. `workflow` mode uses `end` node, `advanced-chat` uses `answer` node
6. All `variable_selector` paths resolve to existing node outputs or system variables
7. `sourceHandle` matches node type pattern (see Edge Types reference)
8. `error_strategy` only uses `"fail-branch"` or `"default-value"` (NOT "abort" or "retry")
9. Container nodes (`iteration`, `loop`) have `start_node_id` pointing to internal start node
10. `assigner` (v2) has `version: "2"` field

### Recommended (SHOULD)
1. Use descriptive `title` for each node
2. Add `desc` field for complex nodes
3. Enable `retry_config` for unreliable external calls (http-request, tool)
4. Use `error_strategy: "fail-branch"` for non-critical paths
5. Set `is_parallel: true` for iteration when items are independent
6. Keep `parallel_nums` ≤ 10 to avoid rate limits
7. Use `conversation_variables` + `assigner` for session state in advanced-chat
8. Validate with `scripts/validate_workflow.py` before import

## Validation Checklist

### Structural
- [ ] Top-level has `app`, `kind`, `version`, `workflow` keys
- [ ] `version` is `"0.5.0"`
- [ ] `app.mode` is `"workflow"` or `"advanced-chat"`
- [ ] `workflow.graph` has `nodes`, `edges`, `viewport`
- [ ] Every node has `id`, `data.type`, `data.title`, `position`

### Edges
- [ ] Every edge `source` references an existing node ID
- [ ] Every edge `target` references an existing node ID
- [ ] `sourceHandle` matches the source node type pattern
- [ ] `targetHandle` is always `"target"`
- [ ] No duplicate edge IDs
- [ ] `isInIteration`/`isInLoop` set correctly for container children

### Variables
- [ ] All `variable_selector` paths resolve to existing outputs
- [ ] System variables match mode (`sys.query` only in `advanced-chat`)
- [ ] `conversation_variables` defined if used by `assigner` nodes
- [ ] `environment_variables` defined if referenced

### Mode-Specific
- [ ] `workflow` mode: has exactly one `start` node and at least one `end` node
- [ ] `advanced-chat` mode: has exactly one `start` node and at least one `answer` node
- [ ] No `answer` nodes in `workflow` mode
- [ ] No `end` nodes in `advanced-chat` mode (technically allowed but unusual)

### Error Handling
- [ ] `error_strategy` values are only `"fail-branch"` or `"default-value"`
- [ ] Nodes with `error_strategy: "fail-branch"` have both `success-branch` and `fail-branch` edges
- [ ] Nodes with `error_strategy: "default-value"` have `default_value` array configured
- [ ] `retry_config` has `retry_enabled: true` if retries are desired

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
