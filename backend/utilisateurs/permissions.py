"""Permissions DRF basées sur le statut du compte, les rôles actifs et le contexte."""

from rest_framework.permissions import BasePermission

from .models import Role, Utilisateur


class EstCompteActif(BasePermission):
    """Autorise uniquement les utilisateurs authentifiés dont le compte est actif."""

    message = 'Votre compte est inactif, bloqué ou restreint.'

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and user.is_active
            and user.statut == Utilisateur.StatutCompte.ACTIF
        )


def creer_permission_roles(*codes_roles):
    """Fabrique une classe de permission vérifiant qu'un utilisateur possède l'un des rôles valides."""

    class PermissionParRole(EstCompteActif):
        def has_permission(self, request, view):
            if not super().has_permission(request, view):
                return False
            if request.user.is_superuser:
                return True
            return any(request.user.has_role(code) for code in codes_roles)

    return PermissionParRole


EstAdministrateur = creer_permission_roles(Role.CodeRole.ADMINISTRATEUR)
EstResponsable = creer_permission_roles(
    Role.CodeRole.ADMINISTRATEUR,
    Role.CodeRole.CHEF_ETABLISSEMENT,
    Role.CodeRole.CHEF_DEPARTEMENT,
    Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF,
)
EstTechnicien = creer_permission_roles(Role.CodeRole.TECHNICIEN)
