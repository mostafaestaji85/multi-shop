from django.db import models

from account.models import User
from product.models import Product


# Create your models here.



class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    craeted_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    discount_applied = models.BooleanField(default=False)
    address = models.TextField(blank=True, null=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,related_name='items')
    size = models.CharField(max_length=10)
    color = models.CharField(max_length=10)
    quantity = models.PositiveIntegerField()
    price = models.PositiveIntegerField()



class DiscountCode(models.Model):
    name = models.CharField(max_length=100,unique=True)
    discount = models.SmallIntegerField(default=0)
    quantity = models.PositiveIntegerField(default=1)

