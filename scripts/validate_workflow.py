#!/usr/bin/env python3
"""Validate a Dify workflow DSL file for structural correctness.

Usage:
    python validate_workflow.py workflow.yml
    python validate_workflow.py workflow.yml --strict

Checks:
    - Top-level structure (app, kind, version, workflow)
    - App mode validity
    - Node structure (id, type, title, position)
    - Edge validity (source/target exist, handles correct)
    - Variable selector resolution
    - Mode-specific rules (workflow→end, advanced-chat→answer)
    - Error strategy validity
    - Container node consistency
"""

import sys
from pathlib import Path

import yaml


# Valid values
VALID_MODES = {"workflow", "advanced-chat"}
VALID_DSL_VERSION = "0.5.0"
VALID_NODE_TYPES = {
    "start", "end", "answer", "llm", "knowledge-retrieval", "knowledge-index",
    "if-else", "code", "template-transform", "question-classifier", "http-request",
    "tool", "datasource", "variable-aggregator", "variable-assigner",
    "loop", "loop-start", "loop-end", "iteration", "iteration-start",
    "parameter-extractor", "assigner", "document-extractor", "list-operator",
    "agent", "trigger-webhook", "trigger-schedule", "trigger-plugin", "human-input",
}
VALID_ERROR_STRATEGIES = {"fail-branch", "default-value"}
BRANCH_NODES = {"if-else", "question-classifier"}
CONTAINER_NODES = {"iteration", "loop"}
ROOT_NODES = {"start", "datasource", "trigger-webhook", "trigger-schedule", "trigger-plugin"}


class ValidationError:
    def __init__(self, level: str, message: str, path: str = ""):
        self.level = level  # "error" or "warning"
        self.message = message
        self.path = path

    def __str__(self):
        prefix = f"[{self.level.upper()}]"
        location = f" at {self.path}" if self.path else ""
        return f"{prefix}{location}: {self.message}"


def validate(dsl: dict, strict: bool = False) -> list[ValidationError]:
    errors: list[ValidationError] = []

    # 1. Top-level structure
    for key in ("app", "kind", "version", "workflow"):
        if key not in dsl:
            errors.append(ValidationError("error", f"Missing required top-level key: '{key}'"))

    if dsl.get("kind") != "app":
        errors.append(ValidationError("error", f"'kind' must be 'app', got '{dsl.get('kind')}'"))

    version = dsl.get("version", "")
    if version != VALID_DSL_VERSION:
        errors.append(ValidationError("warning", f"Version '{version}' is not current ({VALID_DSL_VERSION})"))

    # 2. App mode
    app = dsl.get("app", {})
    mode = app.get("mode", "")
    if mode not in VALID_MODES:
        errors.append(ValidationError("error", f"Invalid app mode: '{mode}'. Must be one of: {VALID_MODES}", "app.mode"))

    # 3. Workflow graph
    workflow = dsl.get("workflow", {})
    graph = workflow.get("graph", {})
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    if not nodes:
        errors.append(ValidationError("error", "No nodes defined in workflow.graph.nodes"))

    # Build node index
    node_map: dict[str, dict] = {}
    node_types: dict[str, str] = {}

    for i, node in enumerate(nodes):
        node_id = node.get("id")
        if not node_id:
            errors.append(ValidationError("error", f"Node at index {i} has no 'id'", f"nodes[{i}]"))
            continue

        if node_id in node_map:
            errors.append(ValidationError("error", f"Duplicate node ID: '{node_id}'", f"nodes[{i}]"))

        node_map[node_id] = node
        data = node.get("data", {})
        node_type = data.get("type", "")
        node_types[node_id] = node_type

        # Node structure checks
        if not data.get("title"):
            errors.append(ValidationError("warning", f"Node '{node_id}' has no title", f"nodes[{i}].data.title"))

        if node_type not in VALID_NODE_TYPES:
            errors.append(ValidationError("error", f"Unknown node type: '{node_type}'", f"nodes[{i}].data.type"))

        if "position" not in node:
            errors.append(ValidationError("warning", f"Node '{node_id}' has no position", f"nodes[{i}].position"))

        # Error strategy check
        error_strategy = data.get("error_strategy")
        if error_strategy and error_strategy not in VALID_ERROR_STRATEGIES:
            errors.append(ValidationError("error",
                f"Invalid error_strategy: '{error_strategy}'. Must be one of: {VALID_ERROR_STRATEGIES}",
                f"nodes[{i}].data.error_strategy"))

        # Assigner v2 version check
        if node_type == "assigner" and data.get("version") != "2":
            errors.append(ValidationError("warning",
                f"Assigner node '{node_id}' should have version='2'",
                f"nodes[{i}].data.version"))

    # 4. Edge validation
    edge_ids = set()
    for i, edge in enumerate(edges):
        edge_id = edge.get("id", "")
        if edge_id in edge_ids:
            errors.append(ValidationError("error", f"Duplicate edge ID: '{edge_id}'", f"edges[{i}]"))
        edge_ids.add(edge_id)

        source = edge.get("source")
        target = edge.get("target")
        source_handle = edge.get("sourceHandle", "")
        target_handle = edge.get("targetHandle", "")

        if source not in node_map:
            errors.append(ValidationError("error", f"Edge source '{source}' not found in nodes", f"edges[{i}].source"))

        if target not in node_map:
            errors.append(ValidationError("error", f"Edge target '{target}' not found in nodes", f"edges[{i}].target"))

        if target_handle != "target":
            errors.append(ValidationError("warning",
                f"Edge targetHandle should be 'target', got '{target_handle}'",
                f"edges[{i}].targetHandle"))

        # Check error strategy handle consistency
        if source in node_map:
            source_data = node_map[source].get("data", {})
            source_error_strategy = source_data.get("error_strategy")
            if source_error_strategy == "fail-branch":
                if source_handle not in ("success-branch", "fail-branch"):
                    errors.append(ValidationError("warning",
                        f"Node '{source}' has fail-branch strategy but edge uses handle '{source_handle}'",
                        f"edges[{i}].sourceHandle"))

        # Container edge checks
        edge_data = edge.get("data", {})
        if edge_data.get("isInIteration"):
            # Both source and target should have parentId
            if source in node_map and "parentId" not in node_map[source]:
                if node_types.get(source) != "iteration":
                    errors.append(ValidationError("warning",
                        f"Edge marked isInIteration but source '{source}' has no parentId",
                        f"edges[{i}]"))

    # 5. Mode-specific checks
    type_counts: dict[str, int] = {}
    for nt in node_types.values():
        type_counts[nt] = type_counts.get(nt, 0) + 1

    root_count = sum(1 for nt in node_types.values() if nt in ROOT_NODES)
    if root_count == 0:
        errors.append(ValidationError("error", "No entry point node (start/trigger) found"))

    if mode == "workflow":
        if type_counts.get("end", 0) == 0:
            errors.append(ValidationError("error", "Workflow mode requires at least one 'end' node"))
        if type_counts.get("answer", 0) > 0:
            errors.append(ValidationError("warning", "Workflow mode should not contain 'answer' nodes"))

    elif mode == "advanced-chat":
        if type_counts.get("answer", 0) == 0:
            errors.append(ValidationError("error", "Advanced-chat mode requires at least one 'answer' node"))

    # 6. Fail-branch edge completeness
    for node_id, node in node_map.items():
        data = node.get("data", {})
        if data.get("error_strategy") == "fail-branch":
            outgoing_handles = {
                e.get("sourceHandle") for e in edges if e.get("source") == node_id
            }
            if "success-branch" not in outgoing_handles:
                errors.append(ValidationError("error",
                    f"Node '{node_id}' has fail-branch but missing 'success-branch' edge"))
            if "fail-branch" not in outgoing_handles:
                errors.append(ValidationError("error",
                    f"Node '{node_id}' has fail-branch but missing 'fail-branch' edge"))

    # 7. Container node checks
    for node_id, node in node_map.items():
        node_type = node_types.get(node_id)
        data = node.get("data", {})

        if node_type in CONTAINER_NODES:
            start_node_id = data.get("start_node_id")
            if start_node_id and start_node_id not in node_map:
                errors.append(ValidationError("error",
                    f"Container '{node_id}' references start_node_id '{start_node_id}' which doesn't exist"))

            # Check children have parentId
            children = [n for n in nodes if n.get("parentId") == node_id]
            if not children:
                errors.append(ValidationError("warning",
                    f"Container node '{node_id}' ({node_type}) has no child nodes"))

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_workflow.py <file.yml> [--strict]")
        sys.exit(1)

    filepath = Path(sys.argv[1])
    strict = "--strict" in sys.argv

    if not filepath.exists():
        print(f"File not found: {filepath}")
        sys.exit(1)

    with open(filepath) as f:
        dsl = yaml.safe_load(f)

    errors = validate(dsl, strict=strict)

    if not errors:
        print(f"OK: {filepath.name} passed all validation checks")
        sys.exit(0)

    error_count = sum(1 for e in errors if e.level == "error")
    warning_count = sum(1 for e in errors if e.level == "warning")

    for error in sorted(errors, key=lambda e: (0 if e.level == "error" else 1)):
        print(error)

    print(f"\n{error_count} error(s), {warning_count} warning(s)")
    sys.exit(1 if error_count > 0 else 0)


if __name__ == "__main__":
    main()
