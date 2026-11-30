from src.shell.adapters.database.generic_crud import _filter_sql


def test_filter_sql_builds_scalar_list_and_null_conditions():
    clauses, values = _filter_sql(
        "usuarios",
        {"id": 7, "estado": [1, 2], "contra": None},
    )

    assert clauses == [
        '"usuarios"."id" = ?',
        '"usuarios"."estado" IN (?, ?)',
        '"usuarios"."contra" IS NULL',
    ]
    assert values == [7, 1, 2]


def test_filter_sql_empty_list_never_matches_records():
    clauses, values = _filter_sql("usuarios", {"id": []})

    assert clauses == ["0 = 1"]
    assert values == []
