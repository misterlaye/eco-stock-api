from django.db import models
from django.db.models import Count, Q
from django.utils import timezone
from django.core.exceptions import ValidationError


class Warehouse(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    capacity = models.PositiveIntegerField()

    def __str__(self):
        return self.name
    
    def get_audit_stats(self):
        today = timezone.now().date()
        return self.products.aggregate(total=Count('id'),
                                       available=Count('id', filter=Q(status=Product.Status.AVAILABLE, expiration_date__gte=today)),
                                       reserved=Count('id', filter=Q(status=Product.Status.RESERVED, expiration_date__gte=today)),
                                       expired=Count('id', filter=Q(expiration_date_lt=today))
                                       )


class Product(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Disponible'
        RESERVED = 'RESERVED', 'Réservé'
        EXPIRED = 'EXPIRED', 'Périmé'

    name = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    expiration_date = models.DateField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AVAILABLE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='products')

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"
    
    @property
    def is_expired(self):
        return self.is_expiration_date < timezone.now().date()
    
    def save(self, *args, **kwargs):
        if self.is_expired():
            self.status = self.Status.EXPIRED
        super().save(*args, **kwargs)
    
    def transfer_to(self, warehouse):
        if self.is_expired():
            raise ValidationError('Impossible de déplacer un produit périmé.')
        self.warehouse = warehouse
        self.save()
