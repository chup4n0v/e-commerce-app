from rest_framework_simplejwt.authentication import JWTAuthentication


class TokenUser:
    """Lightweight user object built from JWT claims — no DB query."""

    def __init__(self, payload):
        self.id = payload.get("user_id")
        self.pk = self.id
        self.is_active = True
        self.is_staff = payload.get("is_staff", False)
        self.is_superuser = payload.get("is_superuser", False)

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def __str__(self):
        return f"TokenUser(id={self.id})"


class NoDBJWTAuthentication(JWTAuthentication):
    """Validate JWT signature but never touch the user table."""

    def get_user(self, validated_token):
        return TokenUser(validated_token)
