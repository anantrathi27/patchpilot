from pricing import percent_off

FREE_SHIPPING_FROM = 50_000
SHIPPING = 4_900


def total(items, coupon_percent=0):
    """Return the amount to charge for (price, quantity) items.

    Coupons apply to items only, never to shipping. Shipping is free when the
    item subtotal before any coupon reaches FREE_SHIPPING_FROM. An empty cart
    costs nothing.
    """
    subtotal = sum(price * quantity for price, quantity in items)
    if subtotal == 0:
        return 0
    shipping = 0 if subtotal >= FREE_SHIPPING_FROM else SHIPPING
    return percent_off(subtotal, coupon_percent) + shipping
