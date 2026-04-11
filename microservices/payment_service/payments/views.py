import uuid

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Payment
from .serializers import PaymentCreateSerializer, PaymentSerializer
from . import services


class PaymentCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data['order_id']
        payment_method = serializer.validated_data['payment_method']

        # Guard: no duplicate payments
        if Payment.objects.filter(order_id=order_id).exists():
            return Response(
                {'error': 'A payment already exists for this order.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Fetch order from order_service
        order = services.get_order(order_id)
        if not order:
            return Response(
                {'error': 'Order not found or order service unavailable.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Authorise: order must belong to requesting user
        if order['user_id'] != request.user.id:
            return Response({'error': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)

        if order['status'] != 'pending':
            return Response(
                {'error': f"Order is not payable (status: {order['status']})."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Simulate payment processing (always succeeds in demo — swap in real gateway here)
        payment_success = True
        transaction_id = str(uuid.uuid4())

        payment = Payment.objects.create(
            order_id=order_id,
            user_id=request.user.id,
            amount=order['total_amount'],
            payment_method=payment_method,
            transaction_id=transaction_id,
            status='completed' if payment_success else 'failed',
        )

        if payment_success:
            for item in order.get('items', []):
                services.confirm_inventory(item['product_id'], item['quantity'])
            services.update_order_status(order_id, 'confirmed')
            services.send_notification(
                user_id=request.user.id,
                notification_type='payment_success',
                message=(
                    f'Payment of ${payment.amount} for Order #{order_id} succeeded. '
                    f'Transaction ID: {transaction_id}'
                ),
            )
        else:
            for item in order.get('items', []):
                services.release_inventory(item['product_id'], item['quantity'])
            services.send_notification(
                user_id=request.user.id,
                notification_type='payment_failed',
                message=f'Payment for Order #{order_id} failed. Please try again.',
            )

        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class PaymentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        payment = get_object_or_404(Payment, pk=pk, user_id=request.user.id)
        return Response(PaymentSerializer(payment).data)


class PaymentByOrderView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id):
        payment = get_object_or_404(Payment, order_id=order_id, user_id=request.user.id)
        return Response(PaymentSerializer(payment).data)
