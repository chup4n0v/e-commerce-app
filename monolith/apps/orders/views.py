from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db import transaction
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderCreateSerializer, OrderStatusSerializer
from apps.cart.models import Cart
from apps.inventory.models import Inventory
from apps.notifications.models import Notification


class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')


class OrderCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = get_object_or_404(Cart, user=request.user)
        cart_items = cart.items.select_related('product').all()

        if not cart_items.exists():
            return Response({'error': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check inventory and reserve
        reservations = []
        for item in cart_items:
            try:
                inventory = item.product.inventory
                inventory.reserve(item.quantity)
                reservations.append((inventory, item.quantity))
            except (Inventory.DoesNotExist, ValueError) as e:
                # Release already reserved items
                for inv, qty in reservations:
                    inv.release(qty)
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate total
        total = sum(item.product.price * item.quantity for item in cart_items)

        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            shipping_address=serializer.validated_data['shipping_address'],
            notes=serializer.validated_data.get('notes', ''),
        )

        # Create order items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                quantity=item.quantity,
                price=item.product.price,
            )

        # Clear cart
        cart.items.all().delete()

        # Create notification
        Notification.objects.create(
            user=request.user,
            notification_type='order_placed',
            message=f'Your order #{order.id} has been placed successfully. Total: ${total}',
        )

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return get_object_or_404(Order, pk=self.kwargs['pk'], user=self.request.user)


class OrderStatusUpdateView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderStatusSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        if order.status == 'shipped':
            Notification.objects.create(
                user=order.user,
                notification_type='order_shipped',
                message=f'Your order #{order.id} has been shipped!',
            )

        return Response(OrderSerializer(order).data)
