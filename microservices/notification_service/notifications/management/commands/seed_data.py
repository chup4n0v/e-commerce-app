"""
Seed command – notification_service
Creates ~300 notifications across 100 users (3 per user).
user_id values must match user_service seed output (IDs 2-101).

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

import random
from django.core.management.base import BaseCommand
from django.db import connection
from notifications.models import Notification

NOTIF_TYPES = [
    "order_placed",
    "order_confirmed",
    "order_shipped",
    "order_delivered",
    "payment_success",
    "payment_failed",
    "general",
]

MESSAGES = {
    "order_placed":    "Your order has been placed successfully.",
    "order_confirmed": "Your order has been confirmed and is being prepared.",
    "order_shipped":   "Your order is on its way!",
    "order_delivered": "Your order has been delivered. Enjoy!",
    "payment_success": "Payment received. Thank you for your purchase!",
    "payment_failed":  "Your payment could not be processed. Please try again.",
    "general":         "Thank you for shopping with us!",
}

random.seed(42)


class Command(BaseCommand):
    help = "Seed notification_service: ~300 notifications for 100 users"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Truncate notifications first")

    def handle(self, *args, **options):
        if options["clear"]:
            with connection.cursor() as cur:
                cur.execute('TRUNCATE TABLE "notifications" RESTART IDENTITY CASCADE')
            self.stdout.write(self.style.WARNING("Notifications truncated."))

        count = 0
        for user_id in range(1, 101):  # user_ids 1-100
            for ntype in random.sample(NOTIF_TYPES, k=3):
                Notification.objects.create(
                    user_id=user_id,
                    notification_type=ntype,
                    message=MESSAGES[ntype],
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(f"\nDone. {Notification.objects.count()} notifications."))
