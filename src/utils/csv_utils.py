import csv
from typing import Iterable


_ALLOWED_DELIMITERS = ";,\t"


def detect_delimiter(sample_text: str) -> str:
    sample_text = sample_text or ""
    try:
        dialect = csv.Sniffer().sniff(sample_text, delimiters=_ALLOWED_DELIMITERS)
        if dialect.delimiter in _ALLOWED_DELIMITERS:
            return dialect.delimiter
    except Exception:
        pass

    if ";" in sample_text:
        return ";"
    if "," in sample_text:
        return ","
    if "\t" in sample_text:
        return "\t"

    raise ValueError("Cannot detect CSV delimiter. Expected one of: ';' ',' or TAB.")


def normalize_row(row: dict, columns: Iterable[str]) -> tuple:
    return tuple((row.get(col, "") or "").strip() or None for col in columns)
