"""Routes REST du module utilisateurs (/api/utilisateurs/)."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttributionRoleViewSet,
    EnseignantViewSet,
    EtudiantViewSet,
    JournalAuditViewSet,
    PersonnelAdministratifViewSet,
    RoleViewSet,
    TechnicienViewSet,
    UtilisateurViewSet,
    csrf_cookie_view,
    dashboard_view,
    login_view,
    logout_view,
)

router = DefaultRouter()
router.register(r'comptes', UtilisateurViewSet, basename='utilisateur')
router.register(r'roles', RoleViewSet, basename='role')
router.register(r'attributions-roles', AttributionRoleViewSet, basename='attribution-role')
router.register(r'etudiants', EtudiantViewSet, basename='etudiant')
router.register(r'enseignants', EnseignantViewSet, basename='enseignant')
router.register(r'personnels', PersonnelAdministratifViewSet, basename='personnel')
router.register(r'techniciens', TechnicienViewSet, basename='technicien')
router.register(r'audit', JournalAuditViewSet, basename='journal-audit')

urlpatterns = [
    path('auth/csrf/', csrf_cookie_view, name='auth-csrf'),
    path('auth/login/', login_view, name='auth-login'),
    path('auth/logout/', logout_view, name='auth-logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('', include(router.urls)),
]
