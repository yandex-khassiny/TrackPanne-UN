"""Modèles du module structure : entités organisationnelles, locaux et équipements."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone


class TypeStructure(models.Model):
    """Catégorie de structure (établissement, département, service administratif…)."""

    libelle = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Type de structure'
        verbose_name_plural = 'Types de structures'
        ordering = ['libelle']

    def __str__(self):
        return self.libelle


class Structure(models.Model):
    """Entité organisationnelle de l'université avec hiérarchie parent/enfant."""

    class StatutStructure(models.TextChoices):
        ACTIVE = 'active', 'Active'
        ARCHIVEE = 'archivee', 'Archivée'

    nom = models.CharField(max_length=200)
    type_structure = models.ForeignKey(
        TypeStructure,
        on_delete=models.PROTECT,
        related_name='structures',
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='sous_structures',
    )
    description = models.TextField(blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutStructure.choices,
        default=StatutStructure.ACTIVE,
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Structure'
        verbose_name_plural = 'Structures'
        ordering = ['nom']
        constraints = [
            models.UniqueConstraint(
                fields=['nom', 'parent'],
                name='unique_nom_structure_par_parent',
            ),
        ]
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['type_structure', 'statut']),
        ]

    def __str__(self):
        return f'{self.nom} ({self.type_structure.libelle})'

    def clean(self):
        """Empêche les auto-références et cycles dans la hiérarchie."""
        if self.parent_id and self.pk:
            if self.parent_id == self.pk:
                raise ValidationError('Une structure ne peut pas être son propre parent.')
            ancetre = self.parent
            while ancetre is not None:
                if ancetre.pk == self.pk:
                    raise ValidationError(
                        'La hiérarchie des structures ne peut pas contenir de cycle.'
                    )
                ancetre = ancetre.parent

    def get_descendants_ids(self, inclure_soi=True):
        """Retourne les identifiants de la structure et de toutes ses sous-structures."""
        ids = {self.pk} if inclure_soi else set()
        a_explorer = [self.pk]
        while a_explorer:
            enfants = list(
                Structure.objects.filter(parent_id__in=a_explorer).values_list('pk', flat=True)
            )
            nouveaux = [enfant_id for enfant_id in enfants if enfant_id not in ids]
            ids.update(nouveaux)
            a_explorer = nouveaux
        return ids


class AffectationStructure(models.Model):
    """Association historisée et indépendante entre un utilisateur et une structure."""

    class StatutAffectation(models.TextChoices):
        ACTIVE = 'active', 'Active'
        TERMINEE = 'terminee', 'Terminée'
        SUSPENDUE = 'suspendue', 'Suspendue'

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='affectations_structures',
    )
    structure = models.ForeignKey(
        Structure,
        on_delete=models.PROTECT,
        related_name='affectations_utilisateurs',
    )
    fonction = models.CharField(max_length=150)
    date_debut = models.DateTimeField(default=timezone.now)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutAffectation.choices,
        default=StatutAffectation.ACTIVE,
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='affectations_creees',
    )
    cloture_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='affectations_cloturees',
    )
    motif_retrait = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Affectation à une structure'
        verbose_name_plural = 'Affectations aux structures'
        ordering = ['-date_debut']
        constraints = [
            models.UniqueConstraint(
                fields=['utilisateur', 'structure', 'fonction'],
                condition=Q(statut='active'),
                name='unique_affectation_active_identique',
            ),
        ]
        indexes = [
            models.Index(fields=['utilisateur', 'statut']),
            models.Index(fields=['structure', 'statut']),
        ]

    def __str__(self):
        return f'{self.utilisateur.email} - {self.fonction} ({self.structure.nom})'

    def est_valide(self):
        """Indique si l'affectation est active et non expirée."""
        if self.statut != self.StatutAffectation.ACTIVE:
            return False
        if self.date_fin and self.date_fin <= timezone.now():
            return False
        return True

    def clean(self):
        """Valide la cohérence chronologique de l'affectation."""
        if self.date_fin and self.date_debut and self.date_fin < self.date_debut:
            raise ValidationError(
                'La date de fin ne peut pas être antérieure à la date de début.'
            )

    def cloturer(self, auteur, motif='', date_fin=None):
        """Clôture logiquement cette affectation et révoque ses rôles sans toucher au compte."""
        from utilisateurs.models import AttributionRole, JournalAudit

        date_cloture = date_fin or timezone.now()
        with transaction.atomic():
            self.statut = self.StatutAffectation.TERMINEE
            self.date_fin = date_cloture
            self.cloture_par = auteur
            self.motif_retrait = motif
            self.save(
                update_fields=['statut', 'date_fin', 'cloture_par', 'motif_retrait']
            )
            nb_roles_revoques = self.attributions_roles.filter(
                statut=AttributionRole.StatutAttribution.ACTIF
            ).update(
                statut=AttributionRole.StatutAttribution.REVOQUE,
                date_fin=date_cloture,
            )
            JournalAudit.objects.create(
                acteur=auteur,
                action='cloture_affectation',
                cible_type='AffectationStructure',
                cible_id=str(self.pk),
                structure_id=self.structure_id,
                details={
                    'utilisateur_id': self.utilisateur_id,
                    'fonction': self.fonction,
                    'motif_retrait': motif,
                    'roles_revoques': nb_roles_revoques,
                },
            )
        return nb_roles_revoques


class Local(models.Model):
    """Local universitaire rattaché à une structure (classe mère de Salle et Laboratoire)."""

    class StatutLocal(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        HORS_SERVICE = 'hors_service', 'Hors service'
        ARCHIVE = 'archive', 'Archivé'

    nom = models.CharField(max_length=150)
    structure = models.ForeignKey(
        Structure,
        on_delete=models.PROTECT,
        related_name='locaux',
    )
    localisation = models.CharField(max_length=255, blank=True)
    adresse = models.CharField(max_length=255, blank=True)
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
    )
    batiment = models.CharField(max_length=100, blank=True)
    etage = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutLocal.choices,
        default=StatutLocal.ACTIF,
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Local'
        verbose_name_plural = 'Locaux'
        ordering = ['structure__nom', 'batiment', 'nom']
        indexes = [
            models.Index(fields=['structure', 'statut']),
            models.Index(fields=['batiment', 'etage']),
        ]

    def __str__(self):
        return f'{self.nom} ({self.structure.nom})'

    @property
    def type_local(self):
        """Indique la spécialisation éventuelle du local."""
        if hasattr(self, 'salle'):
            return 'salle'
        if hasattr(self, 'laboratoire'):
            return 'laboratoire'
        return 'local'


class Salle(Local):
    """Spécialisation de Local représentant une salle."""

    class TypeSalle(models.TextChoices):
        COURS = 'cours', 'Salle de cours'
        TD = 'td', 'Salle de TD'
        TP = 'tp', 'Salle de TP'
        AMPHITHEATRE = 'amphitheatre', 'Amphithéâtre'
        REUNION = 'reunion', 'Salle de réunion'
        BUREAU = 'bureau', 'Bureau'
        AUTRE = 'autre', 'Autre'

    type_salle = models.CharField(
        max_length=30,
        choices=TypeSalle.choices,
        default=TypeSalle.COURS,
    )
    capacite = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = 'Salle'
        verbose_name_plural = 'Salles'

    def clean(self):
        """Interdit qu'un même Local soit à la fois Salle et Laboratoire."""
        super().clean()
        if self.pk and Laboratoire.objects.filter(pk=self.pk).exists():
            raise ValidationError('Ce local est déjà enregistré comme laboratoire.')


class Laboratoire(Local):
    """Spécialisation de Local représentant un laboratoire."""

    domaine = models.CharField(max_length=150)
    capacite = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = 'Laboratoire'
        verbose_name_plural = 'Laboratoires'

    def clean(self):
        """Interdit qu'un même Local soit à la fois Laboratoire et Salle."""
        super().clean()
        if self.pk and Salle.objects.filter(pk=self.pk).exists():
            raise ValidationError('Ce local est déjà enregistré comme salle.')


class Equipement(models.Model):
    """Équipement universitaire rattaché à un local."""

    class EtatEquipement(models.TextChoices):
        FONCTIONNEL = 'fonctionnel', 'Fonctionnel'
        EN_PANNE = 'en_panne', 'En panne'
        EN_MAINTENANCE = 'en_maintenance', 'En maintenance'
        HORS_SERVICE = 'hors_service', 'Hors service'
        ARCHIVE = 'archive', 'Archivé'

    code_inventaire = models.CharField(max_length=100, unique=True)
    designation = models.CharField(max_length=200)
    marque = models.CharField(max_length=100, blank=True)
    modele = models.CharField(max_length=100, blank=True)
    date_acquisition = models.DateField(null=True, blank=True)
    etat = models.CharField(
        max_length=20,
        choices=EtatEquipement.choices,
        default=EtatEquipement.FONCTIONNEL,
    )
    local = models.ForeignKey(
        Local,
        on_delete=models.PROTECT,
        related_name='equipements',
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Équipement'
        verbose_name_plural = 'Équipements'
        ordering = ['designation', 'code_inventaire']
        indexes = [
            models.Index(fields=['local', 'etat']),
            models.Index(fields=['etat']),
        ]

    def __str__(self):
        return f'{self.designation} [{self.code_inventaire}]'
