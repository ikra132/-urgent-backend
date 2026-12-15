
from django.shortcuts import get_object_or_404

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, BasePermission

from .models import Professional
from .serializers import ProfessionalSerializer
from .events.publisher import publish_event


class IsProfessional(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.token.get("role") == "PROFESSIONAL"
        )


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.token.get("role") == "ADMIN"
        )


class ProfessionalCreateView(generics.CreateAPIView):
    """
    Create a professional profile and publish ProfessionalCreated.
    """

    queryset = Professional.objects.all()
    serializer_class = ProfessionalSerializer
    permission_classes = [IsAuthenticated, IsProfessional]

    def perform_create(self, serializer):
        professional = serializer.save(
            user_id=self.request.user.id
        )

        publish_event(
            "ProfessionalCreated",
            ProfessionalSerializer(professional).data
        )


class ProfessionalDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve or update the authenticated professional's profile.
    """

    serializer_class = ProfessionalSerializer
    permission_classes = [IsAuthenticated, IsProfessional]

    def get_object(self):
        return get_object_or_404(
            Professional,
            user_id=self.request.user.id
        )

    def perform_update(self, serializer):
        professional = serializer.save(
            status=Professional.Status.PENDING
        )

        publish_event(
            "ProfessionalUpdated",
            ProfessionalSerializer(professional).data
        )


class ProfessionalAdminListView(generics.ListAPIView):
    """
    List all professional profiles for administrators only.
    """

    queryset = Professional.objects.all().order_by("-created_at")
    serializer_class = ProfessionalSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]
