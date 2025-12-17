from src.schema.fk_calibration import calibrate_foreign_keys


def test_fk_calibration_removes_invalid():
    schemas = {
        "customer": {"primary_key": ["customer_id"]},
        "orders": {"primary_key": ["order_id"]},
    }

    fks = [
        {
            "from_table": "customer",
            "from_column": "customer_id",
            "to_table": "orders",
            "to_column": "customer_id",
            "confidence": 0.7,
            "signals": {
                "value_overlap": 0.6,
                "cardinality_match": 0.0,
            },
        },
        {
            "from_table": "orders",
            "from_column": "customer_id",
            "to_table": "customer",
            "to_column": "customer_id",
            "confidence": 1.0,
            "signals": {
                "value_overlap": 1.0,
                "cardinality_match": 1.0,
            },
        },
    ]

    result = calibrate_foreign_keys(fks, schemas)

    assert len(result) == 1
    fk = result[0]

    assert fk["from_table"] == "orders"
    assert fk["to_table"] == "customer"
