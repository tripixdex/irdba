import sqlite3
from src.sql.ddl_generator import generate_create_table_sql


def test_create_table_sql_executes_in_sqlite():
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

    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    # reference table
    cur.execute(
        "CREATE TABLE region (id INTEGER PRIMARY KEY);"
    )

    # main table
    cur.execute(sql)

    # sqlite introspection
    cur.execute("PRAGMA table_info(customer);")
    cols = cur.fetchall()

    names = {c[1] for c in cols}
    assert names == {"customer_id", "name", "region_id"}

    conn.close()
