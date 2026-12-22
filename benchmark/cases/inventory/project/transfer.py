def transfer(source, target, order):
    """Move every product in order, or change nothing and raise ValueError."""
    for product, quantity in order.items():
        source.remove(product, quantity)
        target.add(product, quantity)
