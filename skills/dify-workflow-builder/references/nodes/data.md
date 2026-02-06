# Data Nodes

Nodes for retrieving, indexing, and extracting data from external sources.

**Source:** `api/core/workflow/nodes/*/entities.py` (Dify v1.12+)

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
