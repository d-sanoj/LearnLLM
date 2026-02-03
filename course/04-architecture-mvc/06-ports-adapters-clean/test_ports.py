import ast
from pathlib import Path

import pytest

from ticketsvc.adapters.fake_llm import FakeLLMClassifier
from ticketsvc.adapters.rule_based import RuleBasedClassifier
from ticketsvc.core import triage
from ticketsvc.ports import Classifier

PKG = Path(__file__).parent / "ticketsvc"


@pytest.mark.parametrize(
    "adapter", [FakeLLMClassifier(), RuleBasedClassifier()], ids=["fake", "rules"]
)
def test_core_works_with_any_adapter(adapter: Classifier):
    result = triage("I need a refund for this invoice", adapter)
    assert result.category == "billing" and not result.needs_human


@pytest.mark.parametrize(
    "adapter", [FakeLLMClassifier(), RuleBasedClassifier()], ids=["fake", "rules"]
)
def test_low_confidence_goes_to_human(adapter: Classifier):
    result = triage("my screen is flickering", adapter)
    assert result.needs_human and result.category == "unclassified"


def test_empty_text_rejected():
    with pytest.raises(ValueError):
        triage("  ", RuleBasedClassifier())


def test_fake_records_calls_and_confidence_scale():
    fake = FakeLLMClassifier()
    low = fake.classify("password")
    high = fake.classify("password login")
    assert fake.calls == ["password", "password login"]
    assert high.confidence > low.confidence


def test_core_never_imports_adapters():
    for module in ("core.py", "ports.py"):
        tree = ast.parse((PKG / module).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                assert "adapters" not in (node.module or ""), module
