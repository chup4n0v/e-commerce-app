from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'order_id', 'user_id', 'amount', 'status',
            'payment_method', 'transaction_id', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'user_id', 'amount', 'status', 'transaction_id', 'created_at', 'updated_at']


class PaymentCreateSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(
        choices=['credit_card', 'debit_card', 'paypal', 'bank_transfer']
    )
