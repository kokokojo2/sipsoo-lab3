import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed


class TokenUser:
    is_authenticated = True

    def __init__(self, user_id, username):
        self.id = user_id
        self.username = username


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return None
        try:
            payload = jwt.decode(header[7:], settings.JWT_SECRET, algorithms=["HS256"])
        except jwt.PyJWTError:
            raise AuthenticationFailed("Invalid or expired token")
        return TokenUser(int(payload["sub"]), payload.get("username", "")), payload

    def authenticate_header(self, request):
        return "Bearer"
