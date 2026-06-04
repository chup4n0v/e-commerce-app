import grpc
import logging
from django.conf import settings

import product_pb2
import product_pb2_grpc

logger = logging.getLogger(__name__)


def get_product_details(product_id):
    """Fetch product details from product_service via gRPC."""
    try:
        channel = grpc.insecure_channel(settings.PRODUCT_GRPC_URL)
        stub = product_pb2_grpc.ProductServiceStub(channel)
        response = stub.GetProduct(
            product_pb2.ProductRequest(id=product_id),
            timeout=5,
        )
        if response.found:
            return {
                'id': response.id,
                'name': response.name,
                'price': response.price,
                'is_active': response.is_active,
            }
        return None
    except grpc.RpcError as e:
        logger.error(f"gRPC failed for product {product_id}: {e}")
        return None
