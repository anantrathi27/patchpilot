from datetime import date

from billing import add_months, schedule


def test_leap_year_and_long_periods():
    assert add_months(date(2028, 1, 31), 1) == date(2028, 2, 29)
    assert add_months(date(2026, 12, 5), 25) == date(2029, 1, 5)
    assert add_months(date(2026, 6, 5), 6) == date(2026, 12, 5)


def test_schedule_returns_to_original_day():
    assert schedule(date(2026, 1, 31), 3) == [
        date(2026, 2, 28), date(2026, 3, 31), date(2026, 4, 30)]
