from pathlib import Path
from profiling.csv_profiler import profile_csv


def test_profile_csv_contract():
    profile = profile_csv(Path("tests/fixtures/simple_customer.csv"))

    # верхний уровень
    assert isinstance(profile, dict)
    assert "file" in profile
    assert "row_count" in profile
    assert "column_count" in profile
    assert "delimiter" in profile
    assert "columns" in profile

    assert isinstance(profile["columns"], dict)
    assert profile["column_count"] == len(profile["columns"])

    # контракт по колонкам
    for name, col in profile["columns"].items():
        assert isinstance(name, str)
        assert isinstance(col, dict)

        for key in [
            "nullable",
            "nulls",
            "null_percent",
            "unique",
            "sample",
            "inferred_type",
        ]:
            assert key in col, f"{name}: missing {key}"
