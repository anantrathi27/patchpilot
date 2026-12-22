class Warehouse:
    """Stock levels by product. Any starting stock passed in is copied."""

    def __init__(self, name, stock={}):
        self.name = name
        self.stock = stock

    def add(self, product, quantity):
        self.stock[product] = self.stock.get(product, 0) + quantity

    def remove(self, product, quantity):
        if self.stock.get(product, 0) < quantity:
            raise ValueError(f"not enough {product}")
        self.stock[product] -= quantity
