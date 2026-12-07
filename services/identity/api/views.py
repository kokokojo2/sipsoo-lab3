import time

import jwt
import pika
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from rest_framework.response import Response
from rest_framework.views import APIView

from api import events
from api.serializers import LoginSerializer, RegisterSerializer

TOKEN_TTL_SECONDS = 3600


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
        )
        if user is None:
            return Response({"detail": "Invalid credentials"}, status=401)

        issued_at = int(time.time())
        token = jwt.encode(
            {
                "sub": str(user.id),
                "username": user.username,
                "iat": issued_at,
                "exp": issued_at + TOKEN_TTL_SECONDS,
            },
            settings.JWT_SECRET,
            algorithm="HS256",
        )
        return Response(
            {
                "access_token": token,
                "token_type": "Bearer",
                "expires_in": TOKEN_TTL_SECONDS,
                "user_id": user.id,
            }
        )


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=serializer.validated_data["username"],
                    password=serializer.validated_data["password"],
                )
                events.publish_user_registered({"user_id": user.id, "username": user.username})
        except IntegrityError:
            return Response({"detail": "Username already taken"}, status=409)
        except pika.exceptions.AMQPError as exc:
            return Response({"detail": "Event broker unavailable", "reason": str(exc)}, status=503)
        return Response({"user_id": user.id, "username": user.username}, status=201)
