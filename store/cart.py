from decimal import Decimal

from .models import Product

CART_KEY = "cart"


class Cart:
    """Panier stocké en session : {product_id: quantité}."""

    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get(CART_KEY) or {}

    def save(self):
        self.session[CART_KEY] = self.cart
        self.session.modified = True

    def set(self, product, qty):
        pid = str(product.pk)
        qty = min(int(qty), product.stock)
        if qty <= 0:
            self.cart.pop(pid, None)
        else:
            self.cart[pid] = qty
        self.save()

    def add(self, product, qty=1):
        self.set(product, self.cart.get(str(product.pk), 0) + int(qty))

    def remove(self, product_id):
        self.cart.pop(str(product_id), None)
        self.save()

    def clear(self):
        self.session.pop(CART_KEY, None)
        self.session.modified = True

    def __len__(self):
        return sum(self.cart.values())

    def items(self):
        products = Product.objects.filter(pk__in=self.cart.keys(), is_active=True)
        out = []
        for p in products:
            q = self.cart[str(p.pk)]
            out.append({"product": p, "quantity": q, "subtotal": p.price * q})
        return out

    def total(self):
        return sum((i["subtotal"] for i in self.items()), Decimal("0"))
