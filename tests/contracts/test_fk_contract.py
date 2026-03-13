from pathlib import Path

from src.profiling.csv_profiler import profile_csv
from src.profiling.stats import detect_primary_key_candidates
from src.schema.designer import design_table_schema
from src.schema.matcher import detect_foreign_keys


def test_fk_detection_contract():
    customer_csv = Path("tests/fixtures/simple_customer.csv")
    orders_csv = Path("tests/fixtures/simple_orders.csv")

    profiles = {}
    schemas = {}

    for csv in [customer_csv, orders_csv]:
        profile = profile_csv(csv)
        table = csv.stem

        profiles[table] = profile

        pk = detect_primary_key_candidates(profile)
        schemas[table] = design_table_schema(
            table_name=table,
            profile=profile,
            pk_candidates=pk,
        )

    fks = detect_foreign_keys(schemas, profiles)

    assert isinstance(fks, list)

    required_keys = {
        "from_table",
        "from_column",
        "to_table",
        "to_column",
        "confidence",
        "reason",
        "signals",
    }

    for fk in fks:
        assert required_keys.issubset(fk.keys())

        assert 0 < fk["confidence"] <= 1
        assert isinstance(fk["reason"], list)

        for key in [
            "name_similarity",
            "type_match",
            "cardinality_match",
            "value_overlap",
        ]:
            assert 0 <= fk["signals"][key] <= 1
