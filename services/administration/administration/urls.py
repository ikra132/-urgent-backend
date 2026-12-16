from django.urls import path

from .views import (
    ModerationRequestListView,
    ModerationRequestDetailView,
    ApproveRequestView,
    RejectRequestView,
    DeactivateProfessionalView,
    ReactivateProfessionalView,
)

urlpatterns = [
    path(
        "requests/",
        ModerationRequestListView.as_view(),
        name="moderation-request-list",
    ),
    path(
        "requests/<uuid:pk>/",
        ModerationRequestDetailView.as_view(),
        name="moderation-request-detail",
    ),
    path(
        "requests/<uuid:pk>/approve/",
        ApproveRequestView.as_view(),
        name="moderation-request-approve",
    ),
    path(
        "requests/<uuid:pk>/reject/",
        RejectRequestView.as_view(),
        name="moderation-request-reject",
    ),
    path(
        "professionals/<uuid:pk>/deactivate/",
        DeactivateProfessionalView.as_view(),
        name="professional-deactivate",
    ),
    path(
        "professionals/<uuid:pk>/reactivate/",
        ReactivateProfessionalView.as_view(),
        name="professional-reactivate",
    ),
]