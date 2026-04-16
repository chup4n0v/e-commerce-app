"""
Seed command – order_service
Creates orders with items for test users.

user_id / product_id values must match user_service and product_service seeds.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from decimal import Decimal
from django.core.management.base import BaseCommand
from orders.models import Order, OrderItem

# (user_id, shipping_address, status, notes, [(product_id, product_name, price, qty)])
ORDERS = [
    (2, "42 Maple Ave, Portland",   "delivered",  "Test order – delivered",
     [(1,  "Wireless Headphones",      Decimal("79.99"),  1),
      (7,  "Clean Code",               Decimal("34.99"),  2)]),

    (2, "42 Maple Ave, Portland",   "shipped",    "Test order – shipped",
     [(4,  "Classic White T-Shirt",    Decimal("19.99"),  3),
      (10, "Bamboo Desk Organiser",    Decimal("24.99"),  1)]),

    (3, "7 Oak Street, Austin",     "confirmed",  "Test order – confirmed",
     [(2,  "Mechanical Keyboard",      Decimal("129.99"), 1),
      (8,  "The Pragmatic Programmer", Decimal("39.99"),  1)]),

    (3, "7 Oak Street, Austin",     "pending",    "Test order – pending",
     [(5,  "Slim Fit Jeans",           Decimal("49.99"),  2)]),

    (4, "99 Pine Road, Denver",     "processing", "Test order – processing",
     [(3,  "USB-C Hub",               Decimal("39.99"),  1),
      (11, "Cast Iron Skillet",        Decimal("34.99"),  1)]),

    (4, "99 Pine Road, Denver",     "cancelled",  "Test order – cancelled",
     [(6,  "Running Sneakers",         Decimal("89.99"),  1),
      (12, "LED Desk Lamp",            Decimal("29.99"),  1)]),
]


class Command(BaseCommand):
    help = "Seed order_service with sample orders"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all orders first")

    def handle(self, *args, **options):
        if options["clear"]:
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            self.stdout.write(self.style.WARNING("Orders cleared."))

        for user_id, address, status, notes, items in ORDERS:
            total = sum(price * qty for _, _, price, qty in items)
            order = Order.objects.create(
                user_id=user_id,
                status=status,
                total_amount=total,
                shipping_address=address,
                notes=notes,
            )
            for product_id, product_name, price, qty in items:
                OrderItem.objects.create(
                    order=order,
                    product_id=product_id,
                    product_name=product_name,
                    quantity=qty,
                    price=price,
                )
            self.stdout.write(f"  + order #{order.id} user_id={user_id} [{status}] ${total}")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {Order.objects.count()} orders, {OrderItem.objects.count()} order items."
        ))
