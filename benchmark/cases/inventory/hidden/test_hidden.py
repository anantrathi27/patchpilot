import pytest

from transfer import transfer
from warehouse import Warehouse


def test_starting_stock_is_copied():
    start = {"pen": 1}
    Warehouse("A", start).add("pen", 1)
    assert start == {"pen": 1}


def test_failed_transfer_changes_nothing():
    a, b = Warehouse("A", {"pen": 5}), Warehouse("B", {})
    with pytest.raises(ValueError):
        transfer(a, b, {"pen": 2, "book": 1})
    assert a.stock == {"pen": 5}
    assert b.stock == {}
