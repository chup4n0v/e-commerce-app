from rest_framework import serializers
from .models import Inventory


class InventorySerializer(serializers.ModelSerializer):
    available_quantity = serializers.ReadOnlyField()

    class Meta:
        model = Inventory
        fields = [
            'id', 'product_id', 'product_name', 'quantity',
            'reserved_quantity', 'available_quantity', 'updated_at',
        ]
        read_only_fields = ['id', 'reserved_quantity', 'available_quantity', 'updated_at']


class InventoryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventory
        fields = ['product_id', 'product_name', 'quantity']


class InventoryUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventory
        fields = ['quantity', 'product_name']
        extra_kwargs = {'product_name': {'required': False}}


class ReserveSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)


class ReleaseSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)


class ConfirmDeductionSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)
