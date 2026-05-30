from dataset import dedupe, leaked, load, prepare, quality_ok, split_of, validate


def test_validation_errors() -> None:
    rows = load()
    assert validate(rows[0]) == []
    assert validate(rows[6]) == ["must end with an assistant turn"]
    assert "user and assistant turns must alternate, starting with user" in validate(rows[7])


def test_dedupe_and_quality() -> None:
    rows = load()
    assert len(dedupe(rows)) == len(rows) - 1
    assert not quality_ok(rows[4])


def test_grouped_split_keeps_groups_together() -> None:
    splits = prepare(load())
    where: dict[str, set[str]] = {}
    for name, rows in splits.items():
        for r in rows:
            where.setdefault(r["group"], set()).add(name)
    assert all(len(s) == 1 for s in where.values())
    assert sum(len(v) for v in splits.values()) == 6
    assert split_of("faq-refunds") == split_of("faq-refunds")


def test_leakage_detection() -> None:
    rows = load()
    evaluation = [{"messages": [{"role": "user", "content": "how long do  refunds take?"}]}]
    assert leaked(rows[:1], evaluation) == ["how long do refunds take?"]
    assert leaked(rows[5:6], evaluation) == []
