import pytest

from src.inventory import (
    Inventory,
    Item,
    OutOfStockError,
    UnknownItemError,
)


# Подготовка склада перед каждым тестом
@pytest.fixture
def inventory():
    inv = Inventory()
    inv.add(Item("apple", 10.0), quantity=10)
    return inv


# ---------- Item ----------

def test_item_create_valid():
    item = Item("apple", 10.0, 5)
    assert item.name == "apple"
    assert item.price == 10.0
    assert item.quantity == 5


def test_item_create_empty_name_raises():
    with pytest.raises(ValueError):
        Item("", 10.0)


@pytest.mark.parametrize(
    "price, quantity",
    [
        (-1, 5),
        (10, -1),
    ],
)
def test_item_create_negative_values_raises(price, quantity):
    with pytest.raises(ValueError):
        Item("apple", price, quantity)


def test_item_create_zero_quantity():
    item = Item("apple", 10.0, 0)
    assert item.quantity == 0


# ---------- add ----------

def test_add_new_item(inventory):
    inventory.add(Item("banana", 5.0), quantity=3)
    assert inventory.find("banana").quantity == 3


def test_add_existing_item(inventory):
    inventory.add(Item("apple", 10.0), quantity=5)
    assert inventory.find("apple").quantity == 15


def test_add_one_item(inventory):
    inventory.add(Item("orange", 7.0), quantity=1)
    assert inventory.find("orange").quantity == 1


@pytest.mark.parametrize("quantity", [0, -1])
def test_add_invalid_quantity_raises(inventory, quantity):
    with pytest.raises(ValueError):
        inventory.add(Item("banana", 5.0), quantity)


# ---------- remove ----------

def test_remove_part_of_item(inventory):
    inventory.remove("apple", 3)
    assert inventory.find("apple").quantity == 7


def test_remove_last_item_deletes_position(inventory):
    inventory.remove("apple", 10)
    with pytest.raises(UnknownItemError):
        inventory.find("apple")


def test_remove_more_than_available_raises(inventory):
    with pytest.raises(OutOfStockError):
        inventory.remove("apple", 11)


def test_remove_unknown_item_raises(inventory):
    with pytest.raises(UnknownItemError):
        inventory.remove("banana")


@pytest.mark.parametrize("quantity", [0, -1])
def test_remove_invalid_quantity_raises(inventory, quantity):
    with pytest.raises(ValueError):
        inventory.remove("apple", quantity)


# ---------- find ----------

def test_find_existing_item(inventory):
    item = inventory.find("apple")
    assert item.name == "apple"


def test_find_unknown_item_raises(inventory):
    with pytest.raises(UnknownItemError):
        inventory.find("banana")


# ---------- total_value ----------

def test_total_value_empty_inventory():
    inv = Inventory()
    assert inv.total_value() == 0.0


def test_total_value_multiple_items(inventory):
    inventory.add(Item("banana", 5.0), quantity=2)
    assert inventory.total_value() == 110.0


def test_total_value_rounding():
    inv = Inventory()
    inv.add(Item("apple", 1.333, 3), quantity=3)
    assert inv.total_value() == 4.0


# ---------- low_stock ----------

def test_low_stock_default_threshold():
    inv = Inventory()
    inv.add(Item("apple", 10.0), quantity=5)
    inv.add(Item("banana", 5.0), quantity=10)

    assert inv.low_stock() == ["apple"]


def test_low_stock_custom_threshold():
    inv = Inventory()
    inv.add(Item("apple", 10.0), quantity=3)
    inv.add(Item("banana", 5.0), quantity=7)

    assert inv.low_stock(3) == ["apple"]


def test_low_stock_sorted():
    inv = Inventory()
    inv.add(Item("banana", 5.0), quantity=2)
    inv.add(Item("apple", 10.0), quantity=1)
    inv.add(Item("orange", 7.0), quantity=3)

    assert inv.low_stock(5) == ["apple", "banana", "orange"]


def test_low_stock_negative_threshold_raises(inventory):
    with pytest.raises(ValueError):
        inventory.low_stock(-1)


# ---------- apply_discount ----------

@pytest.mark.parametrize(
    "percent, expected",
    [
        (0, 100.0),
        (10, 90.0),
        (20, 80.0),
        (100, 0.0),
    ],
)
def test_apply_discount_valid_percent(inventory, percent, expected):
    assert inventory.apply_discount(percent) == pytest.approx(expected)


@pytest.mark.parametrize("percent", [-1, 101])
def test_apply_discount_invalid_percent_raises(inventory, percent):
    with pytest.raises(ValueError):
        inventory.apply_discount(percent)
