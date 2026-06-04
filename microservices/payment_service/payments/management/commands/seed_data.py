"""
Seed command – payment_service
Creates 500 payments corresponding to orders seeded in order_service.
order_id 1-500 must match order_service seed output.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

import uuid
import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import connection
from payments.models import Payment

PAY_METHODS = ["credit_card", "debit_card", "paypal", "bank_transfer"]

# Maps order status → payment status (mirrors order_service seed logic)
STATUSES = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]
PAY_STATUS_MAP = {
    "delivered":  "completed",
    "shipped":    "completed",
    "confirmed":  "completed",
    "processing": "completed",
    "pending":    "pending",
    "cancelled":  "failed",
}

random.seed(42)


class Command(BaseCommand):
    help = "Seed payment_service: 500 payments matching order_service orders"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate payments first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "payments" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Payments truncated."))

        for i in range(500):
            order_id   = i + 1
            user_id    = (i % 100) + 1
            order_status = STATUSES[i % len(STATUSES)]
            pay_status = PAY_STATUS_MAP[order_status]
            amount     = Decimal(str(round(random.uniform(15.00, 450.00), 2)))

            pay, new = Payment.objects.get_or_create(
                order_id=order_id,
                defaults={
                    "user_id":        user_id,
                    "amount":         amount,
                    "payment_method": random.choice(PAY_METHODS),
                    "status":         pay_status,
                    "transaction_id": str(uuid.uuid4()),
                },
            )
            if (i + 1) % 50 == 0:
                self.stdout.write(f"  {i + 1} payments created…")

        self.stdout.write(self.style.SUCCESS(f"\nDone. {Payment.objects.count()} payments."))
