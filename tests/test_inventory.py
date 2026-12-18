import pytest

from src.inventory import (
    Inventory,
    Item,
    OutOfStockError,
    UnknownItemError,
)


@pytest.fixture
def inventory():
    inv = Inventory()
    inv.add(Item("apple", 10.0), quantity=10)
    return inv


def test_remove_unknown_item_raises(inventory):
    with pytest.raises(UnknownItemError):
        inventory.remove("banana")


@pytest.mark.parametrize(
    "percent, expected",
    [
        (0, 100.0),
        (10, 90.0),
        (100, 0.0),
    ],
)
def test_apply_discount_valid_percent(inventory, percent, expected):
    assert inventory.apply_discount(percent) == pytest.approx(expected)