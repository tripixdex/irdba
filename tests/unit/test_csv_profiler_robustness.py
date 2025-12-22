from pathlib import Path
import pytest

from src.profiling.csv_profiler import profile_csv


def test_empty_csv_raises(tmp_path: Path):
    p = tmp_path / "empty.csv"
    p.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        profile_csv(p)


def test_invalid_delimiter_header_raises(tmp_path: Path):
    p = tmp_path / "bad.csv"
    p.write_text("a#b#c\n1#2#3\n", encoding="utf-8")
    with pytest.raises(ValueError):
        profile_csv(p)


def test_ragged_row_more_columns_than_header_raises(tmp_path: Path):
    p = tmp_path / "ragged.csv"
    p.write_text("a;b\n1;2;3\n", encoding="utf-8")
    with pytest.raises(ValueError):
        profile_csv(p)


def test_missing_values_do_not_crash(tmp_path: Path):
    p = tmp_path / "missing.csv"
    # second column missing in row 1
    p.write_text("a;b\n1;\n2;3\n", encoding="utf-8")
    prof = profile_csv(p)
    assert prof["row_count"] == 2
    assert "a" in prof["columns"]
    assert "b" in prof["columns"]
    assert prof["columns"]["b"]["nullable"] is True
