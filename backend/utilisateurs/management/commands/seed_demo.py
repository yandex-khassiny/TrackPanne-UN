"""Commande de pré-remplissage de démonstration (développement local uniquement)."""

import os

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from signalements.models import Affectation, Categorie, HistoriqueStatut, Panne
from structure.models import (
    AffectationStructure,
    Equipement,
    Laboratoire,
    Local,
    Salle,
    Structure,
    TypeStructure,
)
from utilisateurs.models import (
    AttributionRole,
    Enseignant,
    Etudiant,
    PersonnelAdministratif,
    Role,
    Technicien,
    Utilisateur,
)


class Command(BaseCommand):
    help = 'Crée des structures, équipements, signalements et comptes de démonstration (DEBUG=True uniquement).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--password',
            type=str,
            default=os.environ.get('DEMO_USER_PASSWORD', ''),
            help='Mot de passe attribué aux comptes de test locaux (obligatoire ou DEMO_USER_PASSWORD).',
        )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('Cette commande est strictement interdite hors mode DEBUG.')

        password = (options['password'] or '').strip()
        if len(password) < 8:
            raise CommandError(
                'Fournissez un mot de passe de démonstration d’au moins 8 caractères via --password ou DEMO_USER_PASSWORD.'
            )

        call_command('setup_default_users', verbosity=0)

        roles = {r.code: r for r in Role.objects.all()}
        type_etab = TypeStructure.objects.get(libelle='Établissement')
        type_dept = TypeStructure.objects.get(libelle='Département')
        type_service = TypeStructure.objects.get(libelle='Service administratif')

        cat_info = Categorie.objects.get(libelle='Informatique')
        cat_reseau = Categorie.objects.get(libelle='Réseau')
        cat_av = Categorie.objects.get(libelle='Équipement audiovisuel')

        with transaction.atomic():
            fac_sciences, _ = Structure.objects.get_or_create(
                nom='Faculté des Sciences',
                parent=None,
                defaults={'type_structure': type_etab},
            )
            iut, _ = Structure.objects.get_or_create(
                nom='IUT',
                parent=None,
                defaults={'type_structure': type_etab},
            )
            daaf, _ = Structure.objects.get_or_create(
                nom='DAAF',
                parent=None,
                defaults={'type_structure': type_service},
            )
            dept_info, _ = Structure.objects.get_or_create(
                nom='Informatique',
                parent=fac_sciences,
                defaults={'type_structure': type_dept},
            )
            dept_math, _ = Structure.objects.get_or_create(
                nom='Mathématiques',
                parent=fac_sciences,
                defaults={'type_structure': type_dept},
            )
            dept_phys, _ = Structure.objects.get_or_create(
                nom='Physique',
                parent=fac_sciences,
                defaults={'type_structure': type_dept},
            )
            dept_gl, _ = Structure.objects.get_or_create(
                nom='Génie Logiciel',
                parent=iut,
                defaults={'type_structure': type_dept},
            )

            salle_info, _ = Salle.objects.get_or_create(
                nom='Salle TP Info A1',
                structure=dept_info,
                defaults={'batiment': 'Bâtiment A', 'etage': 'RDC', 'type_salle': 'tp', 'capacite': 40},
            )
            labo_math, _ = Laboratoire.objects.get_or_create(
                nom='Labo Calcul Mathématiques',
                structure=dept_math,
                defaults={'batiment': 'Bâtiment B', 'etage': '1er étage', 'domaine': 'Calcul scientifique', 'capacite': 25},
            )
            bureau_daaf, _ = Local.objects.get_or_create(
                nom='Bureau Comptabilité DAAF',
                structure=daaf,
                defaults={'batiment': 'Administration', 'etage': '2e étage'},
            )
            salle_iut, _ = Salle.objects.get_or_create(
                nom='Amphi IUT',
                structure=dept_gl,
                defaults={'batiment': 'IUT Principal', 'etage': 'RDC', 'type_salle': 'amphitheatre', 'capacite': 150},
            )

            eq_pc, _ = Equipement.objects.get_or_create(
                code_inventaire='DEMO-PC-001',
                defaults={'designation': 'Poste informatique #12', 'marque': 'Dell', 'local': salle_info, 'etat': 'en_panne'},
            )
            eq_routeur, _ = Equipement.objects.get_or_create(
                code_inventaire='DEMO-NET-002',
                defaults={'designation': 'Switch réseau 24 ports', 'marque': 'Cisco', 'local': labo_math, 'etat': 'en_maintenance'},
            )
            eq_impr, _ = Equipement.objects.get_or_create(
                code_inventaire='DEMO-PRN-003',
                defaults={'designation': 'Imprimante laser bureau', 'marque': 'HP', 'local': bureau_daaf, 'etat': 'en_panne'},
            )
            eq_proj, _ = Equipement.objects.get_or_create(
                code_inventaire='DEMO-AV-004',
                defaults={'designation': 'Vidéoprojecteur principal', 'marque': 'Epson', 'local': salle_iut, 'etat': 'fonctionnel'},
            )

            def ensure_user(email, nom, prenom, telephone=''):
                user, created = Utilisateur.objects.get_or_create(
                    email=email,
                    defaults={'nom': nom, 'prenom': prenom, 'telephone': telephone},
                )
                if created:
                    user.set_password(password)
                    user.save(update_fields=['password'])
                return user

            def ensure_role(user, role_code, structure=None, fonction=''):
                aff = None
                if structure is not None:
                    aff, _ = AffectationStructure.objects.get_or_create(
                        utilisateur=user,
                        structure=structure,
                        fonction=fonction or roles[role_code].libelle,
                        statut=AffectationStructure.StatutAffectation.ACTIVE,
                    )
                AttributionRole.objects.get_or_create(
                    utilisateur=user,
                    affectation_structure=aff,
                    role=roles[role_code],
                    statut=AttributionRole.StatutAttribution.ACTIF,
                )
                return aff

            admin = ensure_user('admin.demo@un.edu', 'Admin', 'Système')
            ensure_role(admin, Role.CodeRole.ADMINISTRATEUR, None)

            chef_etab = ensure_user('chef.etab@un.edu', 'Ngono', 'Claire')
            ensure_role(chef_etab, Role.CodeRole.CHEF_ETABLISSEMENT, fac_sciences)

            chef_info = ensure_user('chef.info@un.edu', 'Ndiaye', 'Ibrahima')
            ensure_role(chef_info, Role.CodeRole.CHEF_DEPARTEMENT, dept_info)

            chef_daaf = ensure_user('chef.daaf@un.edu', 'Bello', 'Hamidou')
            ensure_role(chef_daaf, Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF, daaf)

            # Cas 1 : même rôle (Enseignant) dans 3 départements
            jean = ensure_user('jean.dupont@un.edu', 'Dupont', 'Jean')
            Enseignant.objects.get_or_create(
                utilisateur=jean,
                defaults={'matricule': 'DEMO-ENS-01', 'grade': 'Maître de conférences'},
            )
            ensure_role(jean, Role.CodeRole.ENSEIGNANT, dept_info, 'Enseignant')
            ensure_role(jean, Role.CodeRole.ENSEIGNANT, dept_math, 'Enseignant')
            ensure_role(jean, Role.CodeRole.ENSEIGNANT, dept_phys, 'Enseignant')

            # Cas 2 : plusieurs rôles dans plusieurs structures
            multi = ensure_user('multi.roles@un.edu', 'Kamga', 'Eric')
            Enseignant.objects.get_or_create(
                utilisateur=multi,
                defaults={'matricule': 'DEMO-ENS-02', 'grade': 'Chargé de cours'},
            )
            ensure_role(multi, Role.CodeRole.ENSEIGNANT, dept_info, 'Enseignant')
            ensure_role(multi, Role.CodeRole.CHEF_DEPARTEMENT, dept_math, 'Chef de département')

            tech_user = ensure_user('tech.info@un.edu', 'Fall', 'Oumar')
            tech, _ = Technicien.objects.get_or_create(
                utilisateur=tech_user,
                defaults={'specialite': 'Informatique & Réseau', 'competences': 'Matériel, Linux, Réseau'},
            )
            tech.categories_competences.add(cat_info, cat_reseau)
            ensure_role(tech_user, Role.CodeRole.TECHNICIEN, dept_info)

            etu_user = ensure_user('etudiant.info@un.edu', 'Diallo', 'Amina')
            Etudiant.objects.get_or_create(
                utilisateur=etu_user,
                defaults={'matricule': 'DEMO-ETU-01', 'niveau': 'Licence 3'},
            )
            ensure_role(etu_user, Role.CodeRole.ETUDIANT, dept_info)

            pers_user = ensure_user('personnel.daaf@un.edu', 'Mbarga', 'Pauline')
            PersonnelAdministratif.objects.get_or_create(
                utilisateur=pers_user,
                defaults={'matricule': 'DEMO-PER-01', 'poste': 'Secrétaire principale'},
            )
            ensure_role(pers_user, Role.CodeRole.PERSONNEL_ADMINISTRATIF, daaf)

            # Signalements de démonstration
            if not Panne.objects.exists():
                p1 = Panne.objects.create(
                    declarant=etu_user,
                    equipement=eq_pc,
                    categorie=cat_info,
                    description='Le poste ne démarre plus après une coupure.',
                    priorite=Panne.PrioritePanne.HAUTE,
                    statut=Panne.StatutPanne.AFFECTEE,
                )
                HistoriqueStatut.objects.create(
                    panne=p1, auteur=etu_user, ancien_statut='', nouveau_statut='en_attente'
                )
                Affectation.objects.create(
                    panne=p1, technicien=tech, affecte_par=chef_info, commentaire='Prioritaire pour les TP.'
                )
                p2 = Panne.objects.create(
                    declarant=jean,
                    equipement=eq_routeur,
                    categorie=cat_reseau,
                    description='Perte intermittente de connexion dans le labo.',
                    priorite=Panne.PrioritePanne.MOYENNE,
                    statut=Panne.StatutPanne.EN_COURS,
                )
                HistoriqueStatut.objects.create(
                    panne=p2, auteur=jean, ancien_statut='', nouveau_statut='en_attente'
                )
                p3 = Panne.objects.create(
                    declarant=pers_user,
                    equipement=eq_impr,
                    categorie=cat_info,
                    description='Bourrage papier permanent.',
                    priorite=Panne.PrioritePanne.BASSE,
                    statut=Panne.StatutPanne.EN_ATTENTE,
                )
                HistoriqueStatut.objects.create(
                    panne=p3, auteur=pers_user, ancien_statut='', nouveau_statut='en_attente'
                )
                p4 = Panne.objects.create(
                    declarant=chef_etab,
                    equipement=eq_proj,
                    categorie=cat_av,
                    description='Lampe remplacée avec succès.',
                    priorite=Panne.PrioritePanne.MOYENNE,
                    statut=Panne.StatutPanne.RESOLUE,
                )
                HistoriqueStatut.objects.create(
                    panne=p4, auteur=chef_etab, ancien_statut='', nouveau_statut='resolue'
                )

        self.stdout.write(
            self.style.SUCCESS(
                'Données de démonstration créées (9 comptes, 7 structures, 4 locaux, 4 équipements, 4 signalements).'
            )
        )
