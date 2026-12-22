from cart import total


def test_total_without_coupon():
    assert total([(10_000, 2)]) == 24_900


def test_coupon_does_not_discount_shipping():
    assert total([(10_000, 2)], coupon_percent=10) == 22_900
