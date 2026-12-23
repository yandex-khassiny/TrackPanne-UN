"""Configuration de l'administration Django pour le module utilisateurs."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    AttributionRole,
    Enseignant,
    Etudiant,
    JournalAudit,
    PersonnelAdministratif,
    Role,
    Technicien,
    Utilisateur,
)


@admin.register(Utilisateur)
class UtilisateurAdmin(BaseUserAdmin):
    """Interface d'administration du modèle utilisateur personnalisé."""

    ordering = ('nom', 'prenom')
    list_display = ('email', 'nom', 'prenom', 'statut', 'is_active', 'is_staff')
    list_filter = ('statut', 'is_active', 'is_staff')
    search_fields = ('email', 'nom', 'prenom', 'telephone')
    fieldsets = (
        ('Identifiants', {'fields': ('email', 'password')}),
        ('Informations personnelles', {'fields': ('nom', 'prenom', 'telephone', 'photo_profil')}),
        ('Statut et permissions', {'fields': ('statut', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('last_login', 'date_creation', 'date_modification')}),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'nom', 'prenom', 'telephone', 'password1', 'password2', 'statut'),
            },
        ),
    )
    readonly_fields = ('last_login', 'date_creation', 'date_modification')


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'utilisateur', 'niveau')
    search_fields = ('matricule', 'utilisateur__nom', 'utilisateur__prenom', 'utilisateur__email')


@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'utilisateur', 'grade')
    search_fields = ('matricule', 'utilisateur__nom', 'utilisateur__prenom', 'utilisateur__email')


@admin.register(PersonnelAdministratif)
class PersonnelAdministratifAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'utilisateur', 'poste')
    search_fields = ('matricule', 'utilisateur__nom', 'utilisateur__prenom', 'poste')


@admin.register(Technicien)
class TechnicienAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'specialite', 'disponibilite')
    list_filter = ('disponibilite', 'categories_competences')
    search_fields = ('utilisateur__nom', 'utilisateur__prenom', 'specialite')
    filter_horizontal = ('categories_competences',)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('code', 'libelle', 'est_global')
    search_fields = ('code', 'libelle')


@admin.register(AttributionRole)
class AttributionRoleAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'role', 'affectation_structure', 'statut', 'date_attribution', 'date_fin')
    list_filter = ('statut', 'role')
    search_fields = ('utilisateur__email', 'utilisateur__nom', 'role__libelle')


@admin.register(JournalAudit)
class JournalAuditAdmin(admin.ModelAdmin):
    list_display = ('date_action', 'acteur', 'action', 'cible_type', 'cible_id', 'structure_id')
    list_filter = ('action', 'cible_type')
    search_fields = ('action', 'cible_id', 'acteur__email')
    readonly_fields = ('date_action', 'acteur', 'action', 'cible_type', 'cible_id', 'structure_id', 'details')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
