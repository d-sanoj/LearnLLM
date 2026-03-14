from decimal import Decimal

import pytest

from cost import BudgetExceeded, BudgetGuard, Usage, cost_of, estimate_tokens, load_prices


@pytest.fixture
def prices():
    return load_prices()


def test_estimate_tokens():
    assert estimate_tokens("hello") == 1
    assert estimate_tokens("Reset my password, please.") < 10


def test_cost_is_exact(prices):
    usage = Usage("example-large", input_tokens=2000, output_tokens=500)
    assert cost_of(usage, prices) == Decimal("0.012")  # 2000*3/1e6 + 500*12/1e6


def test_unknown_model(prices):
    with pytest.raises(KeyError):
        cost_of(Usage("mystery", 1, 1), prices)


def test_guard_tracks_spend_by_tag(prices):
    guard = BudgetGuard(Decimal("1.00"), prices)
    guard.record(Usage("example-small", 1_000_000, 0), tag="triage")
    guard.record(Usage("example-small", 0, 250_000), tag="summaries")
    assert guard.spent == Decimal("0.40")
    assert guard.spent_by_tag["triage"] == Decimal("0.20")


def test_guard_blocks_calls_that_could_exceed_limit(prices):
    guard = BudgetGuard(Decimal("0.05"), prices)
    guard.check("example-small", "short prompt", max_output_tokens=1000)
    with pytest.raises(BudgetExceeded):
        guard.check("example-large", "short prompt", max_output_tokens=10_000)
