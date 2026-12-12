
from django.contrib import admin
from django.urls import path

from professionals.views import (
    ProfessionalCreateView,
    ProfessionalDetailView,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Créer une fiche professionnelle
    path(
        'api/professionals/',
        ProfessionalCreateView.as_view(),
        name='professional-create'
    ),

    # Consulter sa propre fiche
    path(
        'api/professionals/me/',
        ProfessionalDetailView.as_view(),
        name='professional-detail'
    ),
]
