"""Permissions DRF du module signalements."""

from structure.permissions import get_structures_autorisees_ids
from utilisateurs.models import Role
from utilisateurs.permissions import EstCompteActif


class PeutGererDemandeAcquisition(EstCompteActif):
    """Autorise la soumission/décision des demandes aux responsables et administrateurs."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.user.is_superuser:
            return True
        return any(
            request.user.has_role(code)
            for code in (
                Role.CodeRole.ADMINISTRATEUR,
                Role.CodeRole.CHEF_ETABLISSEMENT,
                Role.CodeRole.CHEF_DEPARTEMENT,
                Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
                Role.CodeRole.TECHNICIEN,
            )
        )


def filtrer_pannes_pour_utilisateur(queryset, utilisateur):
    """Applique le périmètre d'accès des pannes selon le rôle et la structure."""
    if utilisateur.is_superuser or utilisateur.has_role(Role.CodeRole.ADMINISTRATEUR):
        return queryset

    structures_ids = get_structures_autorisees_ids(utilisateur)
    est_chef = any(
        utilisateur.has_role(code)
        for code in (
            Role.CodeRole.CHEF_ETABLISSEMENT,
            Role.CodeRole.CHEF_DEPARTEMENT,
            Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
        )
    )
    if est_chef and structures_ids:
        return queryset.filter(equipement__local__structure_id__in=structures_ids)

    if utilisateur.has_role(Role.CodeRole.TECHNICIEN) and hasattr(
        utilisateur, 'profil_technicien'
    ):
        return queryset.filter(
            affectations__technicien=utilisateur.profil_technicien
        ).distinct()

    return queryset.filter(declarant=utilisateur)
