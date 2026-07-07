from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Warehouse, Product
from .serializers import WarehouseSerializer, ProductSerializer


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=["get"])
    def audit(self, request, pk=None):
        warehouse = self.get_object()
        return Response(warehouse.get_audit_stats(), status=status.HTTP_200_OK)


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=["post"])
    def move(self, request, pk=None):
        product = self.get_object()

        new_warehouse_id = request.data.get("warehouse")
        if not new_warehouse_id:
            return Response({"detail": "Le champ warehouse est requis."}, status=status.HTTP_400_BAD_REQUEST)

            new_warehouse = get_object_or_404(Warehouse, pk=new_warehouse_id)
        
        try:
            product.transfer_to(new_warehouse)
        except ValidationError as e:
            return Response({"detail": e.message}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(self.get_serializer(product).data, status=status.HTTP_200_OK)
