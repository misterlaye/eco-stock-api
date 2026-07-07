from rest_framework import serializers

from .models import Warehouse, Product


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ('id', 'name', 'location', 'capacity')


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ('id', 'name', 'quantity', 'expiration_date', 'status', 'warehouse')
        read_only_fields = ('status',)
