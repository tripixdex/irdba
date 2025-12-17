from typing import List, Dict, Any
from collections import defaultdict, deque


def build_fk_graph(fks: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    """
    Graph direction:
    referenced table (PK) -> dependent table (FK)
    """
    graph = defaultdict(list)

    for fk in fks:
        parent = fk["to_table"]     # PK table
        child = fk["from_table"]    # FK table

        if child not in graph[parent]:
            graph[parent].append(child)

        graph.setdefault(child, [])

    return graph


def topological_sort(graph: Dict[str, List[str]]) -> List[str]:
    indegree = defaultdict(int)

    for src, targets in graph.items():
        indegree.setdefault(src, 0)
        for t in targets:
            indegree[t] += 1

    queue = deque([n for n, d in indegree.items() if d == 0])
    result = []

    while queue:
        node = queue.popleft()
        result.append(node)

        for neigh in graph.get(node, []):
            indegree[neigh] -= 1
            if indegree[neigh] == 0:
                queue.append(neigh)

    if len(result) != len(indegree):
        raise ValueError("Cycle detected in FK graph")

    return result
