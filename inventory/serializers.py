from rest_framework import serializers

from .models import Warehouse, Product


class WarehouseSerializer(serializers.ModelSerializer):
    products = serializers.SerializerMethodField()

    class Meta:
        model = Warehouse
        fields = ('id', 'name', 'location', 'capacity', 'products')
    
    def get_products(self, obj):
        queryset = obj.products.all()
        serializer = ProductSerializer(queryset, many=True)
        return serializer.data


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ('id', 'name', 'quantity', 'expiration_date', 'status', 'warehouse')
        read_only_fields = ('status',)
