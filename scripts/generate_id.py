#!/usr/bin/env python3
"""Generate unique node IDs for Dify workflow DSL files.

Usage:
    python generate_id.py              # Generate 1 ID
    python generate_id.py 5            # Generate 5 IDs
    python generate_id.py 5 --prefix   # Generate 5 IDs with descriptive prefix
"""

import sys
import time


def generate_id() -> str:
    """Generate a unique timestamp-based node ID."""
    return str(int(time.time() * 1000))[-10:]


def generate_ids(count: int = 1) -> list[str]:
    """Generate multiple unique IDs with small time offsets."""
    ids = []
    for i in range(count):
        # Add small offset to ensure uniqueness
        ts = int(time.time() * 1000) + i
        ids.append(str(ts)[-10:])
    return ids


def generate_edge_id(source: str, target: str, source_handle: str = "source", target_handle: str = "target") -> str:
    """Generate an edge ID from source and target info."""
    return f"{source}-{target}-{source_handle}-{target_handle}"


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    show_prefix = "--prefix" in sys.argv

    ids = generate_ids(count)

    if show_prefix:
        labels = [
            "start", "llm", "code", "end", "if-else",
            "knowledge-retrieval", "answer", "iteration",
            "iteration-start", "tool", "agent", "template-transform",
            "http-request", "variable-aggregator", "assigner",
            "parameter-extractor", "question-classifier", "document-extractor",
            "list-operator", "loop", "loop-start", "loop-end",
            "human-input", "trigger-webhook", "trigger-schedule",
        ]
        for i, node_id in enumerate(ids):
            label = labels[i] if i < len(labels) else f"node-{i}"
            print(f"{label}: \"{node_id}\"")
    else:
        for node_id in ids:
            print(f"\"{node_id}\"")
