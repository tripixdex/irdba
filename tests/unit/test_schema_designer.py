from pathlib import Path

from profiling.csv_profiler import profile_csv
from profiling.stats import detect_primary_key_candidates
from schema.designer import design_table_schema


def test_schema_designer_customer_pk():
    csv_path = Path("tests/fixtures/simple_customer.csv")

    profile = profile_csv(csv_path)
    pk_candidates = detect_primary_key_candidates(profile)

    schema = design_table_schema(
        table_name="customer",
        profile=profile,
        pk_candidates=pk_candidates,
    )

    assert schema["primary_key"] == "customer_id"

    pk_column = schema["columns"]["customer_id"]
    assert pk_column["type"] == "INTEGER"
    assert pk_column["nullable"] is False
