"""Permissions DRF du module signalements basées sur les rôles et affectations valides."""

from structure.permissions import get_structures_autorisees_ids
from utilisateurs.models import Role
from utilisateurs.permissions import EstCompteActif
from utilisateurs.services import est_admin_global


class PeutGererDemandeAcquisition(EstCompteActif):
    """Autorise la soumission/décision des demandes aux responsables actifs et techniciens."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if est_admin_global(request.user):
            return True
        return any(
            request.user.has_role(code)
            for code in (
                Role.CodeRole.CHEF_ETABLISSEMENT,
                Role.CodeRole.CHEF_DEPARTEMENT,
                Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
                Role.CodeRole.TECHNICIEN,
            )
        )


def filtrer_pannes_pour_utilisateur(queryset, utilisateur):
    """Applique le périmètre d'accès des pannes selon les rôles et affectations non expirés."""
    if est_admin_global(utilisateur):
        return queryset

    structures_ids = set()
    for role_chef in (
        Role.CodeRole.CHEF_ETABLISSEMENT,
        Role.CodeRole.CHEF_DEPARTEMENT,
        Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
    ):
        ids_role = get_structures_autorisees_ids(utilisateur, role_code=role_chef)
        if ids_role:
            structures_ids.update(ids_role)

    if structures_ids:
        return queryset.filter(equipement__local__structure_id__in=structures_ids)

    if utilisateur.has_role(Role.CodeRole.TECHNICIEN) and hasattr(
        utilisateur, 'profil_technicien'
    ):
        return queryset.filter(
            affectations__technicien=utilisateur.profil_technicien
        ).distinct()

    return queryset.filter(declarant=utilisateur)
