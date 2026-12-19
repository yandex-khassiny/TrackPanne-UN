"""Vues API DRF de base pour le module signalements."""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from structure.permissions import LectureAuthentifieeEcritureResponsable
from utilisateurs.permissions import EstCompteActif, EstResponsable

from .models import (
    Affectation,
    Categorie,
    DemandeAcquisition,
    HistoriqueStatut,
    Intervention,
    Notification,
    Panne,
)
from .permissions import PeutGererDemandeAcquisition, filtrer_pannes_pour_utilisateur
from .serializers import (
    AffectationSerializer,
    CategorieSerializer,
    DemandeAcquisitionSerializer,
    HistoriqueStatutSerializer,
    InterventionSerializer,
    NotificationSerializer,
    PanneSerializer,
)


class CategorieViewSet(viewsets.ModelViewSet):
    queryset = Categorie.objects.all()
    serializer_class = CategorieSerializer
    permission_classes = [LectureAuthentifieeEcritureResponsable]


class PanneViewSet(viewsets.ModelViewSet):
    queryset = Panne.objects.select_related(
        'declarant',
        'equipement',
        'equipement__local',
        'equipement__local__structure',
        'categorie',
    )
    serializer_class = PanneSerializer
    permission_classes = [EstCompteActif]

    def get_queryset(self):
        return filtrer_pannes_pour_utilisateur(super().get_queryset(), self.request.user)

    def perform_create(self, serializer):
        panne = serializer.save(declarant=self.request.user)
        HistoriqueStatut.objects.create(
            panne=panne,
            auteur=self.request.user,
            ancien_statut='',
            nouveau_statut=panne.statut,
            commentaire='Création du signalement.',
        )

    def perform_update(self, serializer):
        panne = self.get_object()
        if not panne.peut_etre_modifiee_ou_supprimee():
            raise PermissionDenied(
                "Un signalement ne peut être modifié que lorsqu'il est en attente."
            )
        serializer.save()

    def perform_destroy(self, instance):
        if not instance.peut_etre_modifiee_ou_supprimee():
            raise PermissionDenied(
                "Un signalement ne peut être supprimé que lorsqu'il est en attente."
            )
        super().perform_destroy(instance)


class AffectationViewSet(viewsets.ModelViewSet):
    queryset = Affectation.objects.select_related('panne', 'technicien', 'affecte_par')
    serializer_class = AffectationSerializer
    permission_classes = [EstResponsable]

    def perform_create(self, serializer):
        affectation = serializer.save(affecte_par=self.request.user)
        affectation.panne.changer_statut(
            Panne.StatutPanne.AFFECTEE,
            auteur=self.request.user,
            commentaire=f'Affectée au technicien #{affectation.technicien_id}.',
        )


class InterventionViewSet(viewsets.ModelViewSet):
    queryset = Intervention.objects.select_related('affectation', 'affectation__panne')
    serializer_class = InterventionSerializer
    permission_classes = [EstCompteActif]

    def get_queryset(self):
        pannes_visibles = filtrer_pannes_pour_utilisateur(
            Panne.objects.all(), self.request.user
        )
        return super().get_queryset().filter(affectation__panne__in=pannes_visibles)


class HistoriqueStatutViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = HistoriqueStatut.objects.select_related('panne', 'auteur')
    serializer_class = HistoriqueStatutSerializer
    permission_classes = [EstCompteActif]

    def get_queryset(self):
        pannes_visibles = filtrer_pannes_pour_utilisateur(
            Panne.objects.all(), self.request.user
        )
        return super().get_queryset().filter(panne__in=pannes_visibles)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Notification.objects.select_related('panne', 'historique_statut')
    serializer_class = NotificationSerializer
    permission_classes = [EstCompteActif]

    def get_queryset(self):
        return super().get_queryset().filter(destinataire=self.request.user)

    @action(detail=True, methods=['post'])
    def marquer_lue(self, request, pk=None):
        notification = self.get_object()
        notification.marquer_comme_lue()
        return Response(self.get_serializer(notification).data)


class DemandeAcquisitionViewSet(viewsets.ModelViewSet):
    queryset = DemandeAcquisition.objects.select_related(
        'soumis_par', 'decide_par', 'panne'
    ).prefetch_related('lignes')
    serializer_class = DemandeAcquisitionSerializer
    permission_classes = [PeutGererDemandeAcquisition]

    def perform_create(self, serializer):
        serializer.save(soumis_par=self.request.user)
