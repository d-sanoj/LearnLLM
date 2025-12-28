from decimal import Decimal

import pytest

from calculator import Cart, apply_discount, parse_amount


# Parametrize: same behaviour, many inputs.
@pytest.mark.parametrize(
    ("text", "expected"),
    [("10", "10"), ("$1,250.50", "1250.50"), ("  7.25 ", "7.25"), ("0", "0")],
)
def test_parse_amount_accepts_common_formats(text, expected):
    assert parse_amount(text) == Decimal(expected)


# pytest.raises with match: assert both the type and the reason.
@pytest.mark.parametrize("bad", ["abc", "-5"])
def test_parse_amount_rejects_bad_input(bad):
    with pytest.raises(ValueError, match="amount"):
        parse_amount(bad)


def test_discount_rounds_to_cents():
    assert apply_discount(Decimal("19.99"), 15) == Decimal("16.99")


def test_discount_out_of_range_is_rejected():
    with pytest.raises(ValueError, match="between 0 and 100"):
        apply_discount(Decimal("10"), 101)


# Fixture from conftest.py.
def test_cart_total_with_discount(cart: Cart):
    assert cart.total() == Decimal("25.00")
    assert cart.total(discount_percent=20) == Decimal("20.00")


# monkeypatch: change the environment for one test only.
def test_currency_symbol_is_configurable(monkeypatch):
    monkeypatch.setenv("CURRENCY_SYMBOL", "€")
    assert parse_amount("€12.50") == Decimal("12.50")


# tmp_path: a real temporary directory, cleaned up automatically.
def test_tmp_path_is_isolated(tmp_path):
    (tmp_path / "prices.txt").write_text("3.50\n4.50\n")
    lines = (tmp_path / "prices.txt").read_text().split()
    assert sum(parse_amount(x) for x in lines) == Decimal("8.00")


@pytest.mark.slow
def test_marker_registered_without_warnings():
    assert True
