"""
Seed command – product_service
Creates 10 categories and 100 products (10 per category).

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import connection
from products.models import Category, Product

CATEGORIES = [
    ("Electronics",   "Gadgets, devices, and accessories"),
    ("Clothing",      "Apparel for men, women, and kids"),
    ("Books",         "Fiction, non-fiction, and textbooks"),
    ("Home & Garden", "Furniture, tools, and décor"),
    ("Sports",        "Equipment and activewear"),
    ("Beauty",        "Skincare, haircare, and cosmetics"),
    ("Toys",          "Games and toys for all ages"),
    ("Automotive",    "Car accessories and tools"),
    ("Food",          "Pantry staples and snacks"),
    ("Health",        "Vitamins, supplements, and wellness"),
]

# (name, category, price)
PRODUCTS = [
    # Electronics
    ("Wireless Headphones",        "Electronics",   "79.99"),
    ("Mechanical Keyboard",        "Electronics",   "129.99"),
    ("USB-C Hub",                  "Electronics",   "39.99"),
    ("Gaming Mouse",               "Electronics",   "59.99"),
    ("4K Monitor 27-inch",         "Electronics",   "399.99"),
    ("HD Webcam",                  "Electronics",   "89.99"),
    ("Portable SSD 1 TB",          "Electronics",   "109.99"),
    ("Smart Speaker",              "Electronics",   "49.99"),
    ("Laptop Stand Aluminium",     "Electronics",   "34.99"),
    ("LED Strip Lights 5m",        "Electronics",   "24.99"),
    # Clothing
    ("Classic White T-Shirt",      "Clothing",      "19.99"),
    ("Slim Fit Jeans",             "Clothing",      "49.99"),
    ("Running Sneakers",           "Clothing",      "89.99"),
    ("Hoodie Pullover",            "Clothing",      "39.99"),
    ("Chino Pants",                "Clothing",      "44.99"),
    ("Polo Shirt",                 "Clothing",      "29.99"),
    ("Winter Jacket",              "Clothing",      "119.99"),
    ("Yoga Pants",                 "Clothing",      "34.99"),
    ("Baseball Cap",               "Clothing",      "19.99"),
    ("Leather Belt",               "Clothing",      "24.99"),
    # Books
    ("Clean Code",                 "Books",         "34.99"),
    ("The Pragmatic Programmer",   "Books",         "39.99"),
    ("Design Patterns",            "Books",         "44.99"),
    ("The Lean Startup",           "Books",         "29.99"),
    ("Atomic Habits",              "Books",         "27.99"),
    ("Deep Work",                  "Books",         "26.99"),
    ("Zero to One",                "Books",         "28.99"),
    ("The Phoenix Project",        "Books",         "35.99"),
    ("Refactoring",                "Books",         "49.99"),
    ("Domain-Driven Design",       "Books",         "54.99"),
    # Home & Garden
    ("Bamboo Desk Organiser",      "Home & Garden", "24.99"),
    ("Cast Iron Skillet",          "Home & Garden", "34.99"),
    ("LED Desk Lamp",              "Home & Garden", "29.99"),
    ("Coffee Maker",               "Home & Garden", "89.99"),
    ("Air Purifier",               "Home & Garden", "149.99"),
    ("Robot Vacuum",               "Home & Garden", "299.99"),
    ("Throw Pillow Set",           "Home & Garden", "39.99"),
    ("Indoor Plant Pot",           "Home & Garden", "19.99"),
    ("Kitchen Knife Set",          "Home & Garden", "79.99"),
    ("Digital Kitchen Scale",      "Home & Garden", "24.99"),
    # Sports
    ("Yoga Mat",                   "Sports",        "29.99"),
    ("Resistance Bands Set",       "Sports",        "19.99"),
    ("Dumbbell Set 20 kg",         "Sports",        "89.99"),
    ("Jump Rope",                  "Sports",        "14.99"),
    ("Foam Roller",                "Sports",        "24.99"),
    ("Water Bottle 1 L",           "Sports",        "19.99"),
    ("Running Belt",               "Sports",        "17.99"),
    ("Gym Gloves",                 "Sports",        "22.99"),
    ("Pull-up Bar",                "Sports",        "39.99"),
    ("Fitness Tracker",            "Sports",        "79.99"),
    # Beauty
    ("Face Moisturiser SPF50",     "Beauty",        "29.99"),
    ("Vitamin C Serum",            "Beauty",        "34.99"),
    ("Shampoo & Conditioner Set",  "Beauty",        "24.99"),
    ("Electric Toothbrush",        "Beauty",        "49.99"),
    ("Makeup Brush Set",           "Beauty",        "19.99"),
    ("Perfume 50 ml",              "Beauty",        "59.99"),
    ("Hair Dryer",                 "Beauty",        "44.99"),
    ("Face Mask Pack x10",         "Beauty",        "14.99"),
    ("Nail Polish Set",            "Beauty",        "16.99"),
    ("Lip Balm SPF30",             "Beauty",        "9.99"),
    # Toys
    ("LEGO City Set 500 pcs",      "Toys",          "59.99"),
    ("Remote Control Car",         "Toys",          "44.99"),
    ("Puzzle 1000 pieces",         "Toys",          "19.99"),
    ("Board Game Strategy",        "Toys",          "34.99"),
    ("Stuffed Animal Bear",        "Toys",          "14.99"),
    ("Art & Craft Kit",            "Toys",          "24.99"),
    ("Educational Science Kit",    "Toys",          "39.99"),
    ("Card Game Family",           "Toys",          "12.99"),
    ("Magnetic Building Blocks",   "Toys",          "49.99"),
    ("Action Figure Set",          "Toys",          "29.99"),
    # Automotive
    ("Car Phone Holder",           "Automotive",    "17.99"),
    ("Dash Cam HD",                "Automotive",    "69.99"),
    ("Car Vacuum Cleaner",         "Automotive",    "39.99"),
    ("Steering Wheel Cover",       "Automotive",    "19.99"),
    ("Car Seat Organiser",         "Automotive",    "24.99"),
    ("Jump Starter Kit",           "Automotive",    "89.99"),
    ("Tyre Inflator",              "Automotive",    "54.99"),
    ("Car Freshener Pack",         "Automotive",    "12.99"),
    ("Windshield Sun Shade",       "Automotive",    "19.99"),
    ("OBD2 Scanner",               "Automotive",    "49.99"),
    # Food
    ("Premium Coffee Beans 500 g", "Food",          "19.99"),
    ("Organic Green Tea 100 bags", "Food",          "14.99"),
    ("Dark Chocolate 85% x5",      "Food",          "17.99"),
    ("Protein Powder Vanilla 1 kg","Food",          "44.99"),
    ("Olive Oil Extra Virgin 1 L", "Food",          "24.99"),
    ("Raw Organic Honey 500 g",    "Food",          "16.99"),
    ("Mixed Nuts 1 kg",            "Food",          "29.99"),
    ("Granola Bars x12",           "Food",          "14.99"),
    ("Pasta Variety Pack",         "Food",          "12.99"),
    ("Hot Sauce Collection x6",    "Food",          "22.99"),
    # Health
    ("Multivitamin Complex x90",   "Health",        "24.99"),
    ("Omega-3 Fish Oil x60",       "Health",        "19.99"),
    ("Whey Protein Chocolate 1 kg","Health",        "39.99"),
    ("Probiotic Supplement x30",   "Health",        "22.99"),
    ("Vitamin D3 x120",            "Health",        "14.99"),
    ("Magnesium Glycinate x90",    "Health",        "21.99"),
    ("Collagen Peptides 300 g",    "Health",        "34.99"),
    ("Zinc + Vitamin C x60",       "Health",        "12.99"),
    ("Melatonin Sleep Support x60","Health",        "16.99"),
    ("Ashwagandha Extract x60",    "Health",        "18.99"),
]


class Command(BaseCommand):
    help = "Seed product_service: 10 categories, 100 products"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate products/categories first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "products", "categories" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Products and categories truncated."))

        self.stdout.write("Seeding categories…")
        cats = {}
        for name, desc in CATEGORIES:
            cat, new = Category.objects.get_or_create(name=name, defaults={"description": desc})
            cats[name] = cat
            self.stdout.write(f"  {'+'if new else'~'} [{cat.id}] {cat.name}")

        self.stdout.write("Seeding products…")
        for name, cat_name, price in PRODUCTS:
            prod, new = Product.objects.get_or_create(
                name=name,
                defaults={"description": f"{name} — high quality product.",
                          "price": Decimal(price),
                          "category": cats[cat_name],
                          "is_active": True},
            )
            self.stdout.write(f"  {'+'if new else'~'} [{prod.id}] {prod.name} (${prod.price})")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {Category.objects.count()} categories, {Product.objects.count()} products."
        ))
