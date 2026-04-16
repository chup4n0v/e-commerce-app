"""
Seed command – user_service
Creates admin + 3 test users.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

USERS = [
    {"email": "admin@shop.com",    "username": "admin",  "password": "Admin1234!", "first_name": "Admin",  "last_name": "User",     "is_staff": True,  "is_superuser": True,  "phone": "+1-555-0001", "address": "1 Admin Plaza, Springfield"},
    {"email": "alice@example.com", "username": "alice",  "password": "Alice1234!", "first_name": "Alice",  "last_name": "Smith",    "is_staff": False, "is_superuser": False, "phone": "+1-555-0101", "address": "42 Maple Ave, Portland"},
    {"email": "bob@example.com",   "username": "bob",    "password": "Bob12345!",  "first_name": "Bob",    "last_name": "Johnson",  "is_staff": False, "is_superuser": False, "phone": "+1-555-0102", "address": "7 Oak Street, Austin"},
    {"email": "carol@example.com", "username": "carol",  "password": "Carol123!",  "first_name": "Carol",  "last_name": "Williams", "is_staff": False, "is_superuser": False, "phone": "+1-555-0103", "address": "99 Pine Road, Denver"},
]


class Command(BaseCommand):
    help = "Seed user_service with sample users"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all users first")

    def handle(self, *args, **options):
        if options["clear"]:
            User.objects.all().delete()
            self.stdout.write(self.style.WARNING("Users cleared."))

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
            label = "+" if new else "~"
            self.stdout.write(f"  {label} [{user.id}] {user.email}")

        self.stdout.write(self.style.SUCCESS(f"\nDone. {User.objects.count()} users in DB."))
        self.stdout.write("\nCredentials:")
        for u in USERS:
            self.stdout.write(f"  {u['email']:30s}  pw: {u['password']}")
