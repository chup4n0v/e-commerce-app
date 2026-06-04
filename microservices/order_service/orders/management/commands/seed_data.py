"""
Seed command – order_service
Creates 500 historical orders across 100 users.
user_id / product_id values must match user_service and product_service seeds.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import connection
from orders.models import Order, OrderItem

STATUSES = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]

ADDRESSES = [
    "123 Main St, New York, NY",        "456 Oak Ave, Los Angeles, CA",
    "789 Pine Rd, Chicago, IL",          "321 Elm St, Houston, TX",
    "654 Maple Dr, Phoenix, AZ",         "987 Cedar Ln, Philadelphia, PA",
    "147 Birch Blvd, San Antonio, TX",   "258 Walnut St, San Diego, CA",
    "369 Spruce Ave, Dallas, TX",        "741 Ash Ct, San Jose, CA",
    "852 Willow Way, Austin, TX",        "963 Poplar Pl, Jacksonville, FL",
    "159 Sycamore St, Fort Worth, TX",   "357 Magnolia Dr, Columbus, OH",
    "486 Chestnut Ave, Charlotte, NC",   "624 Hickory Ln, Indianapolis, IN",
    "735 Mulberry Blvd, San Francisco, CA","846 Juniper Rd, Seattle, WA",
    "957 Cypress Ct, Denver, CO",        "213 Redwood Way, Nashville, TN",
]

# (product_id, product_name, price)
PRODUCTS = [
    (1,  "Wireless Headphones",        Decimal("79.99")),
    (2,  "Mechanical Keyboard",        Decimal("129.99")),
    (3,  "USB-C Hub",                  Decimal("39.99")),
    (4,  "Gaming Mouse",               Decimal("59.99")),
    (5,  "4K Monitor 27-inch",         Decimal("399.99")),
    (6,  "HD Webcam",                  Decimal("89.99")),
    (7,  "Portable SSD 1 TB",          Decimal("109.99")),
    (8,  "Smart Speaker",              Decimal("49.99")),
    (9,  "Laptop Stand Aluminium",     Decimal("34.99")),
    (10, "LED Strip Lights 5m",        Decimal("24.99")),
    (11, "Classic White T-Shirt",      Decimal("19.99")),
    (12, "Slim Fit Jeans",             Decimal("49.99")),
    (13, "Running Sneakers",           Decimal("89.99")),
    (14, "Hoodie Pullover",            Decimal("39.99")),
    (15, "Chino Pants",                Decimal("44.99")),
    (16, "Polo Shirt",                 Decimal("29.99")),
    (17, "Winter Jacket",              Decimal("119.99")),
    (18, "Yoga Pants",                 Decimal("34.99")),
    (19, "Baseball Cap",               Decimal("19.99")),
    (20, "Leather Belt",               Decimal("24.99")),
    (21, "Clean Code",                 Decimal("34.99")),
    (22, "The Pragmatic Programmer",   Decimal("39.99")),
    (23, "Design Patterns",            Decimal("44.99")),
    (24, "The Lean Startup",           Decimal("29.99")),
    (25, "Atomic Habits",              Decimal("27.99")),
    (26, "Deep Work",                  Decimal("26.99")),
    (27, "Zero to One",                Decimal("28.99")),
    (28, "The Phoenix Project",        Decimal("35.99")),
    (29, "Refactoring",                Decimal("49.99")),
    (30, "Domain-Driven Design",       Decimal("54.99")),
    (31, "Bamboo Desk Organiser",      Decimal("24.99")),
    (32, "Cast Iron Skillet",          Decimal("34.99")),
    (33, "LED Desk Lamp",              Decimal("29.99")),
    (34, "Coffee Maker",               Decimal("89.99")),
    (35, "Air Purifier",               Decimal("149.99")),
    (36, "Robot Vacuum",               Decimal("299.99")),
    (37, "Throw Pillow Set",           Decimal("39.99")),
    (38, "Indoor Plant Pot",           Decimal("19.99")),
    (39, "Kitchen Knife Set",          Decimal("79.99")),
    (40, "Digital Kitchen Scale",      Decimal("24.99")),
    (41, "Yoga Mat",                   Decimal("29.99")),
    (42, "Resistance Bands Set",       Decimal("19.99")),
    (43, "Dumbbell Set 20 kg",         Decimal("89.99")),
    (44, "Jump Rope",                  Decimal("14.99")),
    (45, "Foam Roller",                Decimal("24.99")),
    (46, "Water Bottle 1 L",           Decimal("19.99")),
    (47, "Running Belt",               Decimal("17.99")),
    (48, "Gym Gloves",                 Decimal("22.99")),
    (49, "Pull-up Bar",                Decimal("39.99")),
    (50, "Fitness Tracker",            Decimal("79.99")),
]

random.seed(42)


class Command(BaseCommand):
    help = "Seed order_service: 500 historical orders across 100 users"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate orders first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "order_items", "orders" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Orders truncated."))

        for i in range(500):
            user_id = (i % 100) + 1       # cycles through user_ids 1-100
            status  = random.choice(STATUSES)
            address = ADDRESSES[i % len(ADDRESSES)]
            items   = random.sample(PRODUCTS, k=random.randint(1, 4))
            total   = sum(price * random.randint(1, 3) for _, _, price in items)

            order = Order.objects.create(
                user_id=user_id, status=status, total_amount=total,
                shipping_address=address, notes=f"Bench order #{i + 1}",
            )
            for product_id, product_name, price in items:
                qty = random.randint(1, 3)
                OrderItem.objects.create(
                    order=order, product_id=product_id,
                    product_name=product_name, quantity=qty, price=price,
                )

            if (i + 1) % 50 == 0:
                self.stdout.write(f"  {i + 1} orders created…")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {Order.objects.count()} orders, {OrderItem.objects.count()} order items."
        ))
