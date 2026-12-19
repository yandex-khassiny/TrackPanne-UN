"""Configuration de l'administration Django pour le module signalements."""

from django.contrib import admin

from .models import (
    Affectation,
    Categorie,
    DemandeAcquisition,
    HistoriqueStatut,
    Intervention,
    LigneDemandeAcquisition,
    Notification,
    Panne,
)


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('libelle', 'est_active')
    list_filter = ('est_active',)
    search_fields = ('libelle', 'description')


@admin.register(Panne)
class PanneAdmin(admin.ModelAdmin):
    list_display = ('reference', 'equipement', 'categorie', 'declarant', 'priorite', 'statut', 'date_signalement')
    list_filter = ('statut', 'priorite', 'categorie')
    search_fields = ('reference', 'description', 'equipement__code_inventaire', 'declarant__email')
    readonly_fields = ('reference', 'date_signalement', 'date_modification')


@admin.register(Affectation)
class AffectationAdmin(admin.ModelAdmin):
    list_display = ('panne', 'technicien', 'affecte_par', 'statut', 'date_affectation', 'date_fin')
    list_filter = ('statut',)
    search_fields = ('panne__reference', 'technicien__utilisateur__nom')


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ('affectation', 'statut', 'date_debut', 'date_fin')
    list_filter = ('statut',)
    search_fields = ('affectation__panne__reference', 'description_travaux')


@admin.register(HistoriqueStatut)
class HistoriqueStatutAdmin(admin.ModelAdmin):
    list_display = ('panne', 'ancien_statut', 'nouveau_statut', 'auteur', 'date_changement')
    list_filter = ('nouveau_statut',)
    search_fields = ('panne__reference', 'auteur__email')
    readonly_fields = ('panne', 'auteur', 'ancien_statut', 'nouveau_statut', 'date_changement', 'commentaire')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('titre', 'destinataire', 'type_evenement', 'statut_lecture', 'statut_envoi', 'date_creation')
    list_filter = ('type_evenement', 'statut_lecture', 'statut_envoi')
    search_fields = ('titre', 'message', 'destinataire__email')


class LigneDemandeAcquisitionInline(admin.TabularInline):
    model = LigneDemandeAcquisition
    extra = 1


@admin.register(DemandeAcquisition)
class DemandeAcquisitionAdmin(admin.ModelAdmin):
    list_display = ('reference', 'soumis_par', 'panne', 'statut', 'date_soumission', 'date_decision')
    list_filter = ('statut',)
    search_fields = ('reference', 'description', 'motif', 'soumis_par__email')
    readonly_fields = ('reference', 'date_soumission')
    inlines = [LigneDemandeAcquisitionInline]
