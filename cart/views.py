from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from cart.cart_module import Cart
from cart.models import DiscountCode, Order, OrderItem
from product.models import Product


class CartDetailView(View):
    def get(self, request):
        return render(request, 'cart/cart_detail.html', {'cart': Cart(request)})


class CartAddView(View):
    def post(self, request, pk):
        product = get_object_or_404(Product, id=pk)
        color = request.POST.get('color', '')
        size = request.POST.get('size', '')
        try:
            quantity = int(request.POST.get('quantity', 1))
        except ValueError:
            quantity = 0

        colors = [c.title for c in product.color.all()] or ['']
        sizes = [s.title for s in product.size.all()] or ['']
        if color not in colors or size not in sizes or not 1 <= quantity <= 100:
            messages.error(request, 'Please choose a size, a color and a valid quantity')
            return redirect('product:product-detail', pk=product.id)

        Cart(request).add(product, color, size, quantity)
        return redirect('cart:cart_detail')


class CartDeleteView(View):
    def post(self, request, id):
        Cart(request).delete(id)
        return redirect('cart:cart_detail')


class OrderCreateView(LoginRequiredMixin, View):
    def get(self, request):
        # Also where the login page sends the user back to.
        return redirect('cart:cart_detail')

    def post(self, request):
        cart = Cart(request)
        items = list(cart)
        if not items:
            return redirect('cart:cart_detail')

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user, total_price=sum(item['total'] for item in items)
            )
            for item in items:
                OrderItem.objects.create(
                    order=order, product=item['product'], price=int(item['price']),
                    size=item['size'], quantity=item['quantity'], color=item['color'],
                )
        cart.remove_cart()
        return redirect('cart:order_detail', pk=order.id)


def own_order(request, pk):
    """Return the order only to the user who placed it (404 otherwise)."""
    return get_object_or_404(Order, id=pk, user=request.user)


class OrderDetailView(LoginRequiredMixin, View):
    def get(self, request, pk):
        return render(request, 'cart/order_detail.html', {'order': own_order(request, pk)})


class ApplyDiscountView(LoginRequiredMixin, View):
    def post(self, request, pk):
        order = own_order(request, pk)
        code = DiscountCode.objects.filter(name=request.POST.get('discount_code', '').strip()).first()
        if code is None or not 0 < code.discount <= 100:
            messages.error(request, 'Invalid discount code')
        else:
            with transaction.atomic():
                # Conditional updates: one discount per order, never below zero uses.
                claimed = Order.objects.filter(
                    pk=order.pk, discount_applied=False, is_paid=False
                ).update(discount_applied=True)
                used = claimed and DiscountCode.objects.filter(
                    pk=code.pk, quantity__gt=0
                ).update(quantity=F('quantity') - 1)
                if used:
                    order.total_price -= order.total_price * code.discount // 100
                    order.save(update_fields=['total_price'])
                else:
                    transaction.set_rollback(True)
                    messages.error(request, 'This code cannot be applied')
        return redirect('cart:order_detail', pk=order.id)


class SendRequestView(LoginRequiredMixin, View):
    def post(self, request, pk):
        order = own_order(request, pk)
        address = get_object_or_404(request.user.address, id=request.POST.get('address') or 0)
        order.address = address.address
        order.save(update_fields=['address'])
        messages.info(request, 'Address saved. Online payment is not implemented yet.')
        return redirect('cart:order_detail', pk=order.id)
