from django.contrib import admin
from .models import Inventory


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity', 'reserved_quantity', 'updated_at']
    readonly_fields = ['reserved_quantity', 'updated_at']
