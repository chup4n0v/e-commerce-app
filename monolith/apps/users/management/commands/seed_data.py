"""
Seed command for the monolith.
Creates a consistent dataset across all apps for testing.

Usage:
    python manage.py seed_data
    python manage.py seed_data --clear   # wipe then re-seed
"""

import uuid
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


CATEGORIES = [
    {"name": "Electronics",   "description": "Gadgets, devices, and accessories"},
    {"name": "Clothing",      "description": "Apparel for men, women, and kids"},
    {"name": "Books",         "description": "Fiction, non-fiction, and textbooks"},
    {"name": "Home & Garden", "description": "Furniture, tools, and décor"},
]

PRODUCTS = [
    # Electronics
    {"name": "Wireless Headphones",  "category": "Electronics", "price": "79.99",  "description": "Bluetooth over-ear headphones with noise cancellation", "stock": 50},
    {"name": "Mechanical Keyboard",  "category": "Electronics", "price": "129.99", "description": "TKL mechanical keyboard with Cherry MX switches",        "stock": 30},
    {"name": "USB-C Hub",            "category": "Electronics", "price": "39.99",  "description": "7-in-1 USB-C hub with HDMI, USB 3.0, and SD card reader", "stock": 100},
    # Clothing
    {"name": "Classic White T-Shirt","category": "Clothing",    "price": "19.99",  "description": "100% cotton unisex t-shirt, available in S–XL",          "stock": 200},
    {"name": "Slim Fit Jeans",       "category": "Clothing",    "price": "49.99",  "description": "Mid-rise slim fit jeans in dark indigo",                  "stock": 80},
    {"name": "Running Sneakers",     "category": "Clothing",    "price": "89.99",  "description": "Lightweight mesh sneakers for road running",              "stock": 60},
    # Books
    {"name": "Clean Code",           "category": "Books",       "price": "34.99",  "description": "A handbook of agile software craftsmanship by R.C. Martin","stock": 40},
    {"name": "The Pragmatic Programmer", "category": "Books",  "price": "39.99",  "description": "From journeyman to master — classic software engineering", "stock": 35},
    {"name": "Design Patterns",      "category": "Books",       "price": "44.99",  "description": "Gang of Four — reusable solutions in OOP",               "stock": 25},
    # Home & Garden
    {"name": "Bamboo Desk Organiser","category": "Home & Garden","price": "24.99", "description": "Eco-friendly bamboo organiser with 5 compartments",       "stock": 70},
    {"name": "Cast Iron Skillet",    "category": "Home & Garden","price": "34.99", "description": "Pre-seasoned 10-inch cast iron skillet",                 "stock": 45},
    {"name": "LED Desk Lamp",        "category": "Home & Garden","price": "29.99", "description": "Touch-dimmable LED lamp with USB charging port",         "stock": 90},
]

USERS = [
    {"email": "admin@shop.com",   "username": "admin",   "password": "Admin1234!", "first_name": "Admin",   "last_name": "User",    "is_staff": True, "is_superuser": True,  "phone": "+1-555-0001", "address": "1 Admin Plaza, Springfield"},
    {"email": "alice@example.com","username": "alice",   "password": "Alice1234!", "first_name": "Alice",   "last_name": "Smith",   "is_staff": False,"is_superuser": False, "phone": "+1-555-0101", "address": "42 Maple Ave, Portland"},
    {"email": "bob@example.com",  "username": "bob",     "password": "Bob12345!",  "first_name": "Bob",     "last_name": "Johnson", "is_staff": False,"is_superuser": False, "phone": "+1-555-0102", "address": "7 Oak Street, Austin"},
    {"email": "carol@example.com","username": "carol",   "password": "Carol123!",  "first_name": "Carol",   "last_name": "Williams","is_staff": False,"is_superuser": False, "phone": "+1-555-0103", "address": "99 Pine Road, Denver"},
]


class Command(BaseCommand):
    help = "Seed the database with sample data for testing"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing data before seeding",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing data…")
            Notification.objects.all().delete()
            Payment.objects.all().delete()
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            CartItem.objects.all().delete()
            Cart.objects.all().delete()
            Inventory.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            User.objects.all().delete()
            self.stdout.write(self.style.WARNING("  All data cleared."))

        self.stdout.write("Seeding users…")
        users = self._seed_users()

        self.stdout.write("Seeding categories & products…")
        categories = self._seed_categories()
        products = self._seed_products(categories)

        self.stdout.write("Seeding inventory…")
        self._seed_inventory(products)

        self.stdout.write("Seeding carts…")
        self._seed_carts(users, products)

        self.stdout.write("Seeding orders & payments…")
        self._seed_orders(users, products)

        self.stdout.write("Seeding notifications…")
        self._seed_notifications(users)

        self.stdout.write(self.style.SUCCESS("\nDone! Monolith seeded successfully."))
        self._print_summary(users, products)

    # ── helpers ──────────────────────────────────────────────────────────────

    def _seed_users(self):
        created = []
        for data in USERS:
            user, new = User.objects.get_or_create(
                email=data["email"],
                defaults={
                    "username":     data["username"],
                    "first_name":   data["first_name"],
                    "last_name":    data["last_name"],
                    "is_staff":     data["is_staff"],
                    "is_superuser": data["is_superuser"],
                    "phone":        data["phone"],
                    "address":      data["address"],
                },
            )
            if new:
                user.set_password(data["password"])
                user.save()
                self.stdout.write(f"  + {user.email}")
            else:
                self.stdout.write(f"  ~ {user.email} (already exists)")
            created.append(user)
        return created

    def _seed_categories(self):
        cats = {}
        for data in CATEGORIES:
            cat, new = Category.objects.get_or_create(name=data["name"], defaults={"description": data["description"]})
            label = "+" if new else "~"
            self.stdout.write(f"  {label} {cat.name}")
            cats[cat.name] = cat
        return cats

    def _seed_products(self, categories):
        prods = []
        for data in PRODUCTS:
            cat = categories.get(data["category"])
            prod, new = Product.objects.get_or_create(
                name=data["name"],
                defaults={
                    "description": data["description"],
                    "price":       Decimal(data["price"]),
                    "category":    cat,
                    "is_active":   True,
                },
            )
            label = "+" if new else "~"
            self.stdout.write(f"  {label} {prod.name} (${prod.price})")
            prods.append((prod, data["stock"]))
        return prods

    def _seed_inventory(self, products):
        for prod, stock in products:
            inv, new = Inventory.objects.get_or_create(product=prod, defaults={"quantity": stock})
            if not new and inv.quantity == 0:
                inv.quantity = stock
                inv.save()
            label = "+" if new else "~"
            self.stdout.write(f"  {label} {prod.name}: {inv.quantity} units")

    def _seed_carts(self, users, products):
        # Give alice and bob a cart with a couple of items
        prod_list = [p for p, _ in products]
        for user in users[1:3]:  # alice, bob
            cart, _ = Cart.objects.get_or_create(user=user)
            for prod in prod_list[:3]:
                CartItem.objects.get_or_create(cart=cart, product=prod, defaults={"quantity": 1})
            self.stdout.write(f"  ~ cart for {user.email} ({cart.items.count()} items)")

    def _seed_orders(self, users, products):
        prod_list = [p for p, _ in products]

        order_specs = [
            # (user_index, status, items: [(prod_idx, qty)], payment_method, payment_status)
            (1, "delivered",  [(0, 1), (6, 2)], "credit_card",    "completed"),
            (1, "shipped",    [(3, 3), (9, 1)], "paypal",         "completed"),
            (2, "confirmed",  [(1, 1), (7, 1)], "debit_card",     "completed"),
            (2, "pending",    [(4, 2)],          "bank_transfer",  "pending"),
            (3, "processing", [(2, 1), (10, 1)], "credit_card",   "completed"),
            (3, "cancelled",  [(5, 1), (11, 1)], "paypal",        "failed"),
        ]

        for user_idx, status, items_spec, pay_method, pay_status in order_specs:
            user = users[user_idx]
            total = sum(prod_list[pi].price * qty for pi, qty in items_spec)

            order = Order.objects.create(
                user=user,
                status=status,
                total_amount=total,
                shipping_address=user.address,
                notes=f"Test order ({status})",
            )
            for prod_idx, qty in items_spec:
                prod = prod_list[prod_idx]
                OrderItem.objects.create(
                    order=order,
                    product=prod,
                    product_name=prod.name,
                    quantity=qty,
                    price=prod.price,
                )
            # Payment
            Payment.objects.create(
                order=order,
                amount=total,
                status=pay_status,
                payment_method=pay_method,
                transaction_id=str(uuid.uuid4()),
            )
            self.stdout.write(f"  + order #{order.id} for {user.email} [{status}] ${total}")

    def _seed_notifications(self, users):
        messages = [
            ("order_placed",    "Your order has been placed successfully."),
            ("order_confirmed", "Your order has been confirmed and is being prepared."),
            ("payment_success", "Payment received. Thank you for your purchase!"),
            ("order_shipped",   "Your order is on its way!"),
            ("order_delivered", "Your order has been delivered. Enjoy!"),
        ]
        for user in users[1:]:  # skip admin
            for ntype, msg in messages:
                Notification.objects.get_or_create(
                    user=user,
                    notification_type=ntype,
                    message=msg,
                )
            self.stdout.write(f"  + {len(messages)} notifications for {user.email}")

    def _print_summary(self, users, products):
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
        self.stdout.write("\nCredentials:")
        for u in USERS:
            role = "superuser" if u["is_superuser"] else "user"
            self.stdout.write(f"  {u['email']:30s}  pw: {u['password']:15s}  [{role}]")
