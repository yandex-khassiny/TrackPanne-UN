"""Serializers DRF du module utilisateurs."""

from rest_framework import serializers

from .models import (
    AttributionRole,
    Enseignant,
    Etudiant,
    PersonnelAdministratif,
    Role,
    Technicien,
    Utilisateur,
)


class RoleSerializer(serializers.ModelSerializer):
    """Représentation d'un rôle fonctionnel."""

    class Meta:
        model = Role
        fields = ['id', 'code', 'libelle', 'description']


class AttributionRoleSerializer(serializers.ModelSerializer):
    """Représentation d'une attribution de rôle à un utilisateur."""

    role_detail = RoleSerializer(source='role', read_only=True)

    class Meta:
        model = AttributionRole
        fields = [
            'id',
            'utilisateur',
            'role',
            'role_detail',
            'date_attribution',
            'date_fin',
            'statut',
        ]


class UtilisateurSerializer(serializers.ModelSerializer):
    """Serializer de lecture et mise à jour du modèle utilisateur."""

    password = serializers.CharField(write_only=True, required=False, min_length=8)
    roles_actifs = serializers.SerializerMethodField()

    class Meta:
        model = Utilisateur
        fields = [
            'id',
            'nom',
            'prenom',
            'email',
            'telephone',
            'statut',
            'photo_profil',
            'password',
            'is_active',
            'roles_actifs',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification', 'roles_actifs']

    def get_roles_actifs(self, obj):
        return [
            attribution.role.code
            for attribution in obj.get_roles_actifs()
        ]

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        return Utilisateur.objects.create_user(password=password, **validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class EtudiantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Etudiant
        fields = ['id', 'utilisateur', 'matricule', 'niveau']


class EnseignantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enseignant
        fields = ['id', 'utilisateur', 'matricule', 'grade']


class PersonnelAdministratifSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonnelAdministratif
        fields = ['id', 'utilisateur', 'matricule', 'poste']


class TechnicienSerializer(serializers.ModelSerializer):
    class Meta:
        model = Technicien
        fields = [
            'id',
            'utilisateur',
            'specialite',
            'competences',
            'categories_competences',
            'disponibilite',
        ]
