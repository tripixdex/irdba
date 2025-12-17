from typing import List, Dict


def calibrate_foreign_keys(
    fks: List[Dict],
    schemas: Dict[str, Dict],
) -> List[Dict]:
    """
    Final FK selection logic.
    Keeps only semantically correct FK relations.
    """

    # helper maps
    pk_map = {
        table: set(schema.get("primary_key", []))
        for table, schema in schemas.items()
    }

    result = []

    # 1. remove self references
    fks = [
        fk for fk in fks
        if fk["from_table"] != fk["to_table"]
    ]

    # 2. group by column pair
    grouped = {}
    for fk in fks:
        key = (
            fk["from_table"],
            fk["from_column"],
            fk["to_table"],
            fk["to_column"],
        )
        grouped.setdefault(key, []).append(fk)

    flattened = [max(v, key=lambda x: x["confidence"]) for v in grouped.values()]

    # 3. semantic filtering
    for fk in flattened:
        from_pk = fk["from_column"] in pk_map.get(fk["from_table"], set())
        to_pk = fk["to_column"] in pk_map.get(fk["to_table"], set())

        signals = fk.get("signals", {})

        if from_pk:
            continue

        if not to_pk:
            continue

        if signals.get("value_overlap", 0) < 0.9:
            continue

        if signals.get("cardinality_match", 0) < 0.8:
            continue

        result.append(fk)

    # 4. remove symmetric duplicates (keep higher confidence)
    final = {}
    for fk in result:
        key = frozenset([
            (fk["from_table"], fk["from_column"]),
            (fk["to_table"], fk["to_column"]),
        ])

        if key not in final or fk["confidence"] > final[key]["confidence"]:
            final[key] = fk

    return list(final.values())
