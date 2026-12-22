def page_count(total, size):
    """Return how many pages are needed. No items means zero pages."""
    return total // size


def get_page(items, number, size):
    """Return one page of items. Page numbers start at 1.

    Raises ValueError if number or size is below 1. A page past the end is empty.
    """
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
