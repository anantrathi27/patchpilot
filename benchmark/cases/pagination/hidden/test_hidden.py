import pytest

from pages import describe, get_page, page_count


def test_counts():
    assert [page_count(n, 10) for n in (0, 1, 10, 11)] == [0, 1, 1, 2]


@pytest.mark.parametrize("number,size", [(0, 2), (-1, 2), (1, 0)])
def test_invalid_arguments(number, size):
    with pytest.raises(ValueError):
        get_page([1, 2, 3], number, size)


def test_last_page():
    assert describe([1, 2, 3], 2, 2) == {
        "items": [3], "pages": 2, "has_next": False, "has_previous": True}
