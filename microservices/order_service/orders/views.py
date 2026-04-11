from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order, OrderItem
from .permissions import IsInternalService
from .serializers import OrderCreateSerializer, OrderSerializer, OrderStatusSerializer
from . import services


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user_id=self.request.user.id).prefetch_related('items')


class OrderCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user_id = request.user.id

        # 1. Fetch cart from cart_service
        cart = services.get_cart(user_id)
        if not cart:
            return Response(
                {'error': 'Cart not found or cart service unavailable.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart_items = cart.get('items', [])
        if not cart_items:
            return Response({'error': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Reserve inventory for each item
        reserved = []
        for item in cart_items:
            success, result = services.reserve_inventory(item['product_id'], item['quantity'])
            if not success:
                for r_product_id, r_qty in reserved:
                    services.release_inventory(r_product_id, r_qty)
                error_msg = result.get('error', 'Insufficient stock.')
                return Response(
                    {'error': f"Product '{item['product_name']}': {error_msg}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            reserved.append((item['product_id'], item['quantity']))

        # 3. Calculate total
        total = sum(
            Decimal(str(item['product_price'])) * item['quantity']
            for item in cart_items
        )

        # 4. Create order
        order = Order.objects.create(
            user_id=user_id,
            total_amount=total,
            shipping_address=serializer.validated_data['shipping_address'],
            notes=serializer.validated_data.get('notes', ''),
        )

        # 5. Create order items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product_id=item['product_id'],
                product_name=item['product_name'],
                quantity=item['quantity'],
                price=Decimal(str(item['product_price'])),
            )

        # 6. Clear cart
        services.clear_cart(user_id)

        # 7. Notify user
        services.send_notification(
            user_id=user_id,
            notification_type='order_placed',
            message=f'Your order #{order.id} has been placed. Total: ${total:.2f}',
        )

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(Order, pk=self.kwargs['pk'], user_id=self.request.user.id)


class OrderStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderStatusSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        order.refresh_from_db()

        if order.status == 'shipped':
            services.send_notification(
                user_id=order.user_id,
                notification_type='order_shipped',
                message=f'Great news! Your order #{order.id} has been shipped.',
            )

        return Response(OrderSerializer(order).data)


class OrderInternalDetailView(generics.RetrieveAPIView):
    """Called by payment_service to read order details."""
    queryset = Order.objects.prefetch_related('items')
    serializer_class = OrderSerializer
    permission_classes = [IsInternalService]
    lookup_field = 'pk'
