"""
Seed command – product_service
Creates 4 categories and 12 products.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from decimal import Decimal
from django.core.management.base import BaseCommand
from products.models import Category, Product

CATEGORIES = [
    {"name": "Electronics",    "description": "Gadgets, devices, and accessories"},
    {"name": "Clothing",       "description": "Apparel for men, women, and kids"},
    {"name": "Books",          "description": "Fiction, non-fiction, and textbooks"},
    {"name": "Home & Garden",  "description": "Furniture, tools, and décor"},
]

PRODUCTS = [
    {"name": "Wireless Headphones",      "category": "Electronics",   "price": "79.99",  "description": "Bluetooth over-ear headphones with noise cancellation"},
    {"name": "Mechanical Keyboard",      "category": "Electronics",   "price": "129.99", "description": "TKL mechanical keyboard with Cherry MX switches"},
    {"name": "USB-C Hub",                "category": "Electronics",   "price": "39.99",  "description": "7-in-1 USB-C hub with HDMI, USB 3.0, and SD card reader"},
    {"name": "Classic White T-Shirt",    "category": "Clothing",      "price": "19.99",  "description": "100% cotton unisex t-shirt, available in S–XL"},
    {"name": "Slim Fit Jeans",           "category": "Clothing",      "price": "49.99",  "description": "Mid-rise slim fit jeans in dark indigo"},
    {"name": "Running Sneakers",         "category": "Clothing",      "price": "89.99",  "description": "Lightweight mesh sneakers for road running"},
    {"name": "Clean Code",               "category": "Books",         "price": "34.99",  "description": "A handbook of agile software craftsmanship by R.C. Martin"},
    {"name": "The Pragmatic Programmer", "category": "Books",         "price": "39.99",  "description": "From journeyman to master — classic software engineering"},
    {"name": "Design Patterns",          "category": "Books",         "price": "44.99",  "description": "Gang of Four — reusable solutions in OOP"},
    {"name": "Bamboo Desk Organiser",    "category": "Home & Garden", "price": "24.99",  "description": "Eco-friendly bamboo organiser with 5 compartments"},
    {"name": "Cast Iron Skillet",        "category": "Home & Garden", "price": "34.99",  "description": "Pre-seasoned 10-inch cast iron skillet"},
    {"name": "LED Desk Lamp",            "category": "Home & Garden", "price": "29.99",  "description": "Touch-dimmable LED lamp with USB charging port"},
]


class Command(BaseCommand):
    help = "Seed product_service with categories and products"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all products/categories first")

    def handle(self, *args, **options):
        if options["clear"]:
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write(self.style.WARNING("Products and categories cleared."))

        self.stdout.write("Seeding categories…")
        cats = {}
        for data in CATEGORIES:
            cat, new = Category.objects.get_or_create(name=data["name"], defaults={"description": data["description"]})
            cats[cat.name] = cat
            self.stdout.write(f"  {'+'if new else'~'} [{cat.id}] {cat.name}")

        self.stdout.write("Seeding products…")
        for data in PRODUCTS:
            prod, new = Product.objects.get_or_create(
                name=data["name"],
                defaults={
                    "description": data["description"],
                    "price":       Decimal(data["price"]),
                    "category":    cats.get(data["category"]),
                    "is_active":   True,
                },
            )
            self.stdout.write(f"  {'+'if new else'~'} [{prod.id}] {prod.name} (${prod.price})")

        self.stdout.write(self.style.SUCCESS(
            f"\nDone. {Category.objects.count()} categories, {Product.objects.count()} products."
        ))
