from clean import allowed, extract_metadata, normalize_text, strip_repeated_lines


def test_normalize_text() -> None:
    raw = "Infor-\nmation\u200b  is   ﬁne\n\n\n\nNext"
    assert normalize_text(raw) == "Information is fine\n\nNext"


def test_normalize_is_idempotent() -> None:
    raw = "  a  b \n\n\n c "
    once = normalize_text(raw)
    assert normalize_text(once) == once


def test_strip_repeated_lines() -> None:
    pages = [f"ACME Handbook\nContent {i}\nConfidential" for i in range(4)]
    cleaned = strip_repeated_lines(pages)
    assert cleaned == [f"Content {i}" for i in range(4)]
    assert strip_repeated_lines(["only page"]) == ["only page"]


def test_extract_metadata_and_acl() -> None:
    meta, body = extract_metadata("title: Pay bands\nacl: hr, finance\nupdated: 2026-01-10\n\nBody")
    assert meta == {"title": "Pay bands", "acl": ["hr", "finance"], "updated": "2026-01-10"}
    assert body == "Body"
    assert allowed(meta, {"finance"})
    assert not allowed(meta, {"engineering"})
    assert allowed({}, set())
