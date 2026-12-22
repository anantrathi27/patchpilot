from calendar import monthrange
from datetime import date


def add_months(start, months):
    """Return the same day a number of months later.

    If that month is too short, return its last day.
    """
    years, month_index = divmod(start.month - 1 + months, 12)
    year, month = start.year + years, month_index + 1
    return date(year, month, min(start.day, monthrange(year, month)[1]))


def schedule(start, count):
    """Return count monthly renewal dates, the first one month after start.

    Every date is based on the original start day, so a plan started on the
    31st returns to the 31st whenever a month has one.
    """
    return [add_months(start, n) for n in range(1, count + 1)]
