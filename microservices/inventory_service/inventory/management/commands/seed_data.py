"""
Seed command – inventory_service
Creates 100 inventory records (one per product), each with 5 000 units.
Product IDs 1-100 must match product_service seed output.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from django.core.management.base import BaseCommand
from django.db import connection
from inventory.models import Inventory

# (product_id, product_name, stock)
INVENTORY = [
    (1,  "Wireless Headphones",        5000),
    (2,  "Mechanical Keyboard",        5000),
    (3,  "USB-C Hub",                  5000),
    (4,  "Gaming Mouse",               5000),
    (5,  "4K Monitor 27-inch",         5000),
    (6,  "HD Webcam",                  5000),
    (7,  "Portable SSD 1 TB",          5000),
    (8,  "Smart Speaker",              5000),
    (9,  "Laptop Stand Aluminium",     5000),
    (10, "LED Strip Lights 5m",        5000),
    (11, "Classic White T-Shirt",      5000),
    (12, "Slim Fit Jeans",             5000),
    (13, "Running Sneakers",           5000),
    (14, "Hoodie Pullover",            5000),
    (15, "Chino Pants",                5000),
    (16, "Polo Shirt",                 5000),
    (17, "Winter Jacket",              5000),
    (18, "Yoga Pants",                 5000),
    (19, "Baseball Cap",               5000),
    (20, "Leather Belt",               5000),
    (21, "Clean Code",                 5000),
    (22, "The Pragmatic Programmer",   5000),
    (23, "Design Patterns",            5000),
    (24, "The Lean Startup",           5000),
    (25, "Atomic Habits",              5000),
    (26, "Deep Work",                  5000),
    (27, "Zero to One",                5000),
    (28, "The Phoenix Project",        5000),
    (29, "Refactoring",                5000),
    (30, "Domain-Driven Design",       5000),
    (31, "Bamboo Desk Organiser",      5000),
    (32, "Cast Iron Skillet",          5000),
    (33, "LED Desk Lamp",              5000),
    (34, "Coffee Maker",               5000),
    (35, "Air Purifier",               5000),
    (36, "Robot Vacuum",               5000),
    (37, "Throw Pillow Set",           5000),
    (38, "Indoor Plant Pot",           5000),
    (39, "Kitchen Knife Set",          5000),
    (40, "Digital Kitchen Scale",      5000),
    (41, "Yoga Mat",                   5000),
    (42, "Resistance Bands Set",       5000),
    (43, "Dumbbell Set 20 kg",         5000),
    (44, "Jump Rope",                  5000),
    (45, "Foam Roller",                5000),
    (46, "Water Bottle 1 L",           5000),
    (47, "Running Belt",               5000),
    (48, "Gym Gloves",                 5000),
    (49, "Pull-up Bar",                5000),
    (50, "Fitness Tracker",            5000),
    (51, "Face Moisturiser SPF50",     5000),
    (52, "Vitamin C Serum",            5000),
    (53, "Shampoo & Conditioner Set",  5000),
    (54, "Electric Toothbrush",        5000),
    (55, "Makeup Brush Set",           5000),
    (56, "Perfume 50 ml",              5000),
    (57, "Hair Dryer",                 5000),
    (58, "Face Mask Pack x10",         5000),
    (59, "Nail Polish Set",            5000),
    (60, "Lip Balm SPF30",             5000),
    (61, "LEGO City Set 500 pcs",      5000),
    (62, "Remote Control Car",         5000),
    (63, "Puzzle 1000 pieces",         5000),
    (64, "Board Game Strategy",        5000),
    (65, "Stuffed Animal Bear",        5000),
    (66, "Art & Craft Kit",            5000),
    (67, "Educational Science Kit",    5000),
    (68, "Card Game Family",           5000),
    (69, "Magnetic Building Blocks",   5000),
    (70, "Action Figure Set",          5000),
    (71, "Car Phone Holder",           5000),
    (72, "Dash Cam HD",                5000),
    (73, "Car Vacuum Cleaner",         5000),
    (74, "Steering Wheel Cover",       5000),
    (75, "Car Seat Organiser",         5000),
    (76, "Jump Starter Kit",           5000),
    (77, "Tyre Inflator",              5000),
    (78, "Car Freshener Pack",         5000),
    (79, "Windshield Sun Shade",       5000),
    (80, "OBD2 Scanner",               5000),
    (81, "Premium Coffee Beans 500 g", 5000),
    (82, "Organic Green Tea 100 bags", 5000),
    (83, "Dark Chocolate 85% x5",      5000),
    (84, "Protein Powder Vanilla 1 kg",5000),
    (85, "Olive Oil Extra Virgin 1 L", 5000),
    (86, "Raw Organic Honey 500 g",    5000),
    (87, "Mixed Nuts 1 kg",            5000),
    (88, "Granola Bars x12",           5000),
    (89, "Pasta Variety Pack",         5000),
    (90, "Hot Sauce Collection x6",    5000),
    (91, "Multivitamin Complex x90",   5000),
    (92, "Omega-3 Fish Oil x60",       5000),
    (93, "Whey Protein Chocolate 1 kg",5000),
    (94, "Probiotic Supplement x30",   5000),
    (95, "Vitamin D3 x120",            5000),
    (96, "Magnesium Glycinate x90",    5000),
    (97, "Collagen Peptides 300 g",    5000),
    (98, "Zinc + Vitamin C x60",       5000),
    (99, "Melatonin Sleep Support x60",5000),
    (100,"Ashwagandha Extract x60",    5000),
]


class Command(BaseCommand):
    help = "Seed inventory_service: 100 products × 5 000 units each"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate inventory table first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "inventory" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Inventory table truncated."))

        for product_id, product_name, stock in INVENTORY:
            inv, new = Inventory.objects.get_or_create(
                product_id=product_id,
                defaults={"product_name": product_name, "quantity": stock},
            )
            if not new and inv.quantity < stock:
                inv.quantity = stock
                inv.save()
            self.stdout.write(
                f"  {'+'if new else'~'} product_id={product_id:>3} '{product_name}': {inv.quantity} units"
            )

        self.stdout.write(self.style.SUCCESS(f"\nDone. {Inventory.objects.count()} inventory records."))
