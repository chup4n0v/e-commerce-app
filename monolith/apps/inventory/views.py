from rest_framework import generics, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.viewsets import ModelViewSet
from .models import Inventory
from .serializers import InventorySerializer, InventoryUpdateSerializer


class InventoryViewSet(ModelViewSet):
    queryset = Inventory.objects.select_related('product')
    serializer_class = InventorySerializer

    def get_permissions(self):
        if self.action in ['retrieve', 'list']:
            return [IsAuthenticated()]
        return [IsAdminUser()]

    def get_serializer_class(self):
        if self.action in ['update', 'partial_update']:
            return InventoryUpdateSerializer
        return InventorySerializer

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def reserve(self, request, pk=None):
        inventory = self.get_object()
        qty = request.data.get('quantity', 0)
        try:
            inventory.reserve(int(qty))
            return Response({'status': 'reserved', 'available': inventory.available_quantity})
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def release(self, request, pk=None):
        inventory = self.get_object()
        qty = request.data.get('quantity', 0)
        inventory.release(int(qty))
        return Response({'status': 'released', 'available': inventory.available_quantity})
