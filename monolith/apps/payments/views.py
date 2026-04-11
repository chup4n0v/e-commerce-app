import uuid
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db import transaction
from .models import Payment
from .serializers import PaymentSerializer, PaymentCreateSerializer
from apps.orders.models import Order
from apps.inventory.models import Inventory
from apps.notifications.models import Notification


class PaymentView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = get_object_or_404(Order, pk=serializer.validated_data['order_id'], user=request.user)

        if hasattr(order, 'payment'):
            return Response({'error': 'Order already has a payment.'}, status=status.HTTP_400_BAD_REQUEST)

        if order.status not in ['pending']:
            return Response({'error': 'Order is not in pending status.'}, status=status.HTTP_400_BAD_REQUEST)

        # Simulate payment processing (always succeeds in demo)
        payment_success = True

        payment = Payment.objects.create(
            order=order,
            amount=order.total_amount,
            payment_method=serializer.validated_data['payment_method'],
            transaction_id=str(uuid.uuid4()),
            status='completed' if payment_success else 'failed',
        )

        if payment_success:
            # Confirm inventory deduction
            for item in order.items.select_related('product').all():
                try:
                    inventory = item.product.inventory
                    inventory.confirm_deduction(item.quantity)
                except Inventory.DoesNotExist:
                    pass

            order.status = 'confirmed'
            order.save()

            Notification.objects.create(
                user=request.user,
                notification_type='payment_success',
                message=f'Payment of ${payment.amount} for Order #{order.id} was successful. Transaction ID: {payment.transaction_id}',
            )
        else:
            # Release reserved inventory
            for item in order.items.select_related('product').all():
                try:
                    inventory = item.product.inventory
                    inventory.release(item.quantity)
                except Inventory.DoesNotExist:
                    pass

            Notification.objects.create(
                user=request.user,
                notification_type='payment_failed',
                message=f'Payment for Order #{order.id} failed. Please try again.',
            )

        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk, order__user=request.user)
        return Response(PaymentSerializer(payment).data)
