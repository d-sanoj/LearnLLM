import json

from tasks import (
    check_classification,
    check_extraction,
    check_rewrite,
    check_summary,
    classify_prompt,
    extract_prompt,
    rewrite_prompt,
    run_classification,
)

EMAIL = "Hi, order A-1042 arrived broken. The USB-C dock does not power on. Please replace it."


def test_classification_check():
    assert check_classification(" Hardware\n") == []
    assert check_classification("network") == ["label 'network' not allowed"]
    assert "<ticket>x</ticket>" in classify_prompt("x")


def test_extraction_check_catches_hallucinated_values():
    good = json.dumps({"order_id": "A-1042", "product": "USB-C dock", "action": "replace"})
    assert check_extraction(good, EMAIL) == []
    invented = json.dumps({"order_id": "A-9999", "product": "USB-C dock", "action": "replace"})
    assert any("hallucination" in p for p in check_extraction(invented, EMAIL))
    assert check_extraction("not json", EMAIL) == ["not valid JSON"]
    assert "invalid action" in check_extraction(
        json.dumps({"order_id": "A-1042", "product": "dock", "action": "burn"}), EMAIL
    )
    assert "<email>" in extract_prompt(EMAIL)


def test_summary_check():
    summary = "Customer's VPN fails from home since Monday; reinstall did not help."
    assert check_summary(summary, ["VPN", "reinstall"]) == []
    assert check_summary("word " * 50, ["VPN"]) == ["too long", "does not mention 'VPN'"]


def test_rewrite_keeps_placeholders_and_tone():
    notes = "tell {customer_name} replacement ships {ship_date}"
    assert "{placeholder}" in rewrite_prompt(notes)
    good = "Dear {customer_name}, your replacement will ship on {ship_date}. Thank you for your patience."
    assert check_rewrite(good, notes) == []
    bad = "Dear customer, obviously it ships soon."
    assert check_rewrite(bad, notes) == [
        "placeholder {customer_name} lost",
        "placeholder {ship_date} lost",
        "impolite wording",
    ]


def test_pipeline_with_fake_llm():
    label, problems = run_classification(lambda prompt: "Billing", "charged twice")
    assert (label, problems) == ("billing", [])
