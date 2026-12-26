from django.contrib import admin

from .models import *


# Register your models here.


class OrderItemInline(admin.TabularInline):
    model = OrderItem

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['user']
    inlines = [OrderItemInline]
    list_filter = ['user']

@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ['name','quantity','discount']


