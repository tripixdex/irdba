from __future__ import annotations

from typing import Any, Dict, Iterable, List, Set


def build_fk_graph(fks: List[Dict[str, Any]]) -> Dict[str, Set[str]]:
    """
    Graph in "depends-on" form:
      graph[A] contains B if table A has FK referencing table B (A depends on B).
    """
    graph: Dict[str, Set[str]] = {}

    for fk in (fks or []):
        src = fk.get("from_table") or fk.get("src_table")
        dst = fk.get("to_table") or fk.get("ref_table")
        if not src or not dst or src == dst:
            continue

        graph.setdefault(src, set()).add(dst)
        graph.setdefault(dst, set())

    return graph


def topological_sort(graph: Dict[str, Set[str]]) -> List[str]:
    """
    Kahn's algorithm. Input: node -> set(dependencies).
    Output: dependencies first. Cycles are appended deterministically at the end.
    """
    deps: Dict[str, Set[str]] = {n: set(ds) for n, ds in (graph or {}).items()}

    # Ensure nodes appearing only as deps are present
    for ds in list(deps.values()):
        for d in ds:
            deps.setdefault(d, set())

    order: List[str] = []
    ready: List[str] = sorted([n for n, ds in deps.items() if not ds])

    while ready:
        n = ready.pop(0)
        order.append(n)

        for m in list(deps.keys()):
            if n in deps[m]:
                deps[m].remove(n)
                if not deps[m] and m not in order and m not in ready:
                    ready.append(m)
                    ready.sort()

    remaining = sorted([n for n in deps.keys() if n not in order])
    order.extend(remaining)
    return order


def topological_sort_tables(tables: Iterable[str], fks: List[Dict[str, Any]]) -> List[str]:
    graph = build_fk_graph(fks or [])
    for t in tables:
        graph.setdefault(t, set())
    return topological_sort(graph)
