#!/usr/bin/env python3
"""Generate each workflow's architecture diagrams (light and dark SVG) from its JSON.

Every diagram is derived from the workflow export, so the two cannot drift. Run
with --check in CI to fail when a README or diagram is stale. Only Python is
needed. Stage names for the headline workflows live in diagram_stages.json.

    python3 scripts/generate_diagrams.py           # rewrite READMEs in place
    python3 scripts/generate_diagrams.py --check    # exit 1 if any README is stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import diagram_svg

REPO_ROOT = Path(__file__).resolve().parent.parent

ARCH_START = "<!-- ARCHITECTURE:START -->"
ARCH_END = "<!-- ARCHITECTURE:END -->"

SVG_FILES = {"light": "architecture.svg", "dark": "architecture-dark.svg"}
STAGES_FILE = Path(__file__).with_name("diagram_stages.json")

# Mermaid lays sibling subgraphs out perpendicular to the flow direction, and
# GitHub scales a diagram down to the width of the README column. So a
# multi-island workflow drawn top-down spreads its islands sideways and the
# labels shrink into illegibility; drawn left-right the islands stack and the
# text stays readable. A single-island workflow has the opposite problem. Node
# count does not predict this — island count does. Measured on this repo:
#
#   rag_internal_knowledge_chatbot (3 islands)  TD 4777px wide -> 17% scale
#                                               LR 1215px wide -> 66% scale
#   daily_product_pricing_monitor  (1 island)   TD  802px wide -> 100% scale
#                                               LR 3423px wide -> 23% scale
DIRECTION_SINGLE_ISLAND = "TD"
DIRECTION_MULTI_ISLAND = "LR"

TRIGGER_TYPE_HINTS = ("trigger", "webhook")
SUBNODE_CONNECTION_PREFIX = "ai_"

# Node types whose main outputs carry a fixed meaning.
STATIC_OUTPUT_LABELS = {
    "if": ["true", "false"],
    "splitInBatches": ["done", "loop"],
    "compareDatasets": ["in A only", "same", "different", "in B only"],
}

DEFAULT_SENTIMENT_CATEGORIES = ["Positive", "Neutral", "Negative"]


def short_type(node: dict) -> str:
    """Last segment of the node type, so community nodes read like core ones."""
    return node["type"].rsplit(".", 1)[-1]


def is_trigger(node: dict) -> bool:
    t = short_type(node).lower()
    return any(hint in t for hint in TRIGGER_TYPE_HINTS)


def is_decision(node: dict) -> bool:
    return short_type(node) in {
        "if",
        "switch",
        "filter",
        "textClassifier",
        "sentimentAnalysis",
    }


def output_labels(node: dict, count: int) -> list[str | None]:
    """Human-readable label per main output index.

    n8n appends an error output as the last one when a node is configured with
    ``onError: continueErrorOutput``; ``continueRegularOutput`` folds failures
    into the normal output and adds nothing.
    """
    node_type = short_type(node)
    params = node.get("parameters", {})
    labels: list[str | None] = []

    if node_type in STATIC_OUTPUT_LABELS:
        labels = list(STATIC_OUTPUT_LABELS[node_type])
    elif node_type == "switch":
        rules = params.get("rules", {}).get("values", [])
        labels = [rule.get("outputKey") or f"output {i}" for i, rule in enumerate(rules)]
        if params.get("options", {}).get("fallbackOutput") == "extra":
            labels.append("fallback")
    elif node_type == "textClassifier":
        categories = params.get("categories", {}).get("categories", [])
        labels = [c.get("category") or f"category {i}" for i, c in enumerate(categories)]
        if params.get("options", {}).get("fallback") == "other":
            labels.append("other")
    elif node_type == "sentimentAnalysis":
        raw = params.get("options", {}).get("categories")
        labels = (
            [c.strip() for c in raw.split(",") if c.strip()]
            if raw
            else list(DEFAULT_SENTIMENT_CATEGORIES)
        )

    if node.get("onError") == "continueErrorOutput":
        # Everything before the error output is the success path. A node with no
        # other named outputs just reads success/error.
        if not labels:
            labels = ["success"]
        labels = labels + ["error"]

    labels = labels[:count] + [None] * max(0, count - len(labels))
    return labels


def build_graph(workflow: dict):
    """Return (nodes, main_edges, ai_edges) with sticky notes dropped."""
    nodes = [n for n in workflow.get("nodes", []) if short_type(n) != "stickyNote"]
    known = {n["name"] for n in nodes}
    by_name = {n["name"]: n for n in nodes}

    main_edges: list[tuple[str, str, str | None]] = []
    ai_edges: list[tuple[str, str, str]] = []

    for source, outputs in workflow.get("connections", {}).items():
        if source not in known:
            continue
        for connection_type, branches in outputs.items():
            branches = branches or []
            if connection_type == "main":
                labels = output_labels(by_name[source], len(branches))
                for index, branch in enumerate(branches):
                    for target in branch or []:
                        if target["node"] not in known:
                            continue
                        # A single-output node needs no label at all.
                        label = labels[index] if len(branches) > 1 else None
                        main_edges.append((source, target["node"], label))
            else:
                kind = connection_type
                if kind.startswith(SUBNODE_CONNECTION_PREFIX):
                    kind = kind[len(SUBNODE_CONNECTION_PREFIX) :]
                for branch in branches:
                    for target in branch or []:
                        if target["node"] in known:
                            ai_edges.append((source, target["node"], kind))

    return nodes, main_edges, ai_edges


def connected_components(names: list[str], edges) -> list[list[str]]:
    """Undirected components, each preserving the workflow's node order."""
    adjacency = defaultdict(set)
    for source, target, *_ in edges:
        adjacency[source].add(target)
        adjacency[target].add(source)

    seen: set[str] = set()
    components: list[list[str]] = []
    for name in names:
        if name in seen:
            continue
        stack, group = [name], []
        while stack:
            current = stack.pop()
            if current in seen:
                continue
            seen.add(current)
            group.append(current)
            stack.extend(n for n in adjacency[current] if n not in seen)
        components.append([n for n in names if n in set(group)])
    return components


def component_title(group: list[str], by_name: dict) -> str:
    """Name an island after what starts it, so nothing floats unexplained."""
    if any(short_type(by_name[n]) == "errorTrigger" for n in group):
        return "Error handling"

    triggers = [n for n in group if is_trigger(by_name[n])]
    if triggers:
        return " / ".join(triggers)

    # No trigger and no inbound path: helper or leftover nodes parked on the
    # canvas. Saying so is more useful than inventing a flow number for them.
    return "Unwired node" if len(group) == 1 else "Unwired fragment"


def render(workflow: dict, theme: str, stages=None) -> str:
    nodes, main_edges, ai_edges = build_graph(workflow)
    by_name = {n["name"]: n for n in nodes}
    components = connected_components(list(by_name), main_edges + ai_edges)
    titles = [component_title(group, by_name) for group in components]
    return diagram_svg.draw(nodes, main_edges, ai_edges, components, titles, theme, stages)


def build_section() -> str:
    note = (
        "\n> Pill = trigger, diamond or hexagon = decision. AI models, memory and "
        "tools are listed inside the step that uses them. Dashed lines go back "
        "round a loop.\n"
    )
    picture = (
        "<picture>\n"
        f'  <source media="(prefers-color-scheme: dark)" srcset="{SVG_FILES["dark"]}">\n'
        f'  <img alt="Architecture diagram" src="{SVG_FILES["light"]}">\n'
        "</picture>"
    )
    return f"{ARCH_START}\n## Architecture\n\n{picture}\n{note}{ARCH_END}"


NON_WORKFLOW_DIRS = {"scripts", "assets", "site", "_site"}


def workflow_dirs() -> list[Path]:
    return sorted(
        d
        for d in REPO_ROOT.iterdir()
        if d.is_dir() and not d.name.startswith(".") and d.name not in NON_WORKFLOW_DIRS
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify READMEs are up to date instead of rewriting them",
    )
    args = parser.parse_args()

    stale: list[str] = []
    problems: list[str] = []
    written = 0
    stages = json.loads(STAGES_FILE.read_text())

    for directory in workflow_dirs():
        readme = directory / "README.md"
        exports = sorted(directory.glob("*.json"))
        if not readme.exists() or not exports:
            problems.append(f"{directory.name}: missing README.md or workflow JSON")
            continue

        try:
            workflow = json.loads(exports[0].read_text())
        except json.JSONDecodeError as exc:
            problems.append(f"{exports[0]}: invalid JSON ({exc})")
            continue

        text = readme.read_text()
        pattern = re.compile(
            re.escape(ARCH_START) + r".*?" + re.escape(ARCH_END), re.DOTALL
        )
        if not pattern.search(text):
            problems.append(f"{readme}: no ARCHITECTURE markers")
            continue

        try:
            wanted = {
                directory / name: render(workflow, theme, stages.get(directory.name))
                for theme, name in SVG_FILES.items()
            }
        except ValueError as exc:
            problems.append(f"{directory.name}: {exc}")
            continue
        wanted[readme] = pattern.sub(lambda _: build_section(), text)

        changed = [p for p, body in wanted.items() if not p.exists() or p.read_text() != body]
        if not changed:
            continue
        if args.check:
            stale.append(directory.name)
        else:
            for path in changed:
                path.write_text(wanted[path])
            written += 1

    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)

    if args.check:
        for name in stale:
            print(f"STALE: {name} diagram does not match its workflow JSON")
        if stale or problems:
            print(
                f"\n{len(stale)} stale diagram(s). "
                "Run: python3 scripts/generate_diagrams.py",
                file=sys.stderr,
            )
            return 1
        print(f"All {len(workflow_dirs())} diagrams match their workflow JSON.")
        return 0

    print(f"Updated {written} workflow(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
