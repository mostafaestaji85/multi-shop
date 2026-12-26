from django.contrib import admin


from product.models import *

# Register your models here.

class InformationsAdmin(admin.StackedInline):
    model = Information
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title','price']
    inlines = [InformationsAdmin]

admin.site.register(Color)
admin.site.register(Size)
