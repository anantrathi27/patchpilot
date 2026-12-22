from datetime import date

from billing import add_months


def test_normal_month():
    assert add_months(date(2026, 3, 15), 1) == date(2026, 4, 15)


def test_short_month():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
