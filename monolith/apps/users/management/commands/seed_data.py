"""
Seed command for the monolith.
Creates 101 users, 100 products, 5 000-unit inventory, 500 orders, and matching payments/notifications.

Usage:
    python manage.py seed_data
    python manage.py seed_data --clear   # wipe then re-seed
"""

import uuid
import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


from apps.products.models import Category, Product
from apps.inventory.models import Inventory
from apps.cart.models import Cart, CartItem
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment
from apps.notifications.models import Notification

User = get_user_model()

# ── Static data ───────────────────────────────────────────────────────────────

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

# (name, category, price, stock)
PRODUCTS = [
    # Electronics
    ("Wireless Headphones",        "Electronics",   "79.99",  5000),
    ("Mechanical Keyboard",        "Electronics",   "129.99", 5000),
    ("USB-C Hub",                  "Electronics",   "39.99",  5000),
    ("Gaming Mouse",               "Electronics",   "59.99",  5000),
    ("4K Monitor 27-inch",         "Electronics",   "399.99", 5000),
    ("HD Webcam",                  "Electronics",   "89.99",  5000),
    ("Portable SSD 1 TB",          "Electronics",   "109.99", 5000),
    ("Smart Speaker",              "Electronics",   "49.99",  5000),
    ("Laptop Stand Aluminium",     "Electronics",   "34.99",  5000),
    ("LED Strip Lights 5m",        "Electronics",   "24.99",  5000),
    # Clothing
    ("Classic White T-Shirt",      "Clothing",      "19.99",  5000),
    ("Slim Fit Jeans",             "Clothing",      "49.99",  5000),
    ("Running Sneakers",           "Clothing",      "89.99",  5000),
    ("Hoodie Pullover",            "Clothing",      "39.99",  5000),
    ("Chino Pants",                "Clothing",      "44.99",  5000),
    ("Polo Shirt",                 "Clothing",      "29.99",  5000),
    ("Winter Jacket",              "Clothing",      "119.99", 5000),
    ("Yoga Pants",                 "Clothing",      "34.99",  5000),
    ("Baseball Cap",               "Clothing",      "19.99",  5000),
    ("Leather Belt",               "Clothing",      "24.99",  5000),
    # Books
    ("Clean Code",                 "Books",         "34.99",  5000),
    ("The Pragmatic Programmer",   "Books",         "39.99",  5000),
    ("Design Patterns",            "Books",         "44.99",  5000),
    ("The Lean Startup",           "Books",         "29.99",  5000),
    ("Atomic Habits",              "Books",         "27.99",  5000),
    ("Deep Work",                  "Books",         "26.99",  5000),
    ("Zero to One",                "Books",         "28.99",  5000),
    ("The Phoenix Project",        "Books",         "35.99",  5000),
    ("Refactoring",                "Books",         "49.99",  5000),
    ("Domain-Driven Design",       "Books",         "54.99",  5000),
    # Home & Garden
    ("Bamboo Desk Organiser",      "Home & Garden", "24.99",  5000),
    ("Cast Iron Skillet",          "Home & Garden", "34.99",  5000),
    ("LED Desk Lamp",              "Home & Garden", "29.99",  5000),
    ("Coffee Maker",               "Home & Garden", "89.99",  5000),
    ("Air Purifier",               "Home & Garden", "149.99", 5000),
    ("Robot Vacuum",               "Home & Garden", "299.99", 5000),
    ("Throw Pillow Set",           "Home & Garden", "39.99",  5000),
    ("Indoor Plant Pot",           "Home & Garden", "19.99",  5000),
    ("Kitchen Knife Set",          "Home & Garden", "79.99",  5000),
    ("Digital Kitchen Scale",      "Home & Garden", "24.99",  5000),
    # Sports
    ("Yoga Mat",                   "Sports",        "29.99",  5000),
    ("Resistance Bands Set",       "Sports",        "19.99",  5000),
    ("Dumbbell Set 20 kg",         "Sports",        "89.99",  5000),
    ("Jump Rope",                  "Sports",        "14.99",  5000),
    ("Foam Roller",                "Sports",        "24.99",  5000),
    ("Water Bottle 1 L",           "Sports",        "19.99",  5000),
    ("Running Belt",               "Sports",        "17.99",  5000),
    ("Gym Gloves",                 "Sports",        "22.99",  5000),
    ("Pull-up Bar",                "Sports",        "39.99",  5000),
    ("Fitness Tracker",            "Sports",        "79.99",  5000),
    # Beauty
    ("Face Moisturiser SPF50",     "Beauty",        "29.99",  5000),
    ("Vitamin C Serum",            "Beauty",        "34.99",  5000),
    ("Shampoo & Conditioner Set",  "Beauty",        "24.99",  5000),
    ("Electric Toothbrush",        "Beauty",        "49.99",  5000),
    ("Makeup Brush Set",           "Beauty",        "19.99",  5000),
    ("Perfume 50 ml",              "Beauty",        "59.99",  5000),
    ("Hair Dryer",                 "Beauty",        "44.99",  5000),
    ("Face Mask Pack x10",         "Beauty",        "14.99",  5000),
    ("Nail Polish Set",            "Beauty",        "16.99",  5000),
    ("Lip Balm SPF30",             "Beauty",        "9.99",   5000),
    # Toys
    ("LEGO City Set 500 pcs",      "Toys",          "59.99",  5000),
    ("Remote Control Car",         "Toys",          "44.99",  5000),
    ("Puzzle 1000 pieces",         "Toys",          "19.99",  5000),
    ("Board Game Strategy",        "Toys",          "34.99",  5000),
    ("Stuffed Animal Bear",        "Toys",          "14.99",  5000),
    ("Art & Craft Kit",            "Toys",          "24.99",  5000),
    ("Educational Science Kit",    "Toys",          "39.99",  5000),
    ("Card Game Family",           "Toys",          "12.99",  5000),
    ("Magnetic Building Blocks",   "Toys",          "49.99",  5000),
    ("Action Figure Set",          "Toys",          "29.99",  5000),
    # Automotive
    ("Car Phone Holder",           "Automotive",    "17.99",  5000),
    ("Dash Cam HD",                "Automotive",    "69.99",  5000),
    ("Car Vacuum Cleaner",         "Automotive",    "39.99",  5000),
    ("Steering Wheel Cover",       "Automotive",    "19.99",  5000),
    ("Car Seat Organiser",         "Automotive",    "24.99",  5000),
    ("Jump Starter Kit",           "Automotive",    "89.99",  5000),
    ("Tyre Inflator",              "Automotive",    "54.99",  5000),
    ("Car Freshener Pack",         "Automotive",    "12.99",  5000),
    ("Windshield Sun Shade",       "Automotive",    "19.99",  5000),
    ("OBD2 Scanner",               "Automotive",    "49.99",  5000),
    # Food
    ("Premium Coffee Beans 500 g", "Food",          "19.99",  5000),
    ("Organic Green Tea 100 bags", "Food",          "14.99",  5000),
    ("Dark Chocolate 85% x5",      "Food",          "17.99",  5000),
    ("Protein Powder Vanilla 1 kg","Food",          "44.99",  5000),
    ("Olive Oil Extra Virgin 1 L", "Food",          "24.99",  5000),
    ("Raw Organic Honey 500 g",    "Food",          "16.99",  5000),
    ("Mixed Nuts 1 kg",            "Food",          "29.99",  5000),
    ("Granola Bars x12",           "Food",          "14.99",  5000),
    ("Pasta Variety Pack",         "Food",          "12.99",  5000),
    ("Hot Sauce Collection x6",    "Food",          "22.99",  5000),
    # Health
    ("Multivitamin Complex x90",   "Health",        "24.99",  5000),
    ("Omega-3 Fish Oil x60",       "Health",        "19.99",  5000),
    ("Whey Protein Chocolate 1 kg","Health",        "39.99",  5000),
    ("Probiotic Supplement x30",   "Health",        "22.99",  5000),
    ("Vitamin D3 x120",            "Health",        "14.99",  5000),
    ("Magnesium Glycinate x90",    "Health",        "21.99",  5000),
    ("Collagen Peptides 300 g",    "Health",        "34.99",  5000),
    ("Zinc + Vitamin C x60",       "Health",        "12.99",  5000),
    ("Melatonin Sleep Support x60","Health",        "16.99",  5000),
    ("Ashwagandha Extract x60",    "Health",        "18.99",  5000),
]

FIRST_NAMES = ["James","Mary","John","Patricia","Robert","Jennifer","Michael","Linda",
               "William","Barbara","David","Susan","Richard","Jessica","Joseph","Sarah",
               "Thomas","Karen","Charles","Lisa","Christopher","Nancy","Daniel","Betty",
               "Matthew","Margaret","Anthony","Sandra","Mark","Ashley","Donald","Kimberly",
               "Steven","Emily","Paul","Donna","Andrew","Michelle","Kenneth","Carol",
               "Joshua","Amanda","Kevin","Melissa","Brian","Deborah","George","Stephanie",
               "Timothy","Rebecca","Ronald","Sharon","Edward","Laura","Jason","Cynthia",
               "Jeffrey","Kathleen","Ryan","Amy","Jacob","Angela","Gary","Shirley",
               "Nicholas","Anna","Eric","Brenda","Jonathan","Pamela","Stephen","Emma",
               "Larry","Nicole","Justin","Helen","Scott","Samantha","Brandon","Katherine",
               "Benjamin","Christine","Samuel","Debra","Raymond","Rachel","Gregory","Carolyn",
               "Frank","Janet","Alexander","Catherine","Patrick","Maria","Jack","Heather"]

LAST_NAMES  = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis",
               "Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson",
               "Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson","White",
               "Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker","Young",
               "Allen","King","Wright","Scott","Torres","Nguyen","Hill","Flores","Green",
               "Adams","Nelson","Baker","Hall","Rivera","Campbell","Mitchell","Carter","Roberts",
               "Phillips","Evans","Turner","Torres","Parker","Collins","Edwards","Stewart",
               "Flores","Morris","Nguyen","Murphy","Rivera","Cook","Rogers","Morgan","Peterson",
               "Cooper","Reed","Bailey","Bell","Gomez","Kelly","Howard","Ward","Cox","Diaz",
               "Richardson","Wood","Watson","Brooks","Bennett","Gray","James","Reyes","Cruz",
               "Hughes","Price","Myers","Long","Foster","Sanders","Ross","Morales","Powell",
               "Sullivan","Russell","Ortiz","Jenkins","Gutierrez","Perry","Butler","Barnes"]

ADDRESSES = [
    "123 Main St, New York, NY",       "456 Oak Ave, Los Angeles, CA",
    "789 Pine Rd, Chicago, IL",         "321 Elm St, Houston, TX",
    "654 Maple Dr, Phoenix, AZ",        "987 Cedar Ln, Philadelphia, PA",
    "147 Birch Blvd, San Antonio, TX",  "258 Walnut St, San Diego, CA",
    "369 Spruce Ave, Dallas, TX",       "741 Ash Ct, San Jose, CA",
    "852 Willow Way, Austin, TX",       "963 Poplar Pl, Jacksonville, FL",
    "159 Sycamore St, Fort Worth, TX",  "357 Magnolia Dr, Columbus, OH",
    "486 Chestnut Ave, Charlotte, NC",  "624 Hickory Ln, Indianapolis, IN",
    "735 Mulberry Blvd, San Francisco, CA", "846 Juniper Rd, Seattle, WA",
    "957 Cypress Ct, Denver, CO",       "213 Redwood Way, Nashville, TN",
]

STATUSES        = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]
PAY_METHODS     = ["credit_card", "debit_card", "paypal", "bank_transfer"]
NOTIF_TYPES     = ["order_placed", "payment_success", "order_confirmed",
                   "order_shipped", "order_delivered", "general"]


class Command(BaseCommand):
    help = "Seed the monolith DB: 101 users, 100 products, 500 orders, and matching records."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true",
                            help="Truncate all tables (resets IDs) then re-seed")

    def handle(self, *args, **options):
        if options["clear"]:
            self._truncate_all()

        self.stdout.write("Seeding users…")
        users = self._seed_users()

        self.stdout.write("Seeding categories & products…")
        categories = self._seed_categories()
        products   = self._seed_products(categories)

        self.stdout.write("Seeding inventory…")
        self._seed_inventory(products)

        self.stdout.write("Seeding carts (50 users)…")
        self._seed_carts(users, products)

        self.stdout.write("Seeding 500 orders + payments…")
        self._seed_orders(users, products)

        self.stdout.write("Seeding notifications…")
        self._seed_notifications(users)

        self.stdout.write(self.style.SUCCESS("\nDone! Monolith seeded successfully."))
        self._print_summary()

    # ── clear ────────────────────────────────────────────────────────────────

    def _truncate_all(self):
        from django.db import connection
        self.stdout.write(self.style.WARNING("Clearing all data…"))
        with connection.cursor() as cur:
            cur.execute("""
                TRUNCATE TABLE
                    notifications,
                    payments,
                    order_items,
                    orders,
                    cart_items,
                    carts,
                    inventory,
                    products,
                    categories,
                    users
                RESTART IDENTITY CASCADE
            """)
        self.stdout.write(self.style.WARNING("  All data cleared."))

    # ── helpers ───────────────────────────────────────────────────────────────

    def _seed_users(self):
        users = []

        # 100 regular users (ids 1-100)
        for i in range(1, 101):
            email    = f"user{i:03d}@example.com"
            username = f"user{i:03d}"
            fn = FIRST_NAMES[(i - 1) % len(FIRST_NAMES)]
            ln = LAST_NAMES[(i - 1) % len(LAST_NAMES)]
            addr = ADDRESSES[(i - 1) % len(ADDRESSES)]
            user, new = User.objects.get_or_create(
                email=email,
                defaults={"username": username, "first_name": fn, "last_name": ln,
                          "is_staff": False, "is_superuser": False,
                          "phone": f"+1-555-{i:04d}", "address": addr},
            )
            if new:
                user.set_password("Test1234!")
                user.save()
            users.append(user)

        self.stdout.write(f"  {User.objects.count()} users in DB")
        return users

    def _seed_categories(self):
        cats = {}
        for name, desc in CATEGORIES:
            cat, _ = Category.objects.get_or_create(name=name, defaults={"description": desc})
            cats[name] = cat
        return cats

    def _seed_products(self, categories):
        prods = []
        for name, cat_name, price, stock in PRODUCTS:
            cat  = categories[cat_name]
            prod, _ = Product.objects.get_or_create(
                name=name,
                defaults={"description": f"{name} — high quality product.",
                          "price": Decimal(price), "category": cat, "is_active": True},
            )
            prods.append((prod, int(stock)))
        self.stdout.write(f"  {Product.objects.count()} products in DB")
        return prods

    def _seed_inventory(self, products):
        for prod, stock in products:
            inv, new = Inventory.objects.get_or_create(
                product=prod, defaults={"quantity": stock})
            if not new and inv.quantity < stock:
                inv.quantity = stock
                inv.save()

    def _seed_carts(self, users, products):
        prod_list = [p for p, _ in products]
        for user in users[1:51]:  # first 50 regular users
            cart, _ = Cart.objects.get_or_create(user=user)
            sample = random.sample(prod_list, k=random.randint(1, 4))
            for prod in sample:
                CartItem.objects.get_or_create(
                    cart=cart, product=prod, defaults={"quantity": random.randint(1, 3)})

    def _seed_orders(self, users, products):
        prod_list  = [p for p, _ in products]
        regular    = users
        pay_status_map = {
            "delivered":  "completed",
            "shipped":    "completed",
            "confirmed":  "completed",
            "processing": "completed",
            "pending":    "pending",
            "cancelled":  "failed",
        }

        for i in range(500):
            user   = regular[i % len(regular)]
            status = random.choice(STATUSES)
            items  = random.sample(prod_list, k=random.randint(1, 4))
            total  = sum(p.price * random.randint(1, 3) for p in items)

            order = Order.objects.create(
                user=user, status=status, total_amount=total,
                shipping_address=user.address, notes=f"Bench order #{i + 1}",
            )
            for prod in items:
                qty = random.randint(1, 3)
                OrderItem.objects.create(
                    order=order, product=prod, product_name=prod.name,
                    quantity=qty, price=prod.price,
                )

            pay_status = pay_status_map[status]
            Payment.objects.create(
                order=order, amount=total,
                status=pay_status,
                payment_method=random.choice(PAY_METHODS),
                transaction_id=str(uuid.uuid4()),
            )

        self.stdout.write(f"  {Order.objects.count()} orders, {Payment.objects.count()} payments")

    def _seed_notifications(self, users):
        regular = users
        for user in regular:
            for ntype in random.sample(NOTIF_TYPES, k=3):
                Notification.objects.create(
                    user=user, notification_type=ntype,
                    message=f"Notification: {ntype.replace('_', ' ')} for {user.email}",
                )
        self.stdout.write(f"  {Notification.objects.count()} notifications")

    def _print_summary(self):
        self.stdout.write("\n── Summary ──────────────────────────────────")
        self.stdout.write(f"  Users:         {User.objects.count()}")
        self.stdout.write(f"  Categories:    {Category.objects.count()}")
        self.stdout.write(f"  Products:      {Product.objects.count()}")
        self.stdout.write(f"  Inventory:     {Inventory.objects.count()}")
        self.stdout.write(f"  Carts:         {Cart.objects.count()}")
        self.stdout.write(f"  Orders:        {Order.objects.count()}")
        self.stdout.write(f"  Payments:      {Payment.objects.count()}")
        self.stdout.write(f"  Notifications: {Notification.objects.count()}")
        self.stdout.write("─────────────────────────────────────────────")
        self.stdout.write("\nLocust credentials:  user001@example.com … user100@example.com  |  pw: Test1234!")
        self.stdout.write("Admin:               admin@shop.com  |  pw: Admin1234!")
