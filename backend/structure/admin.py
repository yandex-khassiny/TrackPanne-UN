"""Configuration de l'administration Django pour le module structure."""

from django.contrib import admin

from .models import (
    AffectationStructure,
    Equipement,
    Laboratoire,
    Local,
    Salle,
    Structure,
    TypeStructure,
)


@admin.register(TypeStructure)
class TypeStructureAdmin(admin.ModelAdmin):
    list_display = ('libelle', 'description')
    search_fields = ('libelle',)


@admin.register(Structure)
class StructureAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type_structure', 'parent', 'statut')
    list_filter = ('statut', 'type_structure')
    search_fields = ('nom', 'description')


@admin.register(AffectationStructure)
class AffectationStructureAdmin(admin.ModelAdmin):
    list_display = (
        'utilisateur',
        'structure',
        'fonction',
        'statut',
        'date_debut',
        'date_fin',
        'cree_par',
        'cloture_par',
    )
    list_filter = ('statut', 'structure')
    search_fields = ('utilisateur__email', 'utilisateur__nom', 'fonction', 'structure__nom')


@admin.register(Local)
class LocalAdmin(admin.ModelAdmin):
    list_display = ('nom', 'structure', 'batiment', 'etage', 'statut')
    list_filter = ('statut', 'structure', 'batiment')
    search_fields = ('nom', 'batiment', 'localisation', 'adresse')


@admin.register(Salle)
class SalleAdmin(admin.ModelAdmin):
    list_display = ('nom', 'structure', 'type_salle', 'capacite', 'batiment', 'etage', 'statut')
    list_filter = ('type_salle', 'statut', 'structure')
    search_fields = ('nom', 'batiment')


@admin.register(Laboratoire)
class LaboratoireAdmin(admin.ModelAdmin):
    list_display = ('nom', 'structure', 'domaine', 'capacite', 'batiment', 'etage', 'statut')
    list_filter = ('statut', 'structure')
    search_fields = ('nom', 'domaine', 'batiment')


@admin.register(Equipement)
class EquipementAdmin(admin.ModelAdmin):
    list_display = ('code_inventaire', 'designation', 'local', 'marque', 'modele', 'etat')
    list_filter = ('etat', 'local__structure')
    search_fields = ('code_inventaire', 'designation', 'marque', 'modele')
