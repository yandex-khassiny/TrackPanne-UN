"""Commande d'initialisation idempotente des référentiels TrackPanne UN (rôles, types, catégories)."""

from django.core.management.base import BaseCommand

from signalements.models import Categorie
from structure.models import TypeStructure
from utilisateurs.models import Role


ROLES_DEFAUT = [
    (Role.CodeRole.ADMINISTRATEUR, 'Administrateur', 'Accès global à la plateforme.'),
    (Role.CodeRole.CHEF_ETABLISSEMENT, "Chef d'établissement", 'Responsable d’un établissement et de ses départements.'),
    (Role.CodeRole.CHEF_DEPARTEMENT, 'Chef de département', 'Responsable d’un département.'),
    (Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF, 'Chef de service administratif', 'Responsable d’un service administratif.'),
    (Role.CodeRole.ENSEIGNANT, 'Enseignant', 'Membre du corps enseignant.'),
    (Role.CodeRole.ETUDIANT, 'Étudiant', 'Étudiant inscrit dans un département.'),
    (Role.CodeRole.PERSONNEL_ADMINISTRATIF, 'Personnel administratif', 'Membre du personnel administratif.'),
    (Role.CodeRole.TECHNICIEN, 'Technicien', 'Intervenant technique de maintenance.'),
]

TYPES_STRUCTURES_DEFAUT = [
    ('Établissement', 'Faculté, école ou institut universitaire.'),
    ('Département', 'Département pédagogique rattaché à un établissement.'),
    ('Service administratif', 'Direction ou service administratif central.'),
]

CATEGORIES_DEFAUT = [
    ('Informatique', 'Ordinateurs, serveurs, imprimantes et périphériques.'),
    ('Électricité', 'Prises, tableaux électriques, éclairage et onduleurs.'),
    ('Réseau', 'Commutateurs, routeurs, Wi-Fi et câblage.'),
    ('Équipement audiovisuel', 'Vidéoprojecteurs, sonorisation et écrans.'),
]


class Command(BaseCommand):
    help = 'Initialise les rôles, types de structures et catégories par défaut (idempotent).'

    def handle(self, *args, **options):
        for code, libelle, description in ROLES_DEFAUT:
            Role.objects.get_or_create(
                code=code,
                defaults={'libelle': libelle, 'description': description},
            )
        for libelle, description in TYPES_STRUCTURES_DEFAUT:
            TypeStructure.objects.get_or_create(
                libelle=libelle,
                defaults={'description': description},
            )
        for libelle, description in CATEGORIES_DEFAUT:
            Categorie.objects.get_or_create(
                libelle=libelle,
                defaults={'description': description},
            )
        self.stdout.write(
            self.style.SUCCESS(
                'Référentiels initialisés (8 rôles, 3 types de structures, 4 catégories).'
            )
        )
