from pages import describe


def test_partial_last_page_is_reachable():
    page = describe(list(range(5)), 2, 2)
    assert page["pages"] == 3
    assert page["has_next"]
