"""Vues API DRF du module structure."""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from utilisateurs.models import Role
from utilisateurs.permissions import EstResponsable
from utilisateurs.services import est_admin_global, get_structures_gerees_par_role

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
    ClotureAffectationSerializer,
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
    queryset = AffectationStructure.objects.select_related(
        'utilisateur',
        'structure',
        'structure__type_structure',
        'cree_par',
        'cloture_par',
    ).prefetch_related('attributions_roles', 'attributions_roles__role')
    serializer_class = AffectationStructureSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if est_admin_global(user):
            return queryset
        ids = get_structures_autorisees_ids(user)
        if not ids:
            return queryset.filter(utilisateur=user)
        return queryset.filter(structure_id__in=ids)

    def perform_create(self, serializer):
        serializer.save(cree_par=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[EstResponsable])
    def cloturer(self, request, pk=None):
        """Retire un utilisateur d'une structure sans supprimer son compte ni ses autres affectations."""
        affectation = self.get_object()
        if not est_admin_global(request.user):
            autorise = False
            for role_gestion in (
                Role.CodeRole.CHEF_ETABLISSEMENT,
                Role.CodeRole.CHEF_DEPARTEMENT,
                Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
            ):
                ids = get_structures_gerees_par_role(request.user, role_gestion)
                if ids and affectation.structure_id in ids:
                    autorise = True
                    break
            if not autorise:
                raise PermissionDenied(
                    "Vous n'êtes pas autorisé à clôturer une affectation dans cette structure."
                )

        if affectation.statut == AffectationStructure.StatutAffectation.TERMINEE:
            raise ValidationError('Cette affectation est déjà terminée.')

        serializer = ClotureAffectationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        nb_revoques = affectation.cloturer(
            auteur=request.user,
            motif=serializer.validated_data.get('motif_retrait', ''),
            date_fin=serializer.validated_data.get('date_fin'),
        )
        affectation.refresh_from_db()
        return Response({
            'detail': 'Affectation clôturée sans suppression du compte utilisateur.',
            'roles_revoques': nb_revoques,
            'affectation': self.get_serializer(affectation).data,
        })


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
