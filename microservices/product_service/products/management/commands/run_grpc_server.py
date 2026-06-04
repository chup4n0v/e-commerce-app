from django.core.management.base import BaseCommand
from products.grpc_server import serve


class Command(BaseCommand):
    help = 'Start the gRPC server for product_service'

    def handle(self, *args, **options):
        self.stdout.write('Starting gRPC server on port 50051...')
        serve()
