
from uuid import UUID

from rest_framework.response import Response
from rest_framework import generics
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
    BasePermission,
)
from rest_framework.exceptions import ValidationError

from .models import Category, ProfessionalDirectory, Review
from .serializers import (
    CategorySerializer,
    ProfessionalDirectorySerializer,
    ReviewSerializer,
)


# ==========================================
# PERMISSIONS
# ==========================================

class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.auth
            and request.auth.get("role") == "ADMIN"
        )


# ==========================================
# CATEGORY VIEWS
# ==========================================

class CategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(
            is_active=True
        ).order_by("name")

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsAdminRole()]
        return [AllowAny()]


class CategoryDetailView(generics.RetrieveUpdateAPIView):
    lookup_url_kwarg = "id"
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [IsAuthenticated(), IsAdminRole()]
        return [AllowAny()]

    def delete(self, request, *args, **kwargs):
        category = self.get_object()
        category.is_active = False
        category.save(update_fields=["is_active"])
        return Response(
            {"detail": "Category deactivated successfully."},
            status=200
        )


# ==========================================
# PROFESSIONAL DIRECTORY
# ==========================================

class ProfessionalDirectoryListView(generics.ListAPIView):
    serializer_class = ProfessionalDirectorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        professionals = ProfessionalDirectory.objects.filter(
            status="APPROVED",
            is_active=True
        )

        city = self.request.query_params.get("city")

        if city and city.lower() != "tous":
            professionals = professionals.filter(
                city__iexact=city.strip()
            )

        budget = self.request.query_params.get("budget")

        if budget:
            try:
                budget = int(budget)
                if budget < 0:
                    raise ValueError
            except (ValueError, TypeError):
                raise ValidationError({
                    "budget": "Le budget doit être un nombre positif."
                })

            professionals = professionals.filter(
                budget_min__lte=budget
            )

        category_id = self.request.query_params.get("category_id")

        if category_id and category_id.lower() != "tous":
            try:
                category_id = UUID(category_id)
            except ValueError:
                raise ValidationError({
                    "category_id": "Identifiant de catégorie invalide."
                })

            professionals = professionals.filter(
                category_id=category_id
            )

        availability = self.request.query_params.get("availability")

        if availability and availability.lower() in ("true", "1"):
            professionals = professionals.filter(
                availability=True
            )

        return professionals.order_by("full_name")


# ==========================================
# PROFESSIONAL DETAIL
# ==========================================

class ProfessionalDirectoryDetailView(generics.RetrieveAPIView):
    serializer_class = ProfessionalDirectorySerializer
    permission_classes = [AllowAny]

    lookup_field = "id"
    lookup_url_kwarg = "id"

    def get_queryset(self):
        return ProfessionalDirectory.objects.filter(
            status="APPROVED",
            is_active=True
        )


# ==========================================
# PROFESSIONAL REVIEWS
# ==========================================

class ProfessionalReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        professional_id = self.kwargs.get("id")

        return Review.objects.filter(
            professional_id=professional_id,
            professional__status="APPROVED",
            professional__is_active=True
        ).order_by("-created_at")

    def perform_create(self, serializer):
        professional_id = self.kwargs.get("id")

        professional = ProfessionalDirectory.objects.filter(
            id=professional_id,
            status="APPROVED",
            is_active=True
        ).first()

        if not professional:
            raise ValidationError(
                {"professional": "Professionnel introuvable ou indisponible."}
            )

        serializer.save(
            professional=professional,
            customer_id=None
        )
