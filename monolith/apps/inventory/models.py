from django.db import models
from apps.products.models import Product


class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory'
        verbose_name_plural = 'inventories'

    @property
    def available_quantity(self):
        return self.quantity - self.reserved_quantity

    def reserve(self, qty):
        if self.available_quantity < qty:
            raise ValueError(f'Insufficient stock. Available: {self.available_quantity}')
        self.reserved_quantity += qty
        self.save()

    def release(self, qty):
        self.reserved_quantity = max(0, self.reserved_quantity - qty)
        self.save()

    def confirm_deduction(self, qty):
        self.quantity = max(0, self.quantity - qty)
        self.reserved_quantity = max(0, self.reserved_quantity - qty)
        self.save()

    def __str__(self):
        return f'{self.product.name} - Stock: {self.quantity}'
