def page_count(total, size):
    """Return how many pages are needed. No items means zero pages."""
    return (total + size - 1) // size


def get_page(items, number, size):
    """Return one page of items. Page numbers start at 1.

    Raises ValueError if number or size is below 1. A page past the end is empty.
    """
    if number < 1 or size < 1:
        raise ValueError("number and size must be at least 1")
    start = (number - 1) * size
    return items[start:start + size]


def describe(items, number, size):
    """Return the page with navigation flags."""
    count = page_count(len(items), size)
    return {
        "items": get_page(items, number, size),
        "pages": count,
        "has_next": number < count,
        "has_previous": number > 1,
    }
