"""Vues API DRF de base pour le module structure."""

from rest_framework import viewsets

from .models import (
    AffectationStructure,
    Equipement,
    Laboratoire,
    Local,
    Salle,
    Structure,
    TypeStructure,
)
from .permissions import LectureAuthentifieeEcritureResponsable, get_structures_autorisees_ids
from .serializers import (
    AffectationStructureSerializer,
    EquipementSerializer,
    LaboratoireSerializer,
    LocalSerializer,
    SalleSerializer,
    StructureSerializer,
    TypeStructureSerializer,
)


class TypeStructureViewSet(viewsets.ModelViewSet):
    queryset = TypeStructure.objects.all()
    serializer_class = TypeStructureSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]


class StructureViewSet(viewsets.ModelViewSet):
    queryset = Structure.objects.select_related('type_structure', 'parent')
    serializer_class = StructureSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]


class AffectationStructureViewSet(viewsets.ModelViewSet):
    queryset = AffectationStructure.objects.select_related('utilisateur', 'structure')
    serializer_class = AffectationStructureSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        ids = get_structures_autorisees_ids(self.request.user)
        if ids is None:
            return queryset
        return queryset.filter(structure_id__in=ids)


class LocalViewSet(viewsets.ModelViewSet):
    queryset = Local.objects.select_related('structure')
    serializer_class = LocalSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        ids = get_structures_autorisees_ids(self.request.user)
        if ids is None:
            return queryset
        return queryset.filter(structure_id__in=ids)


class SalleViewSet(viewsets.ModelViewSet):
    queryset = Salle.objects.select_related('structure')
    serializer_class = SalleSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        ids = get_structures_autorisees_ids(self.request.user)
        if ids is None:
            return queryset
        return queryset.filter(structure_id__in=ids)


class LaboratoireViewSet(viewsets.ModelViewSet):
    queryset = Laboratoire.objects.select_related('structure')
    serializer_class = LaboratoireSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        ids = get_structures_autorisees_ids(self.request.user)
        if ids is None:
            return queryset
        return queryset.filter(structure_id__in=ids)


class EquipementViewSet(viewsets.ModelViewSet):
    queryset = Equipement.objects.select_related('local', 'local__structure')
    serializer_class = EquipementSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        ids = get_structures_autorisees_ids(self.request.user)
        if ids is None:
            return queryset
        return queryset.filter(local__structure_id__in=ids)
