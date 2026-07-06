from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions

from .models import Warehouse, Product
from .serializers import WarehouseSerializer, ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=["post"])
    def move(self, request, pk=None):
        product = self.get_object()

        if product.status == Product.Status.EXPIRED:
            return Response(
                {"detail": "Impossible de déplacer un produit périmé."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_warehouse_id = request.data.get("warehouse")
        if not new_warehouse_id:
            return Response(
                {"detail": "Le champ 'warehouse' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            new_warehouse = Warehouse.objects.get(pk=new_warehouse_id)
        except Warehouse.DoesNotExist:
            return Response({"detail": "Entrepôt introuvable."}, status=status.HTTP_404_NOT_FOUND)

        product.warehouse = new_warehouse
        product.save()

        return Response(self.get_serializer(product).data, status=status.HTTP_200_OK)


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=True, methods=["get"])
    def audit(self, request, pk=None):
        warehouse = self.get_object()
        products = warehouse.products

        stats = {
            "total": products.count(),
            "available": products.filter(status=Product.Status.AVAILABLE).count(),
            "reserved": products.filter(status=Product.Status.RESERVED).count(),
            "expired": products.filter(status=Product.Status.EXPIRED).count(),
        }

        return Response(stats, status=status.HTTP_200_OK)
