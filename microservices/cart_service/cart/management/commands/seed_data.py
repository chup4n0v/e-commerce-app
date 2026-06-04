"""
Seed command – cart_service
Creates carts for user_ids 2-51 (50 users), each with 1-4 random items.
User IDs and product IDs must match user_service and product_service seeds.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import connection
from cart.models import Cart, CartItem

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
    (51, "Face Moisturiser SPF50",     Decimal("29.99")),
    (52, "Vitamin C Serum",            Decimal("34.99")),
    (53, "Shampoo & Conditioner Set",  Decimal("24.99")),
    (54, "Electric Toothbrush",        Decimal("49.99")),
    (55, "Makeup Brush Set",           Decimal("19.99")),
    (56, "Perfume 50 ml",              Decimal("59.99")),
    (57, "Hair Dryer",                 Decimal("44.99")),
    (58, "Face Mask Pack x10",         Decimal("14.99")),
    (59, "Nail Polish Set",            Decimal("16.99")),
    (60, "Lip Balm SPF30",             Decimal("9.99")),
    (61, "LEGO City Set 500 pcs",      Decimal("59.99")),
    (62, "Remote Control Car",         Decimal("44.99")),
    (63, "Puzzle 1000 pieces",         Decimal("19.99")),
    (64, "Board Game Strategy",        Decimal("34.99")),
    (65, "Stuffed Animal Bear",        Decimal("14.99")),
    (66, "Art & Craft Kit",            Decimal("24.99")),
    (67, "Educational Science Kit",    Decimal("39.99")),
    (68, "Card Game Family",           Decimal("12.99")),
    (69, "Magnetic Building Blocks",   Decimal("49.99")),
    (70, "Action Figure Set",          Decimal("29.99")),
    (71, "Car Phone Holder",           Decimal("17.99")),
    (72, "Dash Cam HD",                Decimal("69.99")),
    (73, "Car Vacuum Cleaner",         Decimal("39.99")),
    (74, "Steering Wheel Cover",       Decimal("19.99")),
    (75, "Car Seat Organiser",         Decimal("24.99")),
    (76, "Jump Starter Kit",           Decimal("89.99")),
    (77, "Tyre Inflator",              Decimal("54.99")),
    (78, "Car Freshener Pack",         Decimal("12.99")),
    (79, "Windshield Sun Shade",       Decimal("19.99")),
    (80, "OBD2 Scanner",               Decimal("49.99")),
    (81, "Premium Coffee Beans 500 g", Decimal("19.99")),
    (82, "Organic Green Tea 100 bags", Decimal("14.99")),
    (83, "Dark Chocolate 85% x5",      Decimal("17.99")),
    (84, "Protein Powder Vanilla 1 kg",Decimal("44.99")),
    (85, "Olive Oil Extra Virgin 1 L", Decimal("24.99")),
    (86, "Raw Organic Honey 500 g",    Decimal("16.99")),
    (87, "Mixed Nuts 1 kg",            Decimal("29.99")),
    (88, "Granola Bars x12",           Decimal("14.99")),
    (89, "Pasta Variety Pack",         Decimal("12.99")),
    (90, "Hot Sauce Collection x6",    Decimal("22.99")),
    (91, "Multivitamin Complex x90",   Decimal("24.99")),
    (92, "Omega-3 Fish Oil x60",       Decimal("19.99")),
    (93, "Whey Protein Chocolate 1 kg",Decimal("39.99")),
    (94, "Probiotic Supplement x30",   Decimal("22.99")),
    (95, "Vitamin D3 x120",            Decimal("14.99")),
    (96, "Magnesium Glycinate x90",    Decimal("21.99")),
    (97, "Collagen Peptides 300 g",    Decimal("34.99")),
    (98, "Zinc + Vitamin C x60",       Decimal("12.99")),
    (99, "Melatonin Sleep Support x60",Decimal("16.99")),
    (100,"Ashwagandha Extract x60",    Decimal("18.99")),
]

random.seed(42)


class Command(BaseCommand):
    help = "Seed cart_service: 50 carts with 1-4 random items each"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate carts first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "cart_items", "carts" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Carts truncated."))

        for user_id in range(1, 51):  # user_ids 1-50
            cart, new = Cart.objects.get_or_create(user_id=user_id)
            sample = random.sample(PRODUCTS, k=random.randint(1, 4))
            for product_id, product_name, price in sample:
                CartItem.objects.get_or_create(
                    cart=cart, product_id=product_id,
                    defaults={"product_name": product_name,
                              "product_price": price,
                              "quantity": random.randint(1, 3)},
                )
            self.stdout.write(f"  {'+'if new else'~'} cart user_id={user_id} ({len(sample)} items)")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {Cart.objects.count()} carts, {CartItem.objects.count()} items."
        ))
