

from django.urls import path

from .views import (
    CategoryListCreateView,
    CategoryDetailView,
    ProfessionalDirectoryListView,
    ProfessionalDirectoryDetailView,
)

urlpatterns = [
    # Categories
    path(
        "categories/",
        CategoryListCreateView.as_view(),
        name="category-list-create"
    ),
    path(
        "categories/<uuid:id>/",
        CategoryDetailView.as_view(),
        name="category-detail"
    ),

    # Professionals directory
    path(
        "professionals/",
        ProfessionalDirectoryListView.as_view(),
        name="professional-directory-list"
    ),
    path(
        "professionals/<uuid:id>/",
        ProfessionalDirectoryDetailView.as_view(),
        name="professional-directory-detail"
    ),
]

