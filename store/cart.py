from decimal import Decimal

from .models import Product


class Cart:
    """Session-based cart: {product_id: quantity}. Works for guests too."""

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.setdefault("cart", {})

    def _save(self):
        self.session.modified = True

    def add(self, product, quantity=1, override=False):
        key = str(product.id)
        current = 0 if override else self.data.get(key, 0)
        new_qty = max(0, min(current + quantity, product.stock))
        if new_qty == 0:
            self.data.pop(key, None)
        else:
            self.data[key] = new_qty
        self._save()
        return new_qty

    def remove(self, product_id):
        self.data.pop(str(product_id), None)
        self._save()

    def clear(self):
        self.session["cart"] = {}
        self._save()

    def __iter__(self):
        products = Product.objects.filter(id__in=self.data.keys())
        for product in products:
            qty = self.data[str(product.id)]
            yield {
                "product": product,
                "quantity": qty,
                "subtotal": product.price * qty,
            }

    def __len__(self):
        return sum(self.data.values())

    @property
    def total(self):
        return sum((item["subtotal"] for item in self), Decimal("0"))
