"""Permissions et utilitaires de périmètre organisationnel pour le module structure."""

from utilisateurs.models import Role
from utilisateurs.permissions import EstCompteActif
from utilisateurs.services import (
    est_admin_global,
    get_structures_autorisees_ids as _get_structures_autorisees_ids,
)


def get_structures_autorisees_ids(utilisateur, role_code=None):
    """Retourne None (accès global) ou les IDs de structures actives et non expirées."""
    return _get_structures_autorisees_ids(utilisateur, role_code=role_code)


class LectureAuthentifieeEcritureResponsable(EstCompteActif):
    """Lecture pour tout compte actif ; écriture réservée aux responsables."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if est_admin_global(request.user):
            return True
        return any(
            request.user.has_role(code)
            for code in (
                Role.CodeRole.CHEF_ETABLISSEMENT,
                Role.CodeRole.CHEF_DEPARTEMENT,
                Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
            )
        )
