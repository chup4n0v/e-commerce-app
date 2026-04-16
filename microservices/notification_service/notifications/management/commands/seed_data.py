"""
Seed command – notification_service
Creates sample notifications for test users.

user_id values must match user_service seed output.

Usage (inside container):
    python manage.py seed_data
    python manage.py seed_data --clear
"""

from django.core.management.base import BaseCommand
from notifications.models import Notification

# (user_id, notification_type, message)
NOTIFICATIONS = [
    # alice (user_id=2)
    (2, "order_placed",    "Your order #1 has been placed successfully."),
    (2, "payment_success", "Payment received for order #1. Thank you!"),
    (2, "order_confirmed", "Order #1 has been confirmed and is being prepared."),
    (2, "order_shipped",   "Order #1 is on its way!"),
    (2, "order_delivered", "Order #1 has been delivered. Enjoy!"),
    (2, "order_placed",    "Your order #2 has been placed successfully."),
    (2, "payment_success", "Payment received for order #2. Thank you!"),
    # bob (user_id=3)
    (3, "order_placed",    "Your order #3 has been placed successfully."),
    (3, "payment_success", "Payment received for order #3. Thank you!"),
    (3, "order_confirmed", "Order #3 has been confirmed and is being prepared."),
    (3, "order_placed",    "Your order #4 has been placed successfully."),
    # carol (user_id=4)
    (4, "order_placed",    "Your order #5 has been placed successfully."),
    (4, "payment_success", "Payment received for order #5. Thank you!"),
    (4, "order_placed",    "Your order #6 has been placed successfully."),
    (4, "payment_failed",  "Payment for order #6 failed. Please try again."),
    (4, "general",         "Your order #6 has been cancelled."),
]


class Command(BaseCommand):
    help = "Seed notification_service with sample notifications"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Delete all notifications first")

    def handle(self, *args, **options):
        if options["clear"]:
            Notification.objects.all().delete()
            self.stdout.write(self.style.WARNING("Notifications cleared."))

        for user_id, ntype, message in NOTIFICATIONS:
            notif = Notification.objects.create(
                user_id=user_id,
                notification_type=ntype,
                message=message,
            )
            self.stdout.write(f"  + user_id={user_id} [{ntype}]")

        self.stdout.write(self.style.SUCCESS(f"\nDone. {Notification.objects.count()} notifications."))
