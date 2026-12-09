
from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):

    message = "You must be an administrator to perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == "ADMIN"
        )
