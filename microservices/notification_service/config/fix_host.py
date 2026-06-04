class FixHostMiddleware:
    """Replace underscored Docker hostnames that fail RFC 1034/1035 validation."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.META.get('HTTP_HOST', '')
        if '_' in host:
            request.META['HTTP_HOST'] = 'localhost'
        return self.get_response(request)
