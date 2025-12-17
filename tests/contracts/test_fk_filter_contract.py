from src.schema.fk_filter import normalize_foreign_keys


def test_fk_filter_removes_mirrors_and_weak():
    fks = [
        {
            "from_table": "orders",
            "from_column": "customer_id",
            "to_table": "customer",
            "to_column": "customer_id",
            "confidence": 1.0,
        },
        {
            "from_table": "customer",
            "from_column": "customer_id",
            "to_table": "orders",
            "to_column": "customer_id",
            "confidence": 0.7,
        },
        {
            "from_table": "orders",
            "from_column": "region_id",
            "to_table": "customer",
            "to_column": "region_id",
            "confidence": 0.5,
        },
    ]

    result = normalize_foreign_keys(fks)

    assert len(result) == 1
    fk = result[0]

    assert fk["from_table"] == "orders"
    assert fk["to_table"] == "customer"
    assert fk["confidence"] == 1.0
