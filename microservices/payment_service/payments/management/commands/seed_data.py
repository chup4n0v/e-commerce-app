"""
Seed command – payment_service
Creates payments that correspond to orders seeded in order_service.

order_id / user_id values must match order_service seed output (IDs 1-6).

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

import uuid
from decimal import Decimal
from django.core.management.base import BaseCommand
from payments.models import Payment

# (order_id, user_id, amount, payment_method, status)
PAYMENTS = [
    (1, 2, Decimal("149.97"), "credit_card",   "completed"),
    (2, 2, Decimal("84.96"),  "paypal",         "completed"),
    (3, 3, Decimal("169.98"), "debit_card",     "completed"),
    (4, 3, Decimal("99.98"),  "bank_transfer",  "pending"),
    (5, 4, Decimal("74.98"),  "credit_card",    "completed"),
    (6, 4, Decimal("119.98"), "paypal",         "failed"),
]


class Command(BaseCommand):
    help = "Seed payment_service with sample payments"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all payments first")

    def handle(self, *args, **options):
        if options["clear"]:
            Payment.objects.all().delete()
            self.stdout.write(self.style.WARNING("Payments cleared."))

        for order_id, user_id, amount, method, status in PAYMENTS:
            pay, new = Payment.objects.get_or_create(
                order_id=order_id,
                defaults={
                    "user_id":        user_id,
                    "amount":         amount,
                    "payment_method": method,
                    "status":         status,
                    "transaction_id": str(uuid.uuid4()),
                },
            )
            self.stdout.write(
                f"  {'+'if new else'~'} order_id={order_id} {method} ${amount} [{status}]"
            )

        self.stdout.write(self.style.SUCCESS(f"\nDone. {Payment.objects.count()} payments."))
