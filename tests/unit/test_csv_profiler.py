from pathlib import Path
from profiling.csv_profiler import profile_csv


def test_profile_csv_basic():
    csv_path = Path("tests/fixtures/simple_customer.csv")

    profile = profile_csv(csv_path)

    assert profile["row_count"] == 3
    assert "customer_id" in profile["columns"]
    assert profile["columns"]["customer_id"]["nullable"] is False
    assert profile["columns"]["customer_id"]["type"] == "INTEGER"
    assert profile["columns"]["имя"]["type"] == "TEXT"