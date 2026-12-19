"""Routes REST du module utilisateurs (/api/utilisateurs/)."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttributionRoleViewSet,
    EnseignantViewSet,
    EtudiantViewSet,
    PersonnelAdministratifViewSet,
    RoleViewSet,
    TechnicienViewSet,
    UtilisateurViewSet,
)

router = DefaultRouter()
router.register(r'comptes', UtilisateurViewSet, basename='utilisateur')
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'attributions-roles', AttributionRoleViewSet, basename='attribution-role')
router.register(r'etudiants', EtudiantViewSet, basename='etudiant')
router.register(r'enseignants', EnseignantViewSet, basename='enseignant')
router.register(r'personnels', PersonnelAdministratifViewSet, basename='personnel')
router.register(r'techniciens', TechnicienViewSet, basename='technicien')

urlpatterns = [
    path('', include(router.urls)),
]
