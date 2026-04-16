"""
Seed command – cart_service
Creates carts with items for alice (user_id=2) and bob (user_id=3).

Product IDs and prices must match product_service seed output.
Run product_service seed first.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from decimal import Decimal
from django.core.management.base import BaseCommand
from cart.models import Cart, CartItem

# (user_id, [(product_id, product_name, price, qty), ...])
CARTS = [
    (2, [  # alice
        (1, "Wireless Headphones",   Decimal("79.99"),  1),
        (7, "Clean Code",            Decimal("34.99"),  2),
        (10,"Bamboo Desk Organiser", Decimal("24.99"),  1),
    ]),
    (3, [  # bob
        (2, "Mechanical Keyboard",   Decimal("129.99"), 1),
        (4, "Classic White T-Shirt", Decimal("19.99"),  3),
        (11,"Cast Iron Skillet",     Decimal("34.99"),  1),
    ]),
]


class Command(BaseCommand):
    help = "Seed cart_service with sample carts"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all carts first")

    def handle(self, *args, **options):
        if options["clear"]:
            CartItem.objects.all().delete()
            Cart.objects.all().delete()
            self.stdout.write(self.style.WARNING("Carts cleared."))

        for user_id, items in CARTS:
            cart, new = Cart.objects.get_or_create(user_id=user_id)
            self.stdout.write(f"  {'+'if new else'~'} cart for user_id={user_id}")
            for product_id, product_name, price, qty in items:
                item, item_new = CartItem.objects.get_or_create(
                    cart=cart,
                    product_id=product_id,
                    defaults={"product_name": product_name, "product_price": price, "quantity": qty},
                )
                self.stdout.write(f"      {'+'if item_new else'~'} {qty}x {product_name}")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {Cart.objects.count()} carts, {CartItem.objects.count()} items."
        ))
