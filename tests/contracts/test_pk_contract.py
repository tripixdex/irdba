from pathlib import Path

from src.profiling.csv_profiler import profile_csv
from src.profiling.stats import detect_primary_key_candidates


def test_pk_candidates_contract():
    profile = profile_csv(Path("tests/fixtures/simple_customer.csv"))

    pk = detect_primary_key_candidates(profile)

    # верхний уровень
    assert isinstance(pk, dict)
    assert pk, "PK candidates must not be empty"

    for column, meta in pk.items():
        assert isinstance(column, str)
        assert isinstance(meta, dict)

        # обязательные поля контракта
        for key in [
            "score",
            "reason",
            "unique",
            "no_nulls",
            "integer",
        ]:
            assert key in meta, f"{column}: missing {key}"

        # типы
        assert isinstance(meta["score"], int)
        assert isinstance(meta["reason"], str)
        assert isinstance(meta["unique"], bool)
        assert isinstance(meta["no_nulls"], bool)
        assert isinstance(meta["integer"], bool)

        # логические инварианты
        assert meta["score"] >= 0
