import pytest

from scheduler import order


def test_simple_order():
    assert order({"test": ["build"], "build": []}) == ["build", "test"]


def test_cycle_is_reported():
    with pytest.raises(ValueError):
        order({"a": ["b"], "b": ["a"]})
