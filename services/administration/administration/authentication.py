
from rest_framework_simplejwt.authentication import (
    JWTStatelessUserAuthentication,
)
from rest_framework_simplejwt.models import TokenUser


class RoleAwareTokenUser(TokenUser):

    @property
    def role(self):
        return self.token.get("role")


class RoleAwareJWTAuthentication(JWTStatelessUserAuthentication):

    def get_user(self, validated_token):
        return RoleAwareTokenUser(validated_token)
