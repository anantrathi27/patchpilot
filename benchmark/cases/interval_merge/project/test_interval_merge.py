from intervals import merge


def test_overlapping():
    assert merge([(1, 4), (3, 6)]) == [(1, 6)]


def test_meeting_inside_another():
    assert merge([(9, 17), (10, 11)]) == [(9, 17)]
