from src.schema.ddl_generator import generate_schema_ddl


def test_ddl_generation_order():
    schemas = {
        "customer": {
            "table_name": "customer",
            "columns": {
                "customer_id": {"type": "INTEGER", "nullable": False},
            },
            "primary_key": ["customer_id"],
        },
        "orders": {
            "table_name": "orders",
            "columns": {
                "order_id": {"type": "INTEGER", "nullable": False},
                "customer_id": {"type": "INTEGER", "nullable": False},
            },
            "primary_key": ["order_id"],
        },
    }

    fks = [
        {
            "from_table": "orders",
            "from_column": "customer_id",
            "to_table": "customer",
            "to_column": "customer_id",
        }
    ]

    ddl = generate_schema_ddl(schemas, fks)

    customer_pos = next(i for i, s in enumerate(ddl) if "CREATE TABLE customer" in s)
    orders_pos = next(i for i, s in enumerate(ddl) if "CREATE TABLE orders" in s)

    assert customer_pos < orders_pos
