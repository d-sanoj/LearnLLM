from pathlib import Path

from check_diagrams import c4_type, cross_check, lint, load, parse

C4 = Path(__file__).parent / "c4"


def test_real_diagrams_clean() -> None:
    ctx, con = load(C4 / "context.mmd"), load(C4 / "containers.mmd")
    assert lint(ctx) == [] and lint(con) == []
    assert cross_check(ctx, con) == []
    assert c4_type(con.nodes["ticketsdb"]) == "Database"
    assert {"gateway", "tickets", "triage"} <= con.subgraphs["platform"]


def test_broken_diagram() -> None:
    text = """flowchart LR
    a["Alice<br/>[Person]"]
    b["Some box"]
    c["Worker<br/>[Container: Python]"]
    z["Lonely<br/>[External System]"]
    a --> c
    c -->|"calls"| ghost
"""
    errors = "\n".join(lint(parse(text)))
    for expected in (
        "b: label must declare",
        "a --> c: edge needs a label",
        "unknown node ghost",
        "z: orphan",
        "c: container outside",
    ):
        assert expected in errors


def test_cross_check_finds_missing_external() -> None:
    ctx = load(C4 / "context.mmd")
    con = parse('flowchart LR\n    pay["Payments<br/>[External System]"]\n')
    assert cross_check(ctx, con) == ["pay: in container diagram but missing from context"]
