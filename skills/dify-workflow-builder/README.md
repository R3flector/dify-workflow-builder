# dify-workflow-builder

Agent skill for generating production-quality [Dify](https://dify.ai) workflow DSL/YAML files. All node schemas are derived directly from Dify's Pydantic source models, ensuring accuracy that no other skill or documentation provides.

**Target Dify version:** v1.12+ &nbsp;|&nbsp; **DSL version:** 0.5.0

## What it does

- Generates valid Dify DSL YAML files from natural language descriptions
- Covers all 22+ node types with exact field definitions from source code
- Includes 10 ready-to-import workflow templates for common patterns
- Validates generated workflows before import
- Provides complete reference for edges, variables, positioning, enums, and API

## Supported node types

| Category | Nodes |
|----------|-------|
| Entry | `start`, `trigger-webhook`, `trigger-schedule`, `trigger-plugin` |
| AI | `llm`, `agent`, `question-classifier`, `parameter-extractor` |
| Data | `knowledge-retrieval`, `knowledge-index`, `datasource`, `document-extractor` |
| Logic | `if-else`, `code`, `template-transform`, `http-request`, `tool`, `list-operator` |
| Flow | `iteration`, `loop`, `human-input` |
| Variables | `variable-aggregator`, `assigner` (v2) |
| Output | `end`, `answer` |

## Structure

```
SKILL.md                         # Main — process, patterns, quality standards
references/
  nodes/                         # Node schemas split by category
    _index.md                    # Node index + base fields
    entry.md                     # start, trigger-*
    output.md                    # end, answer
    ai.md                        # llm, agent, question-classifier, parameter-extractor
    data.md                      # knowledge-retrieval, knowledge-index, datasource, document-extractor
    logic.md                     # if-else, code, template-transform, http-request, tool, list-operator
    flow.md                      # iteration, loop, human-input
    variables_nodes.md           # variable-aggregator, assigner
  workflow_structure.md          # DSL v0.5.0 top-level structure
  edge_types.md                  # Edge patterns and sourceHandle rules
  node_positioning.md            # Layout constants from Dify frontend source
  variables.md                   # Variable types, selectors, system variables
  enums.md                       # All enum values (NodeType, ErrorStrategy, etc.)
  api_reference.md               # Console API and App API for import/export
assets/
  simple_llm_chatflow.yml        # start → LLM → answer
  simple_llm_workflow.yml        # start → LLM → end
  error_handling_workflow.yml    # fail-branch + variable-aggregator
  conditional_workflow.yml       # if-else branching
  knowledge_rag_chatflow.yml     # RAG: knowledge-retrieval → LLM → answer
  iteration_workflow.yml         # parallel iteration with error handling
  agent_chatflow.yml             # agent with tool calling
  loop_workflow.yml              # loop with break conditions
  trigger_webhook_workflow.yml   # webhook-triggered workflow
  human_approval_workflow.yml    # human-in-the-loop approval
scripts/
  validate_workflow.py           # DSL structure validation
```

## Installation

See the [main README](../../README.md) for installation instructions.

## Usage

Once installed, ask your agent:

> "Create a Dify workflow that takes a user question, searches a knowledge base, and returns an answer"

> "Generate a Dify DSL for a webhook-triggered workflow that processes incoming events"

> "Build a Dify chatflow with an agent that has access to web search and a calculator"

The skill provides the agent with all the context needed to generate valid, importable DSL files.

## Key corrections over existing skills

This skill was built by fact-checking against Dify source code. Notable corrections from previous community skills:

| Issue | Wrong | Correct |
|-------|-------|---------|
| DSL version | `0.3.0` / `0.1.4` | `0.5.0` |
| App mode for workflows | `agent-chat` | `advanced-chat` \| `workflow` |
| Node width constant | `244` | `240` |
| Error strategy values | `abort`, `retry` | `fail-branch`, `default-value` |
| variable-aggregator groups | "not groups" | `advanced_settings.groups` exists |

## Data sources

- **Node schemas:** `api/core/workflow/nodes/*/entities.py` (Pydantic models)
- **Enums:** `api/core/workflow/enums.py`
- **DSL version:** `api/services/app_dsl_service/service.py`
- **Frontend constants:** `web/app/components/workflow/constants.ts`

## License

MIT
