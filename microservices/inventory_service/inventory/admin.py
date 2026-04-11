from django.contrib import admin
from .models import Inventory


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['product_id', 'product_name', 'quantity', 'reserved_quantity', 'updated_at']
    readonly_fields = ['reserved_quantity', 'updated_at']
    search_fields = ['product_name']
