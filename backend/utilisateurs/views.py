"""Vues API DRF de base pour le module utilisateurs."""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    AttributionRole,
    Enseignant,
    Etudiant,
    PersonnelAdministratif,
    Role,
    Technicien,
    Utilisateur,
)
from .permissions import EstAdministrateur, EstCompteActif, EstResponsable
from .serializers import (
    AttributionRoleSerializer,
    EnseignantSerializer,
    EtudiantSerializer,
    PersonnelAdministratifSerializer,
    RoleSerializer,
    TechnicienSerializer,
    UtilisateurSerializer,
)


class UtilisateurViewSet(viewsets.ModelViewSet):
    """Point d'entrée REST pour la gestion des utilisateurs."""

    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [EstResponsable]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.has_role(Role.CodeRole.ADMINISTRATEUR):
            return queryset
        if user.has_role(Role.CodeRole.CHEF_ETABLISSEMENT) or user.has_role(
            Role.CodeRole.CHEF_DEPARTEMENT
        ) or user.has_role(Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF):
            # Filtre strict par périmètre hiérarchique des affectations actives
            structures_ids = set()
            for affectation in user.affectations_structures.select_related('structure').filter(
                statut='active'
            ):
                structures_ids.update(affectation.structure.get_descendants_ids())
            return queryset.filter(
                affectations_structures__structure_id__in=structures_ids
            ).distinct()
        return queryset.filter(pk=user.pk)

    @action(detail=False, methods=['get'], permission_classes=[EstCompteActif])
    def me(self, request):
        """Retourne le profil de l'utilisateur authentifié."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [EstAdministrateur]


class AttributionRoleViewSet(viewsets.ModelViewSet):
    queryset = AttributionRole.objects.select_related('utilisateur', 'role')
    serializer_class = AttributionRoleSerializer
    permission_classes = [EstAdministrateur]


class EtudiantViewSet(viewsets.ModelViewSet):
    queryset = Etudiant.objects.select_related('utilisateur')
    serializer_class = EtudiantSerializer
    permission_classes = [EstResponsable]


class EnseignantViewSet(viewsets.ModelViewSet):
    queryset = Enseignant.objects.select_related('utilisateur')
    serializer_class = EnseignantSerializer
    permission_classes = [EstResponsable]


class PersonnelAdministratifViewSet(viewsets.ModelViewSet):
    queryset = PersonnelAdministratif.objects.select_related('utilisateur')
    serializer_class = PersonnelAdministratifSerializer
    permission_classes = [EstResponsable]


class TechnicienViewSet(viewsets.ModelViewSet):
    queryset = Technicien.objects.select_related('utilisateur').prefetch_related(
        'categories_competences'
    )
    serializer_class = TechnicienSerializer
    permission_classes = [EstResponsable]
