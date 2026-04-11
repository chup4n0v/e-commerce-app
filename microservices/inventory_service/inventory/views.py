from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Inventory
from .serializers import (
    InventorySerializer,
    InventoryCreateSerializer,
    InventoryUpdateSerializer,
    ReserveSerializer,
    ReleaseSerializer,
    ConfirmDeductionSerializer,
)
from .permissions import IsInternalService


class InventoryListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def get(self, request):
        inventories = Inventory.objects.all()
        return Response(InventorySerializer(inventories, many=True).data)

    def post(self, request):
        serializer = InventoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inventory = serializer.save()
        return Response(InventorySerializer(inventory).data, status=status.HTTP_201_CREATED)


class InventoryDetailView(APIView):
    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def get(self, request, product_id):
        inventory = get_object_or_404(Inventory, product_id=product_id)
        return Response(InventorySerializer(inventory).data)

    def patch(self, request, product_id):
        inventory = get_object_or_404(Inventory, product_id=product_id)
        serializer = InventoryUpdateSerializer(inventory, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(InventorySerializer(inventory).data)


class InventoryReserveView(APIView):
    """Reserve stock. Accessible by internal services and admins."""
    permission_classes = [IsInternalService | IsAdminUser]

    def post(self, request, product_id):
        inventory = get_object_or_404(Inventory, product_id=product_id)
        serializer = ReserveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            inventory.reserve(serializer.validated_data['quantity'])
            return Response({
                'status': 'reserved',
                'product_id': inventory.product_id,
                'reserved': inventory.reserved_quantity,
                'available': inventory.available_quantity,
            })
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class InventoryReleaseView(APIView):
    """Release reserved stock."""
    permission_classes = [IsInternalService | IsAdminUser]

    def post(self, request, product_id):
        inventory = get_object_or_404(Inventory, product_id=product_id)
        serializer = ReleaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inventory.release(serializer.validated_data['quantity'])
        return Response({
            'status': 'released',
            'product_id': inventory.product_id,
            'available': inventory.available_quantity,
        })


class InventoryConfirmView(APIView):
    """Confirm stock deduction after successful payment."""
    permission_classes = [IsInternalService | IsAdminUser]

    def post(self, request, product_id):
        inventory = get_object_or_404(Inventory, product_id=product_id)
        serializer = ConfirmDeductionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inventory.confirm_deduction(serializer.validated_data['quantity'])
        return Response({
            'status': 'confirmed',
            'product_id': inventory.product_id,
            'quantity': inventory.quantity,
            'available': inventory.available_quantity,
        })
