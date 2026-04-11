from rest_framework.permissions import BasePermission
from django.conf import settings


class IsInternalService(BasePermission):
    """
    Grants access to requests that supply the correct internal API key
    via the X-Internal-Api-Key header.
    """

    def has_permission(self, request, view):
        api_key = request.headers.get('X-Internal-Api-Key')
        return api_key == settings.INTERNAL_API_KEY
