from decimal import Decimal

import pytest

from calculator import Cart


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "slow: marks tests that take a long time")


@pytest.fixture
def cart() -> Cart:
    cart = Cart()
    cart.add("book", Decimal("20.00"))
    cart.add("pen", Decimal("5.00"))
    return cart
