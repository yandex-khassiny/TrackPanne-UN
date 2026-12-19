"""Modèles du module signalements : pannes, affectations, interventions, historiques, acquisitions et notifications."""

import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models, transaction
from django.utils import timezone


TAILLE_MAX_PHOTO_PANNE_MO = 5


def valider_taille_photo_panne(fichier):
    """Vérifie que la photo illustrant une panne ne dépasse pas la taille autorisée."""
    limite_octets = TAILLE_MAX_PHOTO_PANNE_MO * 1024 * 1024
    if fichier.size > limite_octets:
        raise ValidationError(
            f'La photo de la panne ne doit pas dépasser {TAILLE_MAX_PHOTO_PANNE_MO} Mo.'
        )


def generer_reference(prefixe):
    """Génère une référence unique horodatée (ex. PAN-2026-A1B2C3D4)."""
    annee = timezone.now().year
    suffixe = uuid.uuid4().hex[:8].upper()
    return f'{prefixe}-{annee}-{suffixe}'


class Categorie(models.Model):
    """Catégorie de panne administrable dynamiquement."""

    libelle = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    est_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Catégorie de panne'
        verbose_name_plural = 'Catégories de pannes'
        ordering = ['libelle']

    def __str__(self):
        return self.libelle


class Panne(models.Model):
    """Signalement d'une panne concernant un équipement."""

    class PrioritePanne(models.TextChoices):
        BASSE = 'basse', 'Basse'
        MOYENNE = 'moyenne', 'Moyenne'
        HAUTE = 'haute', 'Haute'
        CRITIQUE = 'critique', 'Critique'

    class StatutPanne(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        AFFECTEE = 'affectee', 'Affectée'
        EN_COURS = 'en_cours', 'En cours de résolution'
        EN_ARRET = 'en_arret', 'Mise en arrêt'
        REFUSEE = 'refusee', 'Refusée'
        RESOLUE = 'resolue', 'Résolue'
        CLOTUREE = 'cloturee', 'Clôturée'

    reference = models.CharField(max_length=32, unique=True, editable=False)
    declarant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pannes_declarees',
    )
    equipement = models.ForeignKey(
        'structure.Equipement',
        on_delete=models.PROTECT,
        related_name='pannes',
    )
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name='pannes',
    )
    description = models.TextField()
    photo = models.ImageField(
        upload_to='pannes/',
        null=True,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
            ),
            valider_taille_photo_panne,
        ],
    )
    priorite = models.CharField(
        max_length=20,
        choices=PrioritePanne.choices,
        default=PrioritePanne.MOYENNE,
    )
    statut = models.CharField(
        max_length=20,
        choices=StatutPanne.choices,
        default=StatutPanne.EN_ATTENTE,
    )
    date_signalement = models.DateTimeField(auto_now_add=True)
    date_cloture = models.DateTimeField(null=True, blank=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Panne'
        verbose_name_plural = 'Pannes'
        ordering = ['-date_signalement']
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['priorite']),
            models.Index(fields=['declarant', 'statut']),
            models.Index(fields=['equipement', 'statut']),
            models.Index(fields=['date_signalement']),
        ]

    def __str__(self):
        return f'{self.reference} - {self.equipement.designation} ({self.get_statut_display()})'

    def save(self, *args, **kwargs):
        """Génère automatiquement la référence unique à la création."""
        if not self.reference:
            self.reference = generer_reference('PAN')
        super().save(*args, **kwargs)

    @property
    def structure(self):
        """Retourne la structure propriétaire du local de l'équipement."""
        return self.equipement.local.structure

    def peut_etre_modifiee_ou_supprimee(self):
        """Autorise la modification/suppression uniquement tant que le signalement est en attente."""
        return self.statut == self.StatutPanne.EN_ATTENTE

    def changer_statut(self, nouveau_statut, auteur, commentaire=''):
        """Met à jour le statut de manière atomique en conservant l'historique."""
        if nouveau_statut not in self.StatutPanne.values:
            raise ValidationError(f'Statut invalide : {nouveau_statut}.')
        ancien_statut = self.statut
        with transaction.atomic():
            self.statut = nouveau_statut
            champs_maj = ['statut', 'date_modification']
            if nouveau_statut in {
                self.StatutPanne.RESOLUE,
                self.StatutPanne.CLOTUREE,
                self.StatutPanne.REFUSEE,
            }:
                self.date_cloture = timezone.now()
                champs_maj.append('date_cloture')
            elif self.date_cloture is not None:
                self.date_cloture = None
                champs_maj.append('date_cloture')
            self.save(update_fields=champs_maj)
            historique = HistoriqueStatut.objects.create(
                panne=self,
                auteur=auteur,
                ancien_statut=ancien_statut,
                nouveau_statut=nouveau_statut,
                commentaire=commentaire,
            )
        return historique


class Affectation(models.Model):
    """Affectation historisée d'une panne à un technicien."""

    class StatutAffectation(models.TextChoices):
        ACTIVE = 'active', 'Active'
        TERMINEE = 'terminee', 'Terminée'
        ANNULEE = 'annulee', 'Annulée'

    panne = models.ForeignKey(
        Panne,
        on_delete=models.PROTECT,
        related_name='affectations',
    )
    technicien = models.ForeignKey(
        'utilisateurs.Technicien',
        on_delete=models.PROTECT,
        related_name='affectations',
    )
    affecte_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='affectations_effectuees',
    )
    date_affectation = models.DateTimeField(default=timezone.now)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutAffectation.choices,
        default=StatutAffectation.ACTIVE,
    )
    commentaire = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Affectation'
        verbose_name_plural = 'Affectations'
        ordering = ['-date_affectation']
        indexes = [
            models.Index(fields=['panne', 'statut']),
            models.Index(fields=['technicien', 'statut']),
        ]

    def __str__(self):
        return f'{self.panne.reference} -> {self.technicien} ({self.statut})'

    def clean(self):
        """Vérifie la cohérence des dates et les compétences du technicien."""
        if self.date_fin and self.date_affectation and self.date_fin < self.date_affectation:
            raise ValidationError(
                "La date de fin ne peut pas être antérieure à la date d'affectation."
            )
        if self.technicien_id and self.panne_id:
            if not self.technicien.peut_traiter_categorie(self.panne.categorie):
                raise ValidationError(
                    "Ce technicien ne dispose pas de la compétence requise pour cette catégorie de panne."
                )


class Intervention(models.Model):
    """Intervention technique rattachée à une affectation."""

    class StatutIntervention(models.TextChoices):
        PLANIFIEE = 'planifiee', 'Planifiée'
        EN_COURS = 'en_cours', 'En cours'
        EN_ARRET = 'en_arret', 'En arrêt'
        TERMINEE = 'terminee', 'Terminée'
        ECHEC = 'echec', 'Échec'

    affectation = models.ForeignKey(
        Affectation,
        on_delete=models.PROTECT,
        related_name='interventions',
    )
    date_debut = models.DateTimeField(default=timezone.now)
    date_fin = models.DateTimeField(null=True, blank=True)
    description_travaux = models.TextField()
    compte_rendu = models.TextField(blank=True)
    resultat = models.TextField(blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutIntervention.choices,
        default=StatutIntervention.EN_COURS,
    )

    class Meta:
        verbose_name = 'Intervention'
        verbose_name_plural = 'Interventions'
        ordering = ['-date_debut']
        indexes = [
            models.Index(fields=['affectation', 'statut']),
        ]

    def __str__(self):
        return f'Intervention #{self.pk} - {self.affectation.panne.reference}'

    def clean(self):
        """Valide la cohérence chronologique de l'intervention."""
        if self.date_fin and self.date_debut and self.date_fin < self.date_debut:
            raise ValidationError(
                'La date de fin ne peut pas être antérieure à la date de début.'
            )


class HistoriqueStatut(models.Model):
    """Historique immuable des transitions de statut d'une panne."""

    panne = models.ForeignKey(
        Panne,
        on_delete=models.PROTECT,
        related_name='historique_statuts',
    )
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='changements_statuts',
    )
    ancien_statut = models.CharField(
        max_length=20,
        choices=Panne.StatutPanne.choices,
        blank=True,
    )
    nouveau_statut = models.CharField(
        max_length=20,
        choices=Panne.StatutPanne.choices,
    )
    date_changement = models.DateTimeField(auto_now_add=True)
    commentaire = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Historique de statut'
        verbose_name_plural = 'Historiques de statuts'
        ordering = ['-date_changement']
        indexes = [
            models.Index(fields=['panne', 'date_changement']),
        ]

    def __str__(self):
        return (
            f'{self.panne.reference} : '
            f'{self.ancien_statut or "creation"} -> {self.nouveau_statut}'
        )


class Notification(models.Model):
    """Notification interne et suivi d'envoi par e-mail."""

    class TypeEvenement(models.TextChoices):
        SIGNALEMENT = 'signalement', 'Nouveau signalement'
        AFFECTATION = 'affectation', 'Affectation'
        CHANGEMENT_STATUT = 'changement_statut', 'Changement de statut'
        INTERVENTION = 'intervention', 'Intervention'
        RESOLUTION = 'resolution', 'Résolution'
        REFUS = 'refus', 'Refus de prise en charge'
        ARRET = 'arret', 'Mise en arrêt'
        ACQUISITION = 'acquisition', "Demande d'acquisition"
        SYSTEME = 'systeme', 'Système'

    class StatutEnvoi(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        ENVOYEE = 'envoyee', 'Envoyée'
        ECHEC = 'echec', 'Échec'

    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    panne = models.ForeignKey(
        Panne,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    historique_statut = models.ForeignKey(
        HistoriqueStatut,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
    )
    titre = models.CharField(max_length=200)
    message = models.TextField()
    type_evenement = models.CharField(
        max_length=30,
        choices=TypeEvenement.choices,
        default=TypeEvenement.SYSTEME,
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    statut_lecture = models.BooleanField(default=False)
    date_lecture = models.DateTimeField(null=True, blank=True)
    statut_envoi = models.CharField(
        max_length=20,
        choices=StatutEnvoi.choices,
        default=StatutEnvoi.EN_ATTENTE,
    )

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['destinataire', 'statut_lecture']),
            models.Index(fields=['statut_envoi']),
        ]

    def __str__(self):
        return f'{self.titre} -> {self.destinataire.email}'

    def marquer_comme_lue(self):
        """Marque la notification comme lue avec horodatage."""
        if not self.statut_lecture:
            self.statut_lecture = True
            self.date_lecture = timezone.now()
            self.save(update_fields=['statut_lecture', 'date_lecture'])


class DemandeAcquisition(models.Model):
    """Demande d'acquisition de matériel soumise par un responsable."""

    class StatutDemande(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        ACCEPTEE = 'acceptee', 'Acceptée'
        REFUSEE = 'refusee', 'Refusée'

    reference = models.CharField(max_length=32, unique=True, editable=False)
    soumis_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='demandes_acquisition_soumises',
    )
    decide_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='demandes_acquisition_traitees',
    )
    panne = models.ForeignKey(
        Panne,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='demandes_acquisition',
    )
    description = models.TextField()
    motif = models.TextField()
    date_soumission = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutDemande.choices,
        default=StatutDemande.EN_ATTENTE,
    )
    reponse = models.TextField(blank=True)
    date_decision = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Demande d'acquisition"
        verbose_name_plural = "Demandes d'acquisition"
        ordering = ['-date_soumission']
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['soumis_par', 'statut']),
        ]

    def __str__(self):
        return f'{self.reference} ({self.get_statut_display()})'

    def save(self, *args, **kwargs):
        """Génère automatiquement la référence unique à la création."""
        if not self.reference:
            self.reference = generer_reference('ACQ')
        super().save(*args, **kwargs)


class LigneDemandeAcquisition(models.Model):
    """Ligne d'article et quantité rattachée à une demande d'acquisition."""

    demande = models.ForeignKey(
        DemandeAcquisition,
        on_delete=models.CASCADE,
        related_name='lignes',
    )
    designation = models.CharField(max_length=200)
    specification = models.TextField(blank=True)
    quantite = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    unite = models.CharField(max_length=50, blank=True, default='unité')

    class Meta:
        verbose_name = "Ligne de demande d'acquisition"
        verbose_name_plural = "Lignes de demandes d'acquisition"
        ordering = ['pk']

    def __str__(self):
        return f'{self.designation} x {self.quantite} {self.unite}'.strip()
