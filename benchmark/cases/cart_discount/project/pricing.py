"""Prices are integers in paise."""


def percent_off(amount, percent):
    """Return the amount after a discount, rounded down to a whole paisa."""
    return amount * (100 - percent) // 100
