from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from account.models import Address, User
from product.models import Color, Product, Size

from .models import DiscountCode, Order


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class ShopFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('09121111111', 'pass-123456')
        self.product = Product.objects.create(
            title='Shirt', description='d', price=1000, discount=0,
            image=SimpleUploadedFile('a.jpg', b'x'),
        )
        self.product.size.add(Size.objects.create(title='XL'))
        self.product.color.add(Color.objects.create(title='blue'))
        DiscountCode.objects.create(name='OFF10', discount=10, quantity=5)

    def make_order(self):
        self.client.force_login(self.user)
        self.client.post(reverse('cart:cart_add', args=[self.product.id]),
                         {'size': 'XL', 'color': 'blue', 'quantity': '2'})
        self.assertContains(self.client.get(reverse('cart:cart_detail')), '2000')
        self.client.post(reverse('cart:order_create'))
        return Order.objects.get()

    def test_order_discount_once_and_address(self):
        order = self.make_order()
        for _ in range(2):
            self.client.post(reverse('cart:apply_discount', args=[order.id]), {'discount_code': 'OFF10'})
        order.refresh_from_db()
        self.assertEqual(order.total_price, 1800)
        self.assertEqual(DiscountCode.objects.get().quantity, 4)

        address = Address.objects.create(
            user=self.user, address='Street 1', fullname='A', email='a@example.com',
            phone='09121111111', postal_code='1234567890',
        )
        self.assertContains(self.client.get(reverse('cart:order_detail', args=[order.id])), 'Street 1')
        self.client.post(reverse('cart:send_request', args=[order.id]), {'address': address.id})
        order.refresh_from_db()
        self.assertEqual(order.address, 'Street 1')

    def test_other_users_cannot_see_an_order(self):
        order = self.make_order()
        self.client.force_login(User.objects.create_user('09122222222', 'pass-123456'))
        self.assertEqual(self.client.get(reverse('cart:order_detail', args=[order.id])).status_code, 404)

    def test_checkout_needs_login(self):
        response = self.client.post(reverse('cart:order_create'))
        self.assertIn('/account/login/', response.url)

    def test_invalid_size_is_refused(self):
        self.client.post(reverse('cart:cart_add', args=[self.product.id]),
                         {'size': 'S', 'color': 'blue', 'quantity': '-3'})
        self.assertNotIn('cart', self.client.session)


@override_settings(STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
})
class DemoDataTests(TestCase):
    def test_seed_demo_fills_the_home_page_once(self):
        call_command('seed_demo', verbosity=0)
        call_command('seed_demo', verbosity=0)
        self.assertEqual(Product.objects.count(), 8)
        self.assertContains(self.client.get('/'), 'Blue Sweatshirt')
