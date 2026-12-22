from transfer import transfer
from warehouse import Warehouse


def test_warehouses_are_separate():
    delhi, pune = Warehouse("Delhi"), Warehouse("Pune")
    delhi.add("pen", 5)
    assert pune.stock == {}


def test_transfer():
    delhi, pune = Warehouse("Delhi", {"pen": 5}), Warehouse("Pune")
    transfer(delhi, pune, {"pen": 2})
    assert delhi.stock["pen"] == 3
    assert pune.stock["pen"] == 2
