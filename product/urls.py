from django.urls import path

from product.views import ProductDetailView

app_name = 'product'

urlpatterns = [
    path('detail/<int:pk>', ProductDetailView.as_view(), name='product-detail'),
]