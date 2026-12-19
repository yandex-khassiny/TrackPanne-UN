"""Routes REST du module signalements (/api/signalements/)."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AffectationViewSet,
    CategorieViewSet,
    DemandeAcquisitionViewSet,
    HistoriqueStatutViewSet,
    InterventionViewSet,
    NotificationViewSet,
    PanneViewSet,
)

router = DefaultRouter()
router.register(r'categories', CategorieViewSet, basename='categorie')
router.register(r'pannes', PanneViewSet, basename='panne')
router.register(r'affectations', AffectationViewSet, basename='affectation')
router.register(r'interventions', InterventionViewSet, basename='intervention')
router.register(r'historiques', HistoriqueStatutViewSet, basename='historique-statut')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'demandes-acquisition', DemandeAcquisitionViewSet, basename='demande-acquisition')

urlpatterns = [
    path('', include(router.urls)),
]
