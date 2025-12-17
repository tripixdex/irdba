from src.sql.ddl_generator import generate_create_table_sql


def test_generate_create_table_sql_contract():
    schema = {
        "table": "customer",
        "columns": {
            "customer_id": {"type": "INTEGER", "nullable": False},
            "name": {"type": "TEXT", "nullable": False},
            "region_id": {"type": "INTEGER", "nullable": True},
        },
        "primary_key": ["customer_id"],
        "foreign_keys": [
            {
                "column": "region_id",
                "ref_table": "region",
                "ref_column": "id",
            }
        ],
    }

    sql = generate_create_table_sql(schema)

    assert isinstance(sql, str)

    assert "CREATE TABLE customer" in sql
    assert "customer_id INTEGER" in sql
    assert "PRIMARY KEY (customer_id)" in sql
    assert "FOREIGN KEY (region_id)" in sql
    assert "REFERENCES region(id)" in sql
