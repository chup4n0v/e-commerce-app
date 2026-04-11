from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    order_status = serializers.CharField(source='order.status', read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'order', 'order_status', 'amount', 'status', 'payment_method', 'transaction_id', 'created_at', 'updated_at']
        read_only_fields = ['id', 'amount', 'status', 'transaction_id', 'created_at', 'updated_at']


class PaymentCreateSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=['credit_card', 'debit_card', 'paypal', 'bank_transfer'])
