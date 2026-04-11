from django.urls import path
from .views import PaymentView, PaymentDetailView

urlpatterns = [
    path('', PaymentView.as_view(), name='payment-create'),
    path('<int:pk>/', PaymentDetailView.as_view(), name='payment-detail'),
]
