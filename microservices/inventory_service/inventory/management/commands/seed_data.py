"""
Seed command – inventory_service
Creates inventory records that mirror the product_service products.

IDs 1-12 must match the product IDs seeded in product_service.
Run product_service seed first.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from django.core.management.base import BaseCommand
from inventory.models import Inventory

# (product_id, product_name, stock)
INVENTORY = [
    (1,  "Wireless Headphones",      50),
    (2,  "Mechanical Keyboard",      30),
    (3,  "USB-C Hub",               100),
    (4,  "Classic White T-Shirt",   200),
    (5,  "Slim Fit Jeans",           80),
    (6,  "Running Sneakers",         60),
    (7,  "Clean Code",               40),
    (8,  "The Pragmatic Programmer", 35),
    (9,  "Design Patterns",          25),
    (10, "Bamboo Desk Organiser",    70),
    (11, "Cast Iron Skillet",        45),
    (12, "LED Desk Lamp",            90),
]


class Command(BaseCommand):
    help = "Seed inventory_service with stock data"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all inventory records first")

    def handle(self, *args, **options):
        if options["clear"]:
            Inventory.objects.all().delete()
            self.stdout.write(self.style.WARNING("Inventory cleared."))

        for product_id, product_name, stock in INVENTORY:
            inv, new = Inventory.objects.get_or_create(
                product_id=product_id,
                defaults={"product_name": product_name, "quantity": stock},
            )
            if not new and inv.quantity == 0:
                inv.quantity = stock
                inv.save()
            self.stdout.write(f"  {'+'if new else'~'} product_id={product_id} '{product_name}': {inv.quantity} units")

        self.stdout.write(self.style.SUCCESS(f"\nDone. {Inventory.objects.count()} inventory records."))
