from django.urls import path
from .views import PaymentCreateView, PaymentDetailView, PaymentByOrderView

urlpatterns = [
    path('', PaymentCreateView.as_view(), name='payment-create'),
    path('<int:pk>/', PaymentDetailView.as_view(), name='payment-detail'),
    path('order/<int:order_id>/', PaymentByOrderView.as_view(), name='payment-by-order'),
]
