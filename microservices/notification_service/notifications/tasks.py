from celery import shared_task
from .models import Notification


@shared_task(name='notifications.tasks.create_notification')
def create_notification(user_id, notification_type, message):
    Notification.objects.create(
        user_id=user_id,
        notification_type=notification_type,
        message=message,
    )
