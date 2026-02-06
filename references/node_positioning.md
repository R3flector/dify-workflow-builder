# Node Positioning Reference

Constants and algorithms for positioning nodes in Dify workflow canvas.

## Constants (from Dify frontend source)

**Source:** `web/app/components/workflow/constants.ts`

```
NODE_WIDTH         = 240      # Default node width in pixels
X_OFFSET           = 60       # Horizontal gap between nodes
Y_OFFSET           = 39       # Vertical gap between parallel nodes
NODE_WIDTH_X_OFFSET = 300     # NODE_WIDTH + X_OFFSET (total horizontal step)
START_INITIAL_POSITION = {x: 80, y: 282}  # Position of the start/trigger node
```

**Note:** In DSL, node `width` field is typically set to `244` (slightly wider than NODE_WIDTH for padding).

## Height Guidelines

Node height varies based on content:

| Node Type | Typical Height | Notes |
|-----------|---------------|-------|
| start (no variables) | 54 | Minimal |
| start (with variables) | 90-200 | +~30 per variable |
| end | 90-150 | +~20 per output |
| answer | 107 | Fixed |
| llm | 98 | Standard |
| code | 98 | Standard |
| if-else | 126-200 | +~30 per case |
| question-classifier | 178-250 | +~25 per class |
| http-request | 98 | Standard |
| tool | 98 | Standard |
| knowledge-retrieval | 98 | Standard |
| variable-aggregator | 98 | Standard |
| assigner | 98 | Standard |
| parameter-extractor | 178 | Taller due to params |
| template-transform | 98 | Standard |
| document-extractor | 54 | Minimal |
| list-operator | 98 | Standard |
| iteration (container) | 178+ | Depends on internal nodes |
| loop (container) | 200+ | Depends on internal nodes |
| iteration-start | 54 | Minimal internal node |
| agent | 178 | Taller due to config |
| human-input | 98 | Standard |
| trigger-webhook | 98 | Standard |
| trigger-schedule | 98 | Standard |

## Positioning Algorithms

### Linear Chain

```
Node 1: x = 80,  y = 282
Node 2: x = 380, y = 282   (80 + NODE_WIDTH_X_OFFSET)
Node 3: x = 680, y = 282   (380 + NODE_WIDTH_X_OFFSET)
Node 4: x = 980, y = 282   (680 + NODE_WIDTH_X_OFFSET)
```

Formula: `x = START_X + (step * NODE_WIDTH_X_OFFSET)`, `y = START_Y`

### Branching (if-else, question-classifier)

```
                    ┌── Branch A: x = 680, y = 182  (y - 100)
start → if-else ──┤
                    └── Branch B: x = 680, y = 382  (y + 100)
```

For N branches:
```python
center_y = 282
branch_spacing = 200  # Vertical space between branches
for i, branch in enumerate(branches):
    branch_y = center_y + (i - (N-1)/2) * branch_spacing
```

### Merging After Branch

Place the merge node (variable-aggregator, end) one step after the longest branch:
```
x = max(branch_node_x) + NODE_WIDTH_X_OFFSET
y = center_y  # Back to original y
```

### Container Nodes (Iteration, Loop)

Container nodes are wider to accommodate internal nodes:

```
Container:  x = 380, y = 200, width = 500-800, height = 178+
  Internal start:  x = 60,  y = 60  (relative to container)
  Internal node 1: x = 360, y = 60  (relative to container)
  Internal node 2: x = 660, y = 60  (relative to container)
```

Internal node positions are relative to the container. Use `parentId` to associate them.

Container width formula: `(internal_node_count * NODE_WIDTH_X_OFFSET) + 120`

### Viewport

Set viewport to frame the entire workflow:
```yaml
viewport:
  x: 0
  y: 0
  zoom: 0.7    # 0.5-1.0, smaller for larger workflows
```

## Example: 5-Node Linear Workflow

```yaml
graph:
  nodes:
    - id: "1732000001"
      position: { x: 80, y: 282 }    # Start
      width: 244
      height: 90
    - id: "1732000002"
      position: { x: 380, y: 282 }   # Knowledge Retrieval
      width: 244
      height: 98
    - id: "1732000003"
      position: { x: 680, y: 282 }   # LLM
      width: 244
      height: 98
    - id: "1732000004"
      position: { x: 980, y: 282 }   # Code
      width: 244
      height: 98
    - id: "1732000099"
      position: { x: 1280, y: 282 }  # End
      width: 244
      height: 90
  viewport:
    x: 0
    y: 0
    zoom: 0.7
```

## Example: Branching Workflow

```yaml
graph:
  nodes:
    - id: "1"
      position: { x: 80, y: 282 }    # Start
    - id: "2"
      position: { x: 380, y: 282 }   # if-else
    - id: "3"
      position: { x: 680, y: 182 }   # Branch A (y - 100)
    - id: "4"
      position: { x: 680, y: 382 }   # Branch B (y + 100)
    - id: "5"
      position: { x: 980, y: 282 }   # Merge (back to center)
```
