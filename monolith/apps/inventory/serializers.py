from rest_framework import serializers
from .models import Inventory


class InventorySerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    available_quantity = serializers.ReadOnlyField()

    class Meta:
        model = Inventory
        fields = ['id', 'product', 'product_name', 'quantity', 'reserved_quantity', 'available_quantity', 'updated_at']
        read_only_fields = ['id', 'reserved_quantity', 'available_quantity', 'updated_at']


class InventoryUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventory
        fields = ['quantity']
