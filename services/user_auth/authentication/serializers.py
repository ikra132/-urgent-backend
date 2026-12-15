

import re

from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )

    role = serializers.ChoiceField(
        choices=[
            User.Role.CUSTOMER,
            User.Role.PROFESSIONAL,
        ],
        required=False,
        default=User.Role.CUSTOMER
    )

    class Meta:
        model = User
        fields = ["id", "email", "password", "role"]
        read_only_fields = ["id"]

    def validate_email(self, value):
        return value.strip().lower()

    def create(self, validated_data):
        password = validated_data.pop("password")
        email = validated_data["email"]

        base_username = re.sub(
            r"[^a-zA-Z0-9]",
            "",
            email.split("@")[0]
        ) or "user"

        username = base_username
        counter = 1

        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        return User.objects.create_user(
            username=username,
            password=password,
            **validated_data
        )


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = "email"

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["email"] = user.email
        return token

    def validate(self, attrs):
        email = attrs.get("email", "").strip().lower()
        password = attrs.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise AuthenticationFailed("Email ou mot de passe incorrect.")

        authenticated_user = authenticate(
            request=self.context.get("request"),
            username=user.username,
            password=password
        )

        if authenticated_user is None:
            raise AuthenticationFailed("Email ou mot de passe incorrect.")

        if not authenticated_user.is_active:
            raise AuthenticationFailed("Ce compte est désactivé.")

        refresh = self.get_token(authenticated_user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "role"]
