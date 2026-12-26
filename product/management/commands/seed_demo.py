from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from cart.models import DiscountCode
from product.models import Color, Information, Product, Size

CLOTHING = ['S', 'M', 'L', 'XL']
ONE_SIZE = ['Free']

# title, price, image number in static/img, colors, sizes, description
PRODUCTS = [
    ('Blue Sweatshirt', 35, 2, ['Blue'], CLOTHING, 'A soft crew-neck sweatshirt.'),
    ('Lace Blouse', 42, 7, ['Black'], CLOTHING, 'A loose blouse with lace shoulders.'),
    ('Kids Sneakers', 30, 4, ['Black'], ['24', '26', '28'], 'Light sneakers with a strap.'),
    ('Smart Watch', 199, 6, ['Silver'], ONE_SIZE, 'A watch with a metal band.'),
    ('Mirrorless Camera', 650, 1, ['Black'], ONE_SIZE, 'A compact camera with a zoom lens.'),
    ('Camera Drone', 480, 5, ['White'], ONE_SIZE, 'A four-rotor drone with a camera.'),
    ('Table Lamp', 55, 3, ['Brown'], ONE_SIZE, 'A ceramic lamp with a fabric shade.'),
    ('Office Chair', 120, 9, ['Blue'], ONE_SIZE, 'An adjustable chair with wheels.'),
]


class Command(BaseCommand):
    help = 'Add sample products and a discount code. Safe to run more than once.'

    def handle(self, *args, **options):
        for title, price, number, colors, sizes, description in PRODUCTS:
            if Product.objects.filter(title=title).exists():
                continue
            product = Product(title=title, price=price, discount=0, description=description)
            with open(settings.BASE_DIR / 'static' / 'img' / f'product-{number}.jpg', 'rb') as image:
                product.image.save(f'demo-{number}.jpg', File(image), save=True)
            for name in colors:
                color = Color.objects.filter(title=name).first() or Color.objects.create(title=name)
                product.color.add(color)
            for name in sizes:
                size = Size.objects.filter(title=name).first() or Size.objects.create(title=name)
                product.size.add(size)
            Information.objects.create(product=product, text='Sample product for demonstration.')

        DiscountCode.objects.get_or_create(name='WELCOME10', defaults={'discount': 10, 'quantity': 100})
        self.stdout.write(self.style.SUCCESS('Demo data is ready. Discount code: WELCOME10'))
