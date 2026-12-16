from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication
from rest_framework_simplejwt.models import TokenUser


class RoleAwareTokenUser(TokenUser):

    @property
    def role(self):
        return self.token.get("role")


class RoleAwareJWTAuthentication(JWTStatelessUserAuthentication):

    def get_user(self, validated_token):
        return RoleAwareTokenUser(validated_token)

    def authenticate(self, request):
        raw_token = request.COOKIES.get("access_token")

        if raw_token is None:
            return super().authenticate(request)

        validated_token = self.get_validated_token(raw_token)
        return self.get_user(validated_token), validated_token