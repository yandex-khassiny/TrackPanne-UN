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
    type_structure_libelle = serializers.CharField(
        source='type_structure.libelle', read_only=True
    )

    class Meta:
        model = Structure
        fields = [
            'id',
            'nom',
            'type_structure',
            'type_structure_libelle',
            'parent',
            'description',
            'statut',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'type_structure_libelle', 'date_creation', 'date_modification']


class AffectationStructureSerializer(serializers.ModelSerializer):
    utilisateur_email = serializers.CharField(source='utilisateur.email', read_only=True)
    utilisateur_nom = serializers.SerializerMethodField()
    structure_nom = serializers.CharField(source='structure.nom', read_only=True)
    roles_associes = serializers.SerializerMethodField()

    class Meta:
        model = AffectationStructure
        fields = [
            'id',
            'utilisateur',
            'utilisateur_email',
            'utilisateur_nom',
            'structure',
            'structure_nom',
            'fonction',
            'date_debut',
            'date_fin',
            'statut',
            'cree_par',
            'cloture_par',
            'motif_retrait',
            'roles_associes',
        ]
        read_only_fields = [
            'id',
            'utilisateur_email',
            'utilisateur_nom',
            'structure_nom',
            'cree_par',
            'cloture_par',
            'roles_associes',
        ]

    def get_utilisateur_nom(self, obj):
        return f'{obj.utilisateur.prenom} {obj.utilisateur.nom}'.strip()

    def get_roles_associes(self, obj):
        return [
            {
                'id': attr.pk,
                'code': attr.role.code,
                'libelle': attr.role.libelle,
                'statut': attr.statut,
            }
            for attr in obj.attributions_roles.select_related('role').all()
        ]


class ClotureAffectationSerializer(serializers.Serializer):
    motif_retrait = serializers.CharField(required=False, allow_blank=True, default='')
    date_fin = serializers.DateTimeField(required=False, allow_null=True)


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
