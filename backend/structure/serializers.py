"""Serializers DRF du module structure."""

from rest_framework import serializers

from .models import (
    AffectationStructure,
    Equipement,
    Laboratoire,
    Local,
    Salle,
    Structure,
    TypeStructure,
)


class TypeStructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = TypeStructure
        fields = ['id', 'libelle', 'description']


class StructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Structure
        fields = [
            'id',
            'nom',
            'type_structure',
            'parent',
            'description',
            'statut',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']


class AffectationStructureSerializer(serializers.ModelSerializer):
    class Meta:
        model = AffectationStructure
        fields = [
            'id',
            'utilisateur',
            'structure',
            'fonction',
            'date_debut',
            'date_fin',
            'statut',
        ]


class LocalSerializer(serializers.ModelSerializer):
    type_local = serializers.CharField(read_only=True)

    class Meta:
        model = Local
        fields = [
            'id',
            'nom',
            'structure',
            'localisation',
            'adresse',
            'latitude',
            'longitude',
            'batiment',
            'etage',
            'description',
            'statut',
            'type_local',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'type_local', 'date_creation', 'date_modification']


class SalleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Salle
        fields = [
            'id',
            'nom',
            'structure',
            'localisation',
            'adresse',
            'latitude',
            'longitude',
            'batiment',
            'etage',
            'description',
            'statut',
            'type_salle',
            'capacite',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']


class LaboratoireSerializer(serializers.ModelSerializer):
    class Meta:
        model = Laboratoire
        fields = [
            'id',
            'nom',
            'structure',
            'localisation',
            'adresse',
            'latitude',
            'longitude',
            'batiment',
            'etage',
            'description',
            'statut',
            'domaine',
            'capacite',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']


class EquipementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipement
        fields = [
            'id',
            'code_inventaire',
            'designation',
            'marque',
            'modele',
            'date_acquisition',
            'etat',
            'local',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']
