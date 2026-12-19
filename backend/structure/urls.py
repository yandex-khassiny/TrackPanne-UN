"""Routes REST du module structure (/api/structure/)."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AffectationStructureViewSet,
    EquipementViewSet,
    LaboratoireViewSet,
    LocalViewSet,
    SalleViewSet,
    StructureViewSet,
    TypeStructureViewSet,
)

router = DefaultRouter()
router.register(r'types-structures', TypeStructureViewSet, basename='type-structure')
router.register(r'structures', StructureViewSet, basename='structure')
router.register(r'affectations', AffectationStructureViewSet, basename='affectation-structure')
router.register(r'locaux', LocalViewSet, basename='local')
router.register(r'salles', SalleViewSet, basename='salle')
router.register(r'laboratoires', LaboratoireViewSet, basename='laboratoire')
router.register(r'equipements', EquipementViewSet, basename='equipement')

urlpatterns = [
    path('', include(router.urls)),
]
