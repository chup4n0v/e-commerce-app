from django.urls import path
from .views import (
    InventoryListCreateView,
    InventoryDetailView,
    InventoryReserveView,
    InventoryReleaseView,
    InventoryConfirmView,
)

urlpatterns = [
    path('', InventoryListCreateView.as_view(), name='inventory-list-create'),
    path('<int:product_id>/', InventoryDetailView.as_view(), name='inventory-detail'),
    path('<int:product_id>/reserve/', InventoryReserveView.as_view(), name='inventory-reserve'),
    path('<int:product_id>/release/', InventoryReleaseView.as_view(), name='inventory-release'),
    path('<int:product_id>/confirm/', InventoryConfirmView.as_view(), name='inventory-confirm'),
]
