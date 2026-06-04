import grpc
import django
from concurrent import futures

import product_pb2
import product_pb2_grpc


class ProductServicer(product_pb2_grpc.ProductServiceServicer):
    def GetProduct(self, request, context):
        from products.models import Product
        try:
            p = Product.objects.get(pk=request.id)
            return product_pb2.ProductResponse(
                found=True,
                id=p.id,
                name=p.name,
                price=str(p.price),
                is_active=p.is_active,
            )
        except Product.DoesNotExist:
            return product_pb2.ProductResponse(found=False)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    product_pb2_grpc.add_ProductServiceServicer_to_server(ProductServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    server.wait_for_termination()
