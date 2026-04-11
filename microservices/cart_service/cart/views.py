from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from .serializers import (
    CartSerializer,
    CartInternalSerializer,
    CartItemSerializer,
    CartItemAddSerializer,
    CartItemUpdateSerializer,
)
from .services import get_product_details
from .permissions import IsInternalService


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user_id=request.user.id)
        return Response(CartSerializer(cart).data)

    def delete(self, request):
        cart, _ = Cart.objects.get_or_create(user_id=request.user.id)
        cart.items.all().delete()
        return Response({'message': 'Cart cleared.'}, status=status.HTTP_204_NO_CONTENT)


class CartItemView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CartItemAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        # Fetch product details from product_service
        product = get_product_details(product_id)
        if not product:
            return Response(
                {'error': f'Product {product_id} not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not product.get('is_active', False):
            return Response(
                {'error': 'Product is not available.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cart, _ = Cart.objects.get_or_create(user_id=request.user.id)
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_id=product_id,
            defaults={
                'product_name': product['name'],
                'product_price': product['price'],
                'quantity': quantity,
            },
        )
        if not created:
            item.quantity += quantity
            item.product_price = product['price']  # Refresh cached price
            item.save()

        return Response(CartItemSerializer(item).data, status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, pk):
        cart, _ = Cart.objects.get_or_create(user_id=request.user.id)
        item = get_object_or_404(CartItem, pk=pk, cart=cart)
        serializer = CartItemUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.quantity = serializer.validated_data['quantity']
        item.save()
        return Response(CartItemSerializer(item).data)

    def delete(self, request, pk):
        cart, _ = Cart.objects.get_or_create(user_id=request.user.id)
        item = get_object_or_404(CartItem, pk=pk, cart=cart)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartInternalView(APIView):
    """Internal endpoint for order_service to read cart contents."""
    permission_classes = [IsInternalService]

    def get(self, request, user_id):
        cart = get_object_or_404(Cart, user_id=user_id)
        return Response(CartInternalSerializer(cart).data)

    def delete(self, request, user_id):
        """Clear cart after order is created."""
        cart = get_object_or_404(Cart, user_id=user_id)
        cart.items.all().delete()
        return Response({'message': 'Cart cleared.'}, status=status.HTTP_204_NO_CONTENT)
