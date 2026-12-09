from django.urls import path

from .views import (
    ModerationRequestListView,
    ModerationRequestDetailView,
    ApproveRequestView,
    RejectRequestView,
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
]