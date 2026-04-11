import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

INTERNAL_HEADERS = {
    'X-Internal-Api-Key': settings.INTERNAL_API_KEY,
    'Content-Type': 'application/json',
}


def get_cart(user_id):
    """Fetch cart contents from cart_service."""
    try:
        url = f"{settings.CART_SERVICE_URL}/api/cart/internal/{user_id}/"
        response = requests.get(url, headers=INTERNAL_HEADERS, timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except requests.RequestException as e:
        logger.error(f"Failed to fetch cart for user {user_id}: {e}")
        return None


def clear_cart(user_id):
    """Clear cart in cart_service after order is placed."""
    try:
        url = f"{settings.CART_SERVICE_URL}/api/cart/internal/{user_id}/"
        requests.delete(url, headers=INTERNAL_HEADERS, timeout=5)
    except requests.RequestException as e:
        logger.error(f"Failed to clear cart for user {user_id}: {e}")


def reserve_inventory(product_id, quantity):
    """Reserve stock in inventory_service. Returns (success, response_body)."""
    try:
        url = f"{settings.INVENTORY_SERVICE_URL}/api/inventory/{product_id}/reserve/"
        response = requests.post(
            url,
            json={'quantity': quantity},
            headers=INTERNAL_HEADERS,
            timeout=5,
        )
        return response.status_code == 200, response.json() if response.content else {}
    except requests.RequestException as e:
        logger.error(f"Failed to reserve inventory for product {product_id}: {e}")
        return False, {'error': str(e)}


def release_inventory(product_id, quantity):
    """Release previously reserved stock."""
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
