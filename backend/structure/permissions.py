"""Permissions et utilitaires de périmètre organisationnel pour le module structure."""

from utilisateurs.models import Role
from utilisateurs.permissions import EstCompteActif


def get_structures_autorisees_ids(utilisateur):
    """Retourne les IDs des structures (et sous-structures) gérées par l'utilisateur."""
    if utilisateur.is_superuser or utilisateur.has_role(Role.CodeRole.ADMINISTRATEUR):
        return None  # None signifie accès global
    ids = set()
    affectations = utilisateur.affectations_structures.select_related('structure').filter(
        statut='active'
    )
    for affectation in affectations:
        ids.update(affectation.structure.get_descendants_ids())
    return ids


class LectureAuthentifieeEcritureResponsable(EstCompteActif):
    """Lecture pour tout compte actif ; écriture réservée aux responsables."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        if request.user.is_superuser:
            return True
        return any(
            request.user.has_role(code)
            for code in (
                Role.CodeRole.ADMINISTRATEUR,
                Role.CodeRole.CHEF_ETABLISSEMENT,
                Role.CodeRole.CHEF_DEPARTEMENT,
                Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
            )
        )
