from django.db import models


class Inventory(models.Model):
    product_id = models.IntegerField(unique=True)  # Reference to product in product_service
    product_name = models.CharField(max_length=200)  # Cached for display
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
            raise ValueError(
                f'Insufficient stock. Available: {self.available_quantity}, Requested: {qty}'
            )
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
        return f'Product {self.product_id} ({self.product_name}) - Stock: {self.quantity}'
