from django.contrib import admin

from .models import Warehouse, Product

@admin.register(Warehouse)
class WarehouseModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'capacity')

@admin.register(Product)
class ProductModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'quantity', 'expiration_date', 'status', 'warehouse')
