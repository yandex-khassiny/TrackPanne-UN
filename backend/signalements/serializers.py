"""Serializers DRF du module signalements."""

from rest_framework import serializers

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


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categorie
        fields = ['id', 'libelle', 'description', 'est_active']


class PanneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Panne
        fields = [
            'id',
            'reference',
            'declarant',
            'equipement',
            'categorie',
            'description',
            'photo',
            'priorite',
            'statut',
            'date_signalement',
            'date_cloture',
            'date_modification',
        ]
        read_only_fields = [
            'id',
            'reference',
            'declarant',
            'statut',
            'date_signalement',
            'date_cloture',
            'date_modification',
        ]


class AffectationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Affectation
        fields = [
            'id',
            'panne',
            'technicien',
            'affecte_par',
            'date_affectation',
            'date_fin',
            'statut',
            'commentaire',
        ]
        read_only_fields = ['id', 'affecte_par']

    def validate(self, attrs):
        panne = attrs.get('panne') or getattr(self.instance, 'panne', None)
        technicien = attrs.get('technicien') or getattr(self.instance, 'technicien', None)
        if panne and technicien and not technicien.peut_traiter_categorie(panne.categorie):
            raise serializers.ValidationError(
                'Ce technicien ne dispose pas des compétences requises pour cette catégorie.'
            )
        return attrs


class InterventionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Intervention
        fields = [
            'id',
            'affectation',
            'date_debut',
            'date_fin',
            'description_travaux',
            'compte_rendu',
            'resultat',
            'statut',
        ]


class HistoriqueStatutSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoriqueStatut
        fields = [
            'id',
            'panne',
            'auteur',
            'ancien_statut',
            'nouveau_statut',
            'date_changement',
            'commentaire',
        ]
        read_only_fields = fields


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'id',
            'destinataire',
            'panne',
            'historique_statut',
            'titre',
            'message',
            'type_evenement',
            'date_creation',
            'statut_lecture',
            'date_lecture',
            'statut_envoi',
        ]
        read_only_fields = [
            'id',
            'destinataire',
            'panne',
            'historique_statut',
            'titre',
            'message',
            'type_evenement',
            'date_creation',
            'statut_envoi',
        ]


class LigneDemandeAcquisitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LigneDemandeAcquisition
        fields = ['id', 'designation', 'specification', 'quantite', 'unite']


class DemandeAcquisitionSerializer(serializers.ModelSerializer):
    lignes = LigneDemandeAcquisitionSerializer(many=True, required=False)

    class Meta:
        model = DemandeAcquisition
        fields = [
            'id',
            'reference',
            'soumis_par',
            'decide_par',
            'panne',
            'description',
            'motif',
            'date_soumission',
            'statut',
            'reponse',
            'date_decision',
            'lignes',
        ]
        read_only_fields = [
            'id',
            'reference',
            'soumis_par',
            'decide_par',
            'date_soumission',
            'date_decision',
        ]

    def create(self, validated_data):
        lignes_data = validated_data.pop('lignes', [])
        demande = DemandeAcquisition.objects.create(**validated_data)
        for ligne in lignes_data:
            LigneDemandeAcquisition.objects.create(demande=demande, **ligne)
        return demande
