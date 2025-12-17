from src.schema.fk_graph import build_fk_graph, topological_sort


def test_fk_graph_toposort():
    fks = [
        {"from_table": "orders", "to_table": "customers"},
        {"from_table": "payments", "to_table": "orders"},
    ]

    graph = build_fk_graph(fks)
    order = topological_sort(graph)

    assert order.index("customers") < order.index("orders")
    assert order.index("orders") < order.index("payments")
