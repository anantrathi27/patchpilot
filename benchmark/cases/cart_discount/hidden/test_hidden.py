from cart import total


def test_free_shipping_uses_subtotal_before_coupon():
    assert total([(50_000, 1)], 50) == 25_000


def test_empty_cart():
    assert total([]) == 0
    assert total([], 20) == 0


def test_full_discount_still_pays_shipping():
    assert total([(10_000, 1)], 100) == 4_900
