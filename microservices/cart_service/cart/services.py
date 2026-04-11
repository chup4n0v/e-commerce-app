import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def get_product_details(product_id):
    """Fetch product details from product_service."""
    try:
        url = f"{settings.PRODUCT_SERVICE_URL}/api/products/{product_id}/"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except requests.RequestException as e:
        logger.error(f"Failed to fetch product {product_id}: {e}")
        return None
