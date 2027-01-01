"""Dependency graph, centrality ranking, entry-point & reading-order builder (networkx)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import networkx as nx

from core.schemas.inventory import FileEntry, ImportEdge

_ENTRY_FILENAMES = frozenset(
    {
        "main.py",
        "app.py",
        "server.py",
        "manage.py",
        "cli.py",
        "wsgi.py",
        "asgi.py",
        "main.ts",
        "main.js",
        "index.ts",
        "index.js",
        "server.ts",
        "server.js",
        "app.ts",
        "app.tsx",
        "app.js",
        "page.tsx",
        "layout.tsx",
        "main.go",
    }
)
_CONFIG_PATTERN = re.compile(
    r"(?i)(^|/)(config|settings|env|constants|schemas|models|types)(/|\.|$)"
)


@dataclass(frozen=True)
class GraphAnalysis:
    """Computed graph signals fed into Cartographer, Roadmap Architect & RepoInventory."""

    centrality_scores: dict[str, float]
    entry_points: list[str]
    reading_order: list[str]
    cycles: list[list[str]]


def _is_entry_point(file: FileEntry) -> bool:
    name = Path(file.path).name.lower()
    if name in _ENTRY_FILENAMES:
        return True
    return any(sym.kind == "route" for sym in file.symbols)


def _safe_reading_order(graph: nx.DiGraph, centrality: dict[str, float]) -> list[str]:
    """Produce a foundation-first reading order (tolerates circular imports!).

    Direction in graph: A -> B means "file A imports file B".
    So B (dependency/foundation) should generally be read BEFORE A (caller/route).
    """
    if graph.number_of_nodes() == 0:
        return []

    # Reverse edge direction so dependencies come first in topological order.
    reversed_graph = graph.reverse(copy=True)
    if nx.is_directed_acyclic_graph(reversed_graph):
        # lexicographical_topological_sort gives deterministic output every run.
        return list(
            nx.lexicographical_topological_sort(
                reversed_graph,
                key=lambda node: (
                    0 if _CONFIG_PATTERN.search(node) else 1,
                    -centrality.get(node, 0.0),
                    node,
                ),
            )
        )

    # Real repos often have circular imports — fall back gracefully to layered heuristic:
    # config/schema files first -> highest-imported core files -> remaining files.
    return sorted(
        graph.nodes,
        key=lambda node: (
            0 if _CONFIG_PATTERN.search(node) else 1,
            -centrality.get(node, 0.0),
            node,
        ),
    )


def build_dependency_graph(
    files: list[FileEntry],
    imports: list[ImportEdge],
) -> GraphAnalysis:
    """Build a directed internal import graph and compute centrality, entries & order."""
    graph = nx.DiGraph()
    valid_paths = {f.path for f in files}

    for f in files:
        graph.add_node(f.path)

    for edge in imports:
        if (
            edge.is_internal
            and edge.source_path in valid_paths
            and edge.target in valid_paths
            and edge.source_path != edge.target
        ):
            # Edge A -> B means "A imports B"
            graph.add_edge(edge.source_path, edge.target)

    # Centrality: PageRank highlights heavily imported core files (safe on empty graphs).
    if graph.number_of_nodes() == 0:
        centrality: dict[str, float] = {}
    elif graph.number_of_edges() == 0:
        # Uniform fallback if no internal imports resolved.
        uniform = round(1.0 / graph.number_of_nodes(), 4)
        centrality = {node: uniform for node in graph.nodes}
    else:
        raw_pr = nx.pagerank(graph)
        centrality = {node: round(float(score), 4) for node, score in raw_pr.items()}

    # Cap cycle listing so weird spaghetti repos never blow up memory.
    cycles: list[list[str]] = []
    for cyc in nx.simple_cycles(graph):
        cycles.append(cyc)
        if len(cycles) >= 10:
            break

    entry_points = sorted(f.path for f in files if _is_entry_point(f))
    reading_order = _safe_reading_order(graph, centrality)

    return GraphAnalysis(
        centrality_scores=centrality,
        entry_points=entry_points,
        reading_order=reading_order,
        cycles=cycles,
    )