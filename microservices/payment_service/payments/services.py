import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

INTERNAL_HEADERS = {
    'X-Internal-Api-Key': settings.INTERNAL_API_KEY,
    'Content-Type': 'application/json',
}


def get_order(order_id):
    """Fetch order details from order_service."""
    try:
        url = f"{settings.ORDER_SERVICE_URL}/api/orders/internal/{order_id}/"
        response = requests.get(url, headers=INTERNAL_HEADERS, timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except requests.RequestException as e:
        logger.error(f"Failed to fetch order {order_id}: {e}")
        return None


def update_order_status(order_id, new_status):
    """Update order status in order_service."""
    try:
        url = f"{settings.ORDER_SERVICE_URL}/api/orders/{order_id}/status/"
        requests.patch(
            url,
            json={'status': new_status},
            headers=INTERNAL_HEADERS,
            timeout=5,
        )
    except requests.RequestException as e:
        logger.error(f"Failed to update order {order_id} status to {new_status}: {e}")


def confirm_inventory(product_id, quantity):
    """Confirm stock deduction after successful payment."""
    try:
        url = f"{settings.INVENTORY_SERVICE_URL}/api/inventory/{product_id}/confirm/"
        requests.post(
            url,
            json={'quantity': quantity},
            headers=INTERNAL_HEADERS,
            timeout=5,
        )
    except requests.RequestException as e:
        logger.error(f"Failed to confirm inventory for product {product_id}: {e}")


def release_inventory(product_id, quantity):
    """Release reserved stock on payment failure."""
    try:
        url = f"{settings.INVENTORY_SERVICE_URL}/api/inventory/{product_id}/release/"
        requests.post(
            url,
            json={'quantity': quantity},
            headers=INTERNAL_HEADERS,
            timeout=5,
        )
    except requests.RequestException as e:
        logger.error(f"Failed to release inventory for product {product_id}: {e}")


def send_notification(user_id, notification_type, message):
    """Send a notification via notification_service."""
    try:
        url = f"{settings.NOTIFICATION_SERVICE_URL}/api/notifications/internal/"
        requests.post(
            url,
            json={
                'user_id': user_id,
                'notification_type': notification_type,
                'message': message,
            },
            headers=INTERNAL_HEADERS,
            timeout=5,
        )
    except requests.RequestException as e:
        logger.error(f"Failed to send notification to user {user_id}: {e}")
