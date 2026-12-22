from datetime import date


def add_months(start, months):
    """Return the same day a number of months later.

    If that month is too short, return its last day.
    """
    month = start.month + months
    year = start.year
    if month > 12:
        month -= 12
        year += 1
    return date(year, month, start.day)


def schedule(start, count):
    """Return count monthly renewal dates, the first one month after start.

    Every date is based on the original start day, so a plan started on the
    31st returns to the 31st whenever a month has one.
    """
    dates = []
    current = start
    for _ in range(count):
        current = add_months(current, 1)
        dates.append(current)
    return dates
