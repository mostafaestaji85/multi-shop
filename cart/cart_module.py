from product.models import Product

CART_SESSION_ID = 'cart'


class Cart:
    """A shopping cart stored in the session."""

    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get(CART_SESSION_ID, {})

    def __iter__(self):
        products = Product.objects.in_bulk([item['id'] for item in self.cart.values()])
        for unique_id, stored in self.cart.items():
            product = products.get(stored['id'])
            if product is None:  # deleted from the shop
                continue
            # A copy: model objects must never end up in the session.
            item = dict(stored, product=product, unique_id=unique_id)
            item['total'] = int(item['price']) * item['quantity']
            yield item

    def add(self, product, color, size, quantity):
        unique_id = f'{product.id}-{color}-{size}'
        item = self.cart.setdefault(unique_id, {
            'quantity': 0, 'price': str(product.price),
            'color': color, 'size': size, 'id': product.id,
        })
        item['quantity'] += quantity
        self.save()

    def delete(self, unique_id):
        if self.cart.pop(unique_id, None) is not None:
            self.save()

    def total(self):
        return sum(item['total'] for item in self)

    def save(self):
        self.session[CART_SESSION_ID] = self.cart
        self.session.modified = True

    def remove_cart(self):
        self.cart = {}
        self.session.pop(CART_SESSION_ID, None)
