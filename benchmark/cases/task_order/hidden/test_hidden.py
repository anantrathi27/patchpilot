import pytest

from scheduler import order


def test_requirement_without_own_entry():
    assert order({"deploy": ["build"]}) == ["build", "deploy"]


def test_partial_cycle():
    with pytest.raises(ValueError):
        order({"ok": [], "a": ["ok", "b"], "b": ["a"]})


def test_alphabetical_and_empty():
    assert order({"c": [], "a": [], "b": ["a"]}) == ["a", "b", "c"]
    assert order({}) == []
