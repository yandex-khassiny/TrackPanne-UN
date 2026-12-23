"""Modèles du module utilisateurs : comptes, profils, rôles, attributions et audit."""

from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from django.utils import timezone


TAILLE_MAX_PHOTO_PROFIL_MO = 2


def normaliser_email(email):
    """Normalise une adresse e-mail en minuscules sans espaces superflus."""
    return (email or '').strip().lower()


def valider_taille_photo_profil(fichier):
    """Vérifie que la photo de profil ne dépasse pas la taille maximale autorisée."""
    limite_octets = TAILLE_MAX_PHOTO_PROFIL_MO * 1024 * 1024
    if fichier.size > limite_octets:
        raise ValidationError(
            f'La photo de profil ne doit pas dépasser {TAILLE_MAX_PHOTO_PROFIL_MO} Mo.'
        )


class UtilisateurManager(BaseUserManager):
    """Gestionnaire personnalisé utilisant l'adresse e-mail normalisée comme identifiant."""

    def create_user(self, email, password=None, **extra_fields):
        """Crée et enregistre un utilisateur avec un mot de passe haché."""
        if not email:
            raise ValueError("L'adresse e-mail est obligatoire.")
        email = normaliser_email(self.normalize_email(email))
        extra_fields.setdefault('statut', Utilisateur.StatutCompte.ACTIF)
        extra_fields.setdefault('is_active', True)
        utilisateur = self.model(email=email, **extra_fields)
        if password:
            utilisateur.set_password(password)
        else:
            utilisateur.set_unusable_password()
        utilisateur.save(using=self._db)
        return utilisateur

    def create_superuser(self, email, password=None, **extra_fields):
        """Crée un super-administrateur Django."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('statut', Utilisateur.StatutCompte.ACTIF)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Un superutilisateur doit avoir is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Un superutilisateur doit avoir is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class Utilisateur(AbstractBaseUser, PermissionsMixin):
    """Modèle utilisateur personnalisé de TrackPanne UN."""

    class StatutCompte(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        INACTIF = 'inactif', 'Inactif'
        BLOQUE = 'bloque', 'Bloqué'
        RESTREINT = 'restreint', 'Restreint'

    nom = models.CharField(max_length=150)
    prenom = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=30, blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutCompte.choices,
        default=StatutCompte.ACTIF,
    )
    photo_profil = models.ImageField(
        upload_to='profils/',
        null=True,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
            ),
            valider_taille_photo_profil,
        ],
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    objects = UtilisateurManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['nom', 'prenom']
        constraints = [
            models.UniqueConstraint(
                Lower('email'),
                name='unique_email_ci',
            ),
        ]
        indexes = [
            models.Index(fields=['statut']),
            models.Index(fields=['nom', 'prenom']),
        ]

    def __str__(self):
        return f'{self.prenom} {self.nom} ({self.email})'

    def clean(self):
        """Normalise l'adresse e-mail avant validation."""
        super().clean()
        if self.email:
            self.email = normaliser_email(self.email)

    def save(self, *args, **kwargs):
        """Garantit la normalisation systématique de l'e-mail en base."""
        if self.email:
            self.email = normaliser_email(self.email)
        super().save(*args, **kwargs)

    def modifier_profil(self, **champs):
        """Met à jour les informations autorisées du profil utilisateur."""
        champs_autorises = {'nom', 'prenom', 'telephone'}
        champs_modifies = []
        for champ, valeur in champs.items():
            if champ in champs_autorises:
                setattr(self, champ, valeur)
                champs_modifies.append(champ)
        if champs_modifies:
            champs_modifies.append('date_modification')
            self.save(update_fields=champs_modifies)

    def changer_mot_de_passe(self, nouveau_mot_de_passe):
        """Met à jour le mot de passe en utilisant le hachage sécurisé Django."""
        self.set_password(nouveau_mot_de_passe)
        self.save(update_fields=['password', 'date_modification'])

    def desactiver_compte(self):
        """Désactive logiquement le compte sans supprimer l'historique métier."""
        self.statut = self.StatutCompte.INACTIF
        self.is_active = False
        self.save(update_fields=['statut', 'is_active', 'date_modification'])

    def modifier_photo_profil(self, fichier):
        """Remplace la photo de profil après validation."""
        self.photo_profil = fichier
        self.full_clean(validate_unique=False)
        self.save(update_fields=['photo_profil', 'date_modification'])

    def get_roles_actifs(self, structure_id=None):
        """Retourne les attributions actives et non expirées (et dont l'affectation est valide)."""
        maintenant = timezone.now()
        queryset = (
            self.attributions_roles.select_related(
                'role',
                'affectation_structure',
                'affectation_structure__structure',
                'affectation_structure__structure__type_structure',
            )
            .filter(statut=AttributionRole.StatutAttribution.ACTIF)
            .filter(Q(date_fin__isnull=True) | Q(date_fin__gt=maintenant))
            .filter(
                Q(affectation_structure__isnull=True)
                | (
                    Q(affectation_structure__statut='active')
                    & (
                        Q(affectation_structure__date_fin__isnull=True)
                        | Q(affectation_structure__date_fin__gt=maintenant)
                    )
                )
            )
        )
        if structure_id is not None:
            queryset = queryset.filter(
                Q(affectation_structure__isnull=True, role__code=Role.CodeRole.ADMINISTRATEUR)
                | Q(affectation_structure__structure_id=structure_id)
            )
        return queryset

    def has_role(self, code_role, structure_id=None):
        """Indique si l'utilisateur possède un rôle actif (éventuellement dans une structure)."""
        if self.is_superuser and code_role == Role.CodeRole.ADMINISTRATEUR:
            return True
        return self.get_roles_actifs(structure_id=structure_id).filter(
            role__code=code_role
        ).exists()


class Etudiant(models.Model):
    """Profil étudiant associé à un compte utilisateur."""

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_etudiant',
    )
    matricule = models.CharField(max_length=50, unique=True)
    niveau = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'Étudiant'
        verbose_name_plural = 'Étudiants'
        ordering = ['matricule']

    def __str__(self):
        return f'Étudiant {self.matricule} - {self.utilisateur.nom}'


class Enseignant(models.Model):
    """Profil enseignant associé à un compte utilisateur."""

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_enseignant',
    )
    matricule = models.CharField(max_length=50, unique=True)
    grade = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'Enseignant'
        verbose_name_plural = 'Enseignants'
        ordering = ['matricule']

    def __str__(self):
        return f'Enseignant {self.matricule} - {self.utilisateur.nom}'


class PersonnelAdministratif(models.Model):
    """Profil du personnel administratif associé à un compte utilisateur."""

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_personnel',
    )
    matricule = models.CharField(max_length=50, unique=True)
    poste = models.CharField(max_length=150)

    class Meta:
        verbose_name = 'Personnel administratif'
        verbose_name_plural = 'Personnels administratifs'
        ordering = ['matricule']

    def __str__(self):
        return f'{self.poste} ({self.matricule}) - {self.utilisateur.nom}'


class Technicien(models.Model):
    """Profil technicien chargé du diagnostic et des interventions."""

    class Disponibilite(models.TextChoices):
        DISPONIBLE = 'disponible', 'Disponible'
        OCCUPE = 'occupe', 'Occupé'
        INDISPONIBLE = 'indisponible', 'Indisponible'

    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profil_technicien',
    )
    specialite = models.CharField(max_length=150)
    competences = models.TextField(blank=True)
    categories_competences = models.ManyToManyField(
        'signalements.Categorie',
        blank=True,
        related_name='techniciens',
    )
    disponibilite = models.CharField(
        max_length=20,
        choices=Disponibilite.choices,
        default=Disponibilite.DISPONIBLE,
    )

    class Meta:
        verbose_name = 'Technicien'
        verbose_name_plural = 'Techniciens'
        ordering = ['utilisateur__nom', 'utilisateur__prenom']
        indexes = [
            models.Index(fields=['disponibilite']),
            models.Index(fields=['specialite']),
        ]

    def __str__(self):
        return f'Technicien {self.utilisateur.prenom} {self.utilisateur.nom} ({self.specialite})'

    def consulter_affectations(self):
        """Retourne les affectations rattachées à ce technicien."""
        return self.affectations.select_related('panne', 'affecte_par')

    def peut_traiter_categorie(self, categorie):
        """Vérifie si la catégorie de panne correspond aux compétences déclarées."""
        if not self.categories_competences.exists():
            return False
        return self.categories_competences.filter(pk=categorie.pk).exists()


class Role(models.Model):
    """Rôle fonctionnel attribuable à une affectation structurelle ou globalement."""

    class CodeRole(models.TextChoices):
        ADMINISTRATEUR = 'admin', 'Administrateur'
        ETUDIANT = 'etudiant', 'Étudiant'
        ENSEIGNANT = 'enseignant', 'Enseignant'
        PERSONNEL_ADMINISTRATIF = 'personnel_administratif', 'Personnel administratif'
        TECHNICIEN = 'technicien', 'Technicien'
        CHEF_DEPARTEMENT = 'chef_departement', 'Chef de département'
        CHEF_ETABLISSEMENT = 'chef_etablissement', "Chef d'établissement"
        CHEF_SERVICE_ADMINISTRATIF = (
            'chef_service_administratif',
            'Chef de service administratif',
        )

    code = models.CharField(
        max_length=50,
        unique=True,
        choices=CodeRole.choices,
    )
    libelle = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Rôle'
        verbose_name_plural = 'Rôles'
        ordering = ['libelle']

    def __str__(self):
        return self.libelle

    @property
    def est_global(self):
        """Indique si ce rôle s'exerce sans affectation structurelle."""
        return self.code == self.CodeRole.ADMINISTRATEUR


class AttributionRole(models.Model):
    """Association historisée entre un rôle, un utilisateur et (sauf rôle global) une affectation."""

    class StatutAttribution(models.TextChoices):
        ACTIF = 'actif', 'Actif'
        EXPIRE = 'expire', 'Expiré'
        REVOQUE = 'revoque', 'Révoqué'

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attributions_roles',
    )
    affectation_structure = models.ForeignKey(
        'structure.AffectationStructure',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='attributions_roles',
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name='attributions',
    )
    date_attribution = models.DateTimeField(default=timezone.now)
    date_fin = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(
        max_length=20,
        choices=StatutAttribution.choices,
        default=StatutAttribution.ACTIF,
    )

    class Meta:
        verbose_name = 'Attribution de rôle'
        verbose_name_plural = 'Attributions de rôles'
        ordering = ['-date_attribution']
        constraints = [
            models.UniqueConstraint(
                fields=['affectation_structure', 'role'],
                condition=Q(statut='actif', affectation_structure__isnull=False),
                name='unique_role_actif_par_affectation',
            ),
            models.UniqueConstraint(
                fields=['utilisateur', 'role'],
                condition=Q(statut='actif', affectation_structure__isnull=True),
                name='unique_role_global_actif_par_utilisateur',
            ),
        ]
        indexes = [
            models.Index(fields=['utilisateur', 'statut']),
            models.Index(fields=['affectation_structure', 'statut']),
            models.Index(fields=['role', 'statut']),
        ]

    def __str__(self):
        cible = (
            self.affectation_structure.structure.nom
            if self.affectation_structure_id
            else 'Global'
        )
        return f'{self.utilisateur.email} -> {self.role.libelle} [{cible}] ({self.statut})'

    def est_valide(self):
        """Indique si l'attribution et son éventuelle affectation sont actives et non expirées."""
        maintenant = timezone.now()
        if self.statut != self.StatutAttribution.ACTIF:
            return False
        if self.date_fin and self.date_fin <= maintenant:
            return False
        if self.affectation_structure_id and not self.affectation_structure.est_valide():
            return False
        return True

    def clean(self):
        """Valide les dates, la cohérence utilisateur/affectation et l'obligation de contexte."""
        if self.date_fin and self.date_attribution and self.date_fin < self.date_attribution:
            raise ValidationError(
                'La date de fin ne peut pas être antérieure à la date d’attribution.'
            )

        if self.affectation_structure_id:
            if not self.utilisateur_id:
                self.utilisateur = self.affectation_structure.utilisateur
            elif self.utilisateur_id != self.affectation_structure.utilisateur_id:
                raise ValidationError(
                    "L'utilisateur de l'attribution doit correspondre à celui de l'affectation."
                )
            if (
                self.statut == self.StatutAttribution.ACTIF
                and not self.affectation_structure.est_valide()
            ):
                raise ValidationError(
                    "Impossible d'activer un rôle sur une affectation terminée, suspendue ou expirée."
                )
        elif self.role_id and not self.role.est_global:
            raise ValidationError(
                'Ce rôle doit être associé à une affectation structurelle précise.'
            )

    def save(self, *args, **kwargs):
        """Synchronise l'utilisateur depuis l'affectation si non renseigné."""
        if self.affectation_structure_id and not self.utilisateur_id:
            self.utilisateur = self.affectation_structure.utilisateur
        super().save(*args, **kwargs)


class JournalAudit(models.Model):
    """Journal immuable des opérations sensibles sur les comptes, rôles et affectations."""

    acteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='actions_auditees',
    )
    action = models.CharField(max_length=100)
    cible_type = models.CharField(max_length=100)
    cible_id = models.CharField(max_length=64, blank=True)
    structure_id = models.PositiveBigIntegerField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    date_action = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Journal d'audit"
        verbose_name_plural = "Journaux d'audit"
        ordering = ['-date_action']
        indexes = [
            models.Index(fields=['action', 'date_action']),
            models.Index(fields=['structure_id', 'date_action']),
            models.Index(fields=['cible_type', 'cible_id']),
        ]

    def __str__(self):
        acteur = self.acteur.email if self.acteur_id else 'Système'
        return f'[{self.date_action:%Y-%m-%d %H:%M}] {acteur} - {self.action}'
