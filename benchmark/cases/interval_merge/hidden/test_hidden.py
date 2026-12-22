from intervals import merge


def test_touching():
    assert merge([(1, 2), (2, 3)]) == [(1, 3)]


def test_unsorted_input_is_unchanged():
    data = [(8, 9), (1, 5), (2, 3)]
    assert merge(data) == [(1, 5), (8, 9)]
    assert data == [(8, 9), (1, 5), (2, 3)]


def test_empty():
    assert merge([]) == []
