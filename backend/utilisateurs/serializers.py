"""Serializers DRF du module utilisateurs."""

from rest_framework import serializers

from .models import (
    AttributionRole,
    Enseignant,
    Etudiant,
    JournalAudit,
    PersonnelAdministratif,
    Role,
    Technicien,
    Utilisateur,
    normaliser_email,
)


class RoleSerializer(serializers.ModelSerializer):
    """Représentation d'un rôle fonctionnel."""

    est_global = serializers.BooleanField(read_only=True)

    class Meta:
        model = Role
        fields = ['id', 'code', 'libelle', 'description', 'est_global']


class AttributionRoleSerializer(serializers.ModelSerializer):
    """Représentation d'une attribution de rôle liée à une affectation (ou globale)."""

    role_detail = RoleSerializer(source='role', read_only=True)
    structure_id = serializers.IntegerField(
        source='affectation_structure.structure_id',
        read_only=True,
        allow_null=True,
    )
    structure_nom = serializers.CharField(
        source='affectation_structure.structure.nom',
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = AttributionRole
        fields = [
            'id',
            'utilisateur',
            'affectation_structure',
            'structure_id',
            'structure_nom',
            'role',
            'role_detail',
            'date_attribution',
            'date_fin',
            'statut',
        ]

    def validate(self, attrs):
        instance = AttributionRole(**{
            **(
                {
                    'utilisateur': self.instance.utilisateur,
                    'affectation_structure': self.instance.affectation_structure,
                    'role': self.instance.role,
                    'date_attribution': self.instance.date_attribution,
                    'date_fin': self.instance.date_fin,
                    'statut': self.instance.statut,
                }
                if self.instance
                else {}
            ),
            **attrs,
        })
        instance.clean()
        return attrs


class UtilisateurSerializer(serializers.ModelSerializer):
    """Serializer de lecture et mise à jour du modèle utilisateur."""

    password = serializers.CharField(write_only=True, required=False, min_length=8)
    roles_actifs = serializers.SerializerMethodField()
    affectations_actives = serializers.SerializerMethodField()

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
            'is_superuser',
            'roles_actifs',
            'affectations_actives',
            'date_creation',
            'date_modification',
        ]
        read_only_fields = [
            'id',
            'is_superuser',
            'date_creation',
            'date_modification',
            'roles_actifs',
            'affectations_actives',
        ]

    def validate_email(self, value):
        return normaliser_email(value)

    def get_roles_actifs(self, obj):
        codes = []
        for attribution in obj.get_roles_actifs():
            if attribution.role.code not in codes:
                codes.append(attribution.role.code)
        if obj.is_superuser and Role.CodeRole.ADMINISTRATEUR not in codes:
            codes.insert(0, Role.CodeRole.ADMINISTRATEUR)
        return codes

    def get_affectations_actives(self, obj):
        from .services import get_affectations_actives_qs

        return [
            {
                'id': aff.pk,
                'structure_id': aff.structure_id,
                'structure_nom': aff.structure.nom,
                'structure_type': aff.structure.type_structure.libelle,
                'fonction': aff.fonction,
                'statut': aff.statut,
                'roles': [
                    a.role.code
                    for a in aff.attributions_roles.select_related('role').filter(
                        statut=AttributionRole.StatutAttribution.ACTIF
                    )
                ],
            }
            for aff in get_affectations_actives_qs(obj)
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


class JournalAuditSerializer(serializers.ModelSerializer):
    acteur_email = serializers.CharField(
        source='acteur.email', read_only=True, allow_null=True
    )

    class Meta:
        model = JournalAudit
        fields = [
            'id',
            'acteur',
            'acteur_email',
            'action',
            'cible_type',
            'cible_id',
            'structure_id',
            'details',
            'date_action',
        ]
        read_only_fields = fields


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class RechercheUtilisateurExistantSerializer(serializers.Serializer):
    email = serializers.EmailField()


class CreationCompteAvecAffectationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    nom = serializers.CharField(max_length=150)
    prenom = serializers.CharField(max_length=150)
    telephone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, min_length=8)
    role_code = serializers.ChoiceField(choices=Role.CodeRole.choices)
    structure_id = serializers.IntegerField(required=False, allow_null=True)
    fonction = serializers.CharField(max_length=150, required=False, allow_blank=True)
    date_fin = serializers.DateTimeField(required=False, allow_null=True)
    profil = serializers.DictField(required=False, default=dict)


class RattachementUtilisateurSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role_code = serializers.ChoiceField(choices=Role.CodeRole.choices)
    structure_id = serializers.IntegerField(required=False, allow_null=True)
    fonction = serializers.CharField(max_length=150, required=False, allow_blank=True)
    date_fin = serializers.DateTimeField(required=False, allow_null=True)
    confirmation_nom = serializers.CharField(required=False, allow_blank=True)
    confirmation_prenom = serializers.CharField(required=False, allow_blank=True)
    confirmation_matricule = serializers.CharField(required=False, allow_blank=True)
    profil = serializers.DictField(required=False, default=dict)
