import pytest

from template import render


def test_spaces_inside_braces():
    assert render("{{ name }}", {"name": "A"}) == "A"


def test_missing_name():
    with pytest.raises(KeyError):
        render("{{nobody}}", {"name": "A"})


def test_backslashes_are_kept():
    assert render("{{path}}", {"path": r"C:\new\1"}) == r"C:\new\1"
