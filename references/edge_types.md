# Edge Types Reference

Complete guide to edge patterns in Dify workflows.

## Edge Structure

```yaml
- data:
    sourceType: string        # NodeType of source node
    targetType: string        # NodeType of target node
    isInIteration: false      # true if both nodes are inside an iteration container
    isInLoop: false           # true if both nodes are inside a loop container
  id: string                  # Unique ID
  source: string              # Source node ID
  sourceHandle: string        # Output handle (see patterns below)
  target: string              # Target node ID
  targetHandle: target        # Always "target"
  type: custom
  zIndex: 0
```

## Edge ID Convention

Format: `"{source_id}-{target_id}-{sourceHandle}-{targetHandle}"`

Example: `"1732000003-1732000099-source-target"`

## sourceHandle Patterns

### Sequential (Default)

Most nodes have a single output: `sourceHandle: "source"`

```yaml
# start → llm
- source: "1732000001"
  sourceHandle: source
  target: "1732000003"
  targetHandle: target
  data:
    sourceType: start
    targetType: llm
    isInIteration: false
    isInLoop: false
```

**Applies to:** start, llm, code, template-transform, http-request, tool, knowledge-retrieval, variable-aggregator, assigner, parameter-extractor, document-extractor, list-operator, answer, agent, datasource, human-input, iteration, loop

### Branching: if-else

Uses `case_id` for each case, `"false"` for the else branch.

```yaml
# if-else → branch A (case match)
- source: "1732000005"
  sourceHandle: "case-english"         # case_id from Case object
  target: "1732000010"
  targetHandle: target
  data:
    sourceType: if-else
    targetType: llm

# if-else → branch B (else)
- source: "1732000005"
  sourceHandle: "false"                # Always "false" for else
  target: "1732000011"
  targetHandle: target
  data:
    sourceType: if-else
    targetType: llm
```

### Branching: question-classifier

Uses `ClassConfig.id` for each classification class.

```yaml
# question-classifier → technical support
- source: "1732000007"
  sourceHandle: "cls-technical"        # ClassConfig.id
  target: "1732000020"
  targetHandle: target
  data:
    sourceType: question-classifier
    targetType: llm

# question-classifier → billing
- source: "1732000007"
  sourceHandle: "cls-billing"
  target: "1732000021"
  targetHandle: target
  data:
    sourceType: question-classifier
    targetType: llm
```

### Error Handling: fail-branch

When a node has `error_strategy: "fail-branch"`, it gets two handles:
- `"success-branch"` — normal execution path
- `"fail-branch"` — error execution path

```yaml
# llm success path
- source: "1732000003"
  sourceHandle: "success-branch"       # FailBranchSourceHandle.SUCCESS
  target: "1732000099"
  targetHandle: target
  data:
    sourceType: llm
    targetType: end

# llm failure path
- source: "1732000003"
  sourceHandle: "fail-branch"          # FailBranchSourceHandle.FAILED
  target: "1732000050"
  targetHandle: target
  data:
    sourceType: llm
    targetType: variable-aggregator
```

**Node configuration for fail-branch:**
```yaml
- data:
    type: llm
    title: LLM Call
    error_strategy: fail-branch        # Enables fail-branch handles
    # ... other fields ...
```

### Container: Iteration

Edges between nodes inside an iteration container must set `isInIteration: true`.

```yaml
# iteration-start → processing node (inside iteration)
- source: "1732000019"
  sourceHandle: source
  target: "1732000020"
  targetHandle: target
  data:
    sourceType: iteration-start
    targetType: llm
    isInIteration: true                # Inside iteration
    isInLoop: false
```

### Container: Loop

Edges between nodes inside a loop container must set `isInLoop: true`.

```yaml
# loop-start → processing node (inside loop)
- source: "1732000026"
  sourceHandle: source
  target: "1732000027"
  targetHandle: target
  data:
    sourceType: loop-start
    targetType: code
    isInIteration: false
    isInLoop: true                     # Inside loop
```

## Handle Summary Table

| Source Node Type | sourceHandle Value | When |
|-----------------|-------------------|------|
| Most nodes | `"source"` | Default single output |
| if-else | `"{case_id}"` | Each case branch |
| if-else | `"false"` | Else/default branch |
| question-classifier | `"{class_id}"` | Each classification class |
| Any (error_strategy=fail-branch) | `"success-branch"` | Success path |
| Any (error_strategy=fail-branch) | `"fail-branch"` | Error path |

**targetHandle** is always `"target"` for all node types.

## Common Edge Patterns

### Linear Chain
```
start → llm → end
```
2 edges, all `sourceHandle: "source"`

### Diamond (Branching + Merging)
```
start → if-else → [llm-A] → variable-aggregator → end
               → [llm-B] ↗
```
5 edges: start→if-else (source), if-else→llm-A (case_id), if-else→llm-B (false), llm-A→agg (source), llm-B→agg (source)

### Error Recovery
```
start → llm (fail-branch) → [success: end]
                           → [fail: code-fallback → end]
```
4 edges: start→llm (source), llm→end (success-branch), llm→code (fail-branch), code→end (source)

### Iteration
```
start → iteration [iteration-start → llm] → end
```
3 outer edges + 1 inner edge (isInIteration: true)
