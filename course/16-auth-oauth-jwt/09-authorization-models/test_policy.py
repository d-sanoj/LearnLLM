from policy import POLICY, evaluate

ALICE = {"id": "alice", "tenant": "acme", "clearance": "internal"}
DOC = {"tenant": "acme", "classification": "internal", "owner": "bob"}


def test_read_by_clearance() -> None:
    assert evaluate(POLICY, ALICE, "read", DOC).allowed
    secret = {**DOC, "classification": "confidential"}
    d = evaluate(POLICY, ALICE, "read", secret)
    assert not d.allowed and d.rule == "default-deny"


def test_tenant_isolation_overrides_allow() -> None:
    d = evaluate(
        POLICY, {**ALICE, "clearance": "confidential"}, "read", {**DOC, "tenant": "globex"}
    )
    assert not d.allowed and d.rule == "tenant-isolation"


def test_owner_rules() -> None:
    assert not evaluate(POLICY, ALICE, "edit", DOC).allowed
    assert evaluate(POLICY, ALICE, "edit", {**DOC, "owner": "alice"}).rule == "owner-edits-own"


def test_break_glass_needs_ticket() -> None:
    support = {"id": "sam", "tenant": "vendor", "role": "support"}
    assert not evaluate(POLICY, support, "read", DOC).allowed
    d = evaluate(POLICY, support, "read", DOC, {"ticket": "INC-42"})
    assert d.allowed and d.rule == "break-glass-read"
    assert not evaluate(POLICY, support, "edit", DOC, {"ticket": "INC-42"}).allowed
