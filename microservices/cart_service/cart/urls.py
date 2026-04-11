from django.urls import path
from .views import CartView, CartItemView, CartItemDetailView, CartInternalView

urlpatterns = [
    path('', CartView.as_view(), name='cart'),
    path('items/', CartItemView.as_view(), name='cart-items'),
    path('items/<int:pk>/', CartItemDetailView.as_view(), name='cart-item-detail'),
    path('internal/<int:user_id>/', CartInternalView.as_view(), name='cart-internal'),
]
