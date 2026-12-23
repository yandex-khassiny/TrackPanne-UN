"""Tests fonctionnels et de sécurité du module utilisateurs (multi-rôles, multi-structures, audit)."""

from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from signalements.models import Categorie, HistoriqueStatut, Panne
from structure.models import AffectationStructure, Equipement, Local, Structure, TypeStructure

from .models import AttributionRole, JournalAudit, Role, Utilisateur


class UtilisateursModelsTests(TestCase):
    def setUp(self):
        self.role_etudiant = Role.objects.create(
            code=Role.CodeRole.ETUDIANT,
            libelle='Étudiant',
        )
        self.type_dept = TypeStructure.objects.create(libelle='Département')
        self.dept = Structure.objects.create(nom='Info', type_structure=self.type_dept)
        self.user = Utilisateur.objects.create_user(
            email='Etudiant@un.edu',
            password='MotDePasseSolide123!',
            nom='Diallo',
            prenom='Amina',
        )
        self.affectation = AffectationStructure.objects.create(
            utilisateur=self.user,
            structure=self.dept,
            fonction='Étudiant',
        )

    def test_mot_de_passe_hache_et_email_normalise(self):
        self.assertEqual(self.user.email, 'etudiant@un.edu')
        self.assertNotEqual(self.user.password, 'MotDePasseSolide123!')
        self.assertTrue(self.user.check_password('MotDePasseSolide123!'))

    def test_unicite_email_insensible_casse(self):
        with self.assertRaises(IntegrityError):
            Utilisateur.objects.create(
                email='ETUDIANT@UN.EDU',
                nom='Autre',
                prenom='Test',
            )

    def test_desactiver_compte(self):
        self.user.desactiver_compte()
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertEqual(self.user.statut, Utilisateur.StatutCompte.INACTIF)

    def test_attribution_role_unique_par_affectation(self):
        AttributionRole.objects.create(
            utilisateur=self.user,
            affectation_structure=self.affectation,
            role=self.role_etudiant,
        )
        self.assertTrue(self.user.has_role(Role.CodeRole.ETUDIANT, structure_id=self.dept.pk))
        with self.assertRaises(IntegrityError):
            AttributionRole.objects.create(
                utilisateur=self.user,
                affectation_structure=self.affectation,
                role=self.role_etudiant,
            )

    def test_role_non_global_sans_affectation_refuse(self):
        attr = AttributionRole(utilisateur=self.user, role=self.role_etudiant)
        with self.assertRaises(ValidationError):
            attr.clean()

    def test_endpoint_me_protege(self):
        client = APIClient()
        self.assertEqual(client.get('/api/utilisateurs/comptes/me/').status_code, 403)
        client.force_authenticate(user=self.user)
        reponse = client.get('/api/utilisateurs/comptes/me/')
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(reponse.data['email'], 'etudiant@un.edu')


class MultiRolesHierarchieSecurityTests(TestCase):
    """Couvre les 17 scénarios fonctionnels et de sécurité exigés."""

    def setUp(self):
        call_command('setup_default_users', verbosity=0)

        self.roles = {r.code: r for r in Role.objects.all()}
        self.type_etab = TypeStructure.objects.get(libelle='Établissement')
        self.type_dept = TypeStructure.objects.get(libelle='Département')
        self.type_service = TypeStructure.objects.get(libelle='Service administratif')

        self.etab_a = Structure.objects.create(nom='Faculté des Sciences', type_structure=self.type_etab)
        self.etab_b = Structure.objects.create(nom='IUT', type_structure=self.type_etab)
        self.dept_info = Structure.objects.create(nom='Informatique', type_structure=self.type_dept, parent=self.etab_a)
        self.dept_math = Structure.objects.create(nom='Mathématiques', type_structure=self.type_dept, parent=self.etab_a)
        self.dept_iut = Structure.objects.create(nom='Génie Logiciel', type_structure=self.type_dept, parent=self.etab_b)
        self.service_daaf = Structure.objects.create(nom='DAAF', type_structure=self.type_service)
        self.service_cdtic = Structure.objects.create(nom='CDTIC', type_structure=self.type_service)

        self.local_info = Local.objects.create(nom='Salle Info 1', structure=self.dept_info)
        self.local_iut = Local.objects.create(nom='Salle IUT 1', structure=self.dept_iut)
        self.eq_info = Equipement.objects.create(code_inventaire='EQ-INFO-1', designation='PC', local=self.local_info)
        self.eq_iut = Equipement.objects.create(code_inventaire='EQ-IUT-1', designation='Routeur', local=self.local_iut)
        self.cat_info = Categorie.objects.get(libelle='Informatique')

        self.admin = self._creer_user_avec_role('admin@un.edu', Role.CodeRole.ADMINISTRATEUR, None)
        self.chef_etab = self._creer_user_avec_role('chef.etab@un.edu', Role.CodeRole.CHEF_ETABLISSEMENT, self.etab_a)
        self.chef_dept_info = self._creer_user_avec_role('chef.info@un.edu', Role.CodeRole.CHEF_DEPARTEMENT, self.dept_info)
        self.chef_service = self._creer_user_avec_role('chef.daaf@un.edu', Role.CodeRole.CHEF_SERVICE_ADMINISTRATIF, self.service_daaf)

    def _creer_user_avec_role(self, email, role_code, structure, fonction=None, date_fin=None):
        user = Utilisateur.objects.create_user(
            email=email,
            password='Password123!',
            nom='Nom',
            prenom='Prenom',
        )
        aff = None
        if structure is not None:
            aff = AffectationStructure.objects.create(
                utilisateur=user,
                structure=structure,
                fonction=fonction or role_code,
                date_fin=date_fin,
            )
        AttributionRole.objects.create(
            utilisateur=user,
            affectation_structure=aff,
            role=self.roles[role_code],
            date_fin=date_fin,
        )
        return user

    def _client(self, user, headers=None):
        client = APIClient()
        client.force_authenticate(user=user)
        if headers:
            client.credentials(**headers)
        return client

    def test_01_creation_etudiant_par_chef_departement(self):
        res = self._client(self.chef_dept_info).post(
            '/api/utilisateurs/comptes/creer-avec-affectation/',
            {
                'email': 'etu1@un.edu',
                'nom': 'Moussa',
                'prenom': 'Ali',
                'password': 'Password123!',
                'role_code': 'etudiant',
                'structure_id': self.dept_info.pk,
                'profil': {'matricule': 'ETU-001', 'niveau': 'L3'},
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(Utilisateur.objects.filter(email='etu1@un.edu').count(), 1)

    def test_02_creation_enseignant_par_chef_etablissement(self):
        res = self._client(self.chef_etab).post(
            '/api/utilisateurs/comptes/creer-avec-affectation/',
            {
                'email': 'ens1@un.edu',
                'nom': 'Ndiaye',
                'prenom': 'Paul',
                'password': 'Password123!',
                'role_code': 'enseignant',
                'structure_id': self.dept_info.pk,
                'profil': {'matricule': 'ENS-001', 'grade': 'Chargé de cours'},
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)

    def test_03_creation_chef_departement_par_chef_etablissement(self):
        res = self._client(self.chef_etab).post(
            '/api/utilisateurs/comptes/creer-avec-affectation/',
            {
                'email': 'chef.math@un.edu',
                'nom': 'Kamga',
                'prenom': 'Eric',
                'password': 'Password123!',
                'role_code': 'chef_departement',
                'structure_id': self.dept_math.pk,
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)

    def test_04_creation_technicien_par_chef_service(self):
        res = self._client(self.chef_service).post(
            '/api/utilisateurs/comptes/creer-avec-affectation/',
            {
                'email': 'tech.daaf@un.edu',
                'nom': 'Bello',
                'prenom': 'Issa',
                'password': 'Password123!',
                'role_code': 'technicien',
                'structure_id': self.service_daaf.pk,
                'profil': {'specialite': 'Électricité'},
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)

    def test_05_creation_tous_profils_par_admin(self):
        client = self._client(self.admin)
        payloads = [
            ('admin', None, {}),
            ('chef_etablissement', self.etab_a.pk, {}),
            ('chef_service_administratif', self.service_daaf.pk, {}),
            ('chef_departement', self.dept_math.pk, {}),
            ('enseignant', self.dept_info.pk, {'matricule': 'ENS-A', 'grade': 'MC'}),
            ('technicien', self.service_cdtic.pk, {'specialite': 'Réseau'}),
            ('personnel_administratif', self.service_daaf.pk, {'matricule': 'PER-A', 'poste': 'Agent'}),
            ('etudiant', self.dept_info.pk, {'matricule': 'ETU-A', 'niveau': 'M1'}),
        ]
        for idx, (role_code, struct_id, profil) in enumerate(payloads):
            res = client.post(
                '/api/utilisateurs/comptes/creer-avec-affectation/',
                {
                    'email': f'user{idx}@un.edu',
                    'nom': f'Nom{idx}',
                    'prenom': 'Test',
                    'password': 'Password123!',
                    'role_code': role_code,
                    'structure_id': struct_id,
                    'profil': profil,
                },
                format='json',
            )
            self.assertEqual(res.status_code, 201, msg=f'Échec pour {role_code}: {res.data}')

    def test_06_refus_creation_profil_non_autorise(self):
        # Un chef de département ne peut pas créer un admin ni un personnel administratif
        for interdit in ('admin', 'chef_etablissement', 'chef_departement', 'personnel_administratif'):
            res = self._client(self.chef_dept_info).post(
                '/api/utilisateurs/comptes/creer-avec-affectation/',
                {
                    'email': f'interdit.{interdit}@un.edu',
                    'nom': 'X',
                    'prenom': 'Y',
                    'password': 'Password123!',
                    'role_code': interdit,
                    'structure_id': None if interdit == 'admin' else self.dept_info.pk,
                },
                format='json',
            )
            self.assertEqual(res.status_code, 403)

    def test_07_refus_creation_hors_perimetre_structure(self):
        res = self._client(self.chef_etab).post(
            '/api/utilisateurs/comptes/creer-avec-affectation/',
            {
                'email': 'hors@un.edu',
                'nom': 'X',
                'prenom': 'Y',
                'password': 'Password123!',
                'role_code': 'enseignant',
                'structure_id': self.dept_iut.pk,
                'profil': {'matricule': 'ENS-HORS', 'grade': 'Pr'},
            },
            format='json',
        )
        self.assertEqual(res.status_code, 403)

    def test_08_et_09_rattachement_enseignant_existant_sans_doublon_compte(self):
        # Création d'un enseignant en Informatique par le chef de département (rattache aussi à etab_a)
        res_create = self._client(self.chef_dept_info).post(
            '/api/utilisateurs/comptes/creer-avec-affectation/',
            {
                'email': 'Jean@un.edu',
                'nom': 'Dupont',
                'prenom': 'Jean',
                'password': 'Password123!',
                'role_code': 'enseignant',
                'structure_id': self.dept_info.pk,
                'profil': {'matricule': 'ENS-JEAN', 'grade': 'Maître de conférences'},
            },
            format='json',
        )
        self.assertEqual(res_create.status_code, 201)
        self.assertEqual(len(res_create.data['affectations_ids']), 2)  # dept_info + etab_a

        # Recherche masquée sans fuite de données
        res_search = self._client(self.chef_etab).post(
            '/api/utilisateurs/comptes/rechercher-existant/',
            {'email': 'jean@un.edu'},
            format='json',
        )
        self.assertEqual(res_search.status_code, 200)
        self.assertTrue(res_search.data['existe'])
        self.assertNotIn('telephone', res_search.data)

        # Rattachement refusé sans bonne identité
        res_bad = self._client(self.chef_etab).post(
            '/api/utilisateurs/comptes/rattacher/',
            {
                'email': 'jean@un.edu',
                'role_code': 'enseignant',
                'structure_id': self.dept_math.pk,
                'confirmation_nom': 'Faux',
                'confirmation_prenom': 'Nom',
            },
            format='json',
        )
        self.assertEqual(res_bad.status_code, 403)

        # Rattachement réussi dans Mathématiques avec vérification d'identité
        res_link = self._client(self.chef_etab).post(
            '/api/utilisateurs/comptes/rattacher/',
            {
                'email': 'JEAN@UN.EDU',
                'role_code': 'enseignant',
                'structure_id': self.dept_math.pk,
                'confirmation_nom': 'Dupont',
                'confirmation_prenom': 'Jean',
            },
            format='json',
        )
        self.assertEqual(res_link.status_code, 201)
        self.assertEqual(Utilisateur.objects.filter(email__iexact='jean@un.edu').count(), 1)

    def test_10_11_12_retrait_structure_preserve_compte_affectations_et_historique(self):
        jean = self._creer_user_avec_role('jean.multi@un.edu', Role.CodeRole.ENSEIGNANT, self.dept_info)
        aff_info = AffectationStructure.objects.get(utilisateur=jean, structure=self.dept_info)
        aff_math = AffectationStructure.objects.create(
            utilisateur=jean, structure=self.dept_math, fonction='Enseignant'
        )
        AttributionRole.objects.create(
            utilisateur=jean, affectation_structure=aff_math, role=self.roles[Role.CodeRole.ENSEIGNANT]
        )
        panne = Panne.objects.create(
            declarant=jean,
            equipement=self.eq_info,
            categorie=self.cat_info,
            description='Panne historique',
        )
        HistoriqueStatut.objects.create(
            panne=panne, auteur=jean, ancien_statut='', nouveau_statut='en_attente'
        )

        res = self._client(self.chef_dept_info).post(
            f'/api/structure/affectations/{aff_info.pk}/cloturer/',
            {'motif_retrait': 'Fin de mission'},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        jean.refresh_from_db()
        aff_info.refresh_from_db()
        aff_math.refresh_from_db()

        # Compte intact, Mathématiques intacte, Informatique terminée, historique conservé
        self.assertTrue(jean.is_active)
        self.assertEqual(aff_info.statut, AffectationStructure.StatutAffectation.TERMINEE)
        self.assertFalse(jean.has_role(Role.CodeRole.ENSEIGNANT, structure_id=self.dept_info.pk))
        self.assertTrue(jean.has_role(Role.CodeRole.ENSEIGNANT, structure_id=self.dept_math.pk))
        self.assertEqual(Panne.objects.filter(declarant=jean).count(), 1)
        self.assertEqual(HistoriqueStatut.objects.filter(panne=panne).count(), 1)
        self.assertTrue(JournalAudit.objects.filter(action='cloture_affectation').exists())

    def test_13_changement_contexte_entre_deux_roles(self):
        multi = self._creer_user_avec_role('multi@un.edu', Role.CodeRole.ENSEIGNANT, self.dept_info)
        aff_chef = AffectationStructure.objects.create(
            utilisateur=multi, structure=self.dept_math, fonction='Chef de département'
        )
        AttributionRole.objects.create(
            utilisateur=multi,
            affectation_structure=aff_chef,
            role=self.roles[Role.CodeRole.CHEF_DEPARTEMENT],
        )

        res_ctx = self._client(multi).get('/api/utilisateurs/comptes/me/contextes/')
        self.assertTrue(res_ctx.data['selection_requise'])
        self.assertEqual(len(res_ctx.data['contextes']), 2)

        res_dash_ens = self._client(
            multi,
            {'HTTP_X_ACTIVE_ROLE': 'enseignant', 'HTTP_X_ACTIVE_STRUCTURE': str(self.dept_info.pk)},
        ).get('/api/utilisateurs/dashboard/')
        self.assertEqual(res_dash_ens.status_code, 200)
        self.assertEqual(res_dash_ens.data['contexte_actif']['role_code'], 'enseignant')

        res_dash_chef = self._client(
            multi,
            {'HTTP_X_ACTIVE_ROLE': 'chef_departement', 'HTTP_X_ACTIVE_STRUCTURE': str(self.dept_math.pk)},
        ).get('/api/utilisateurs/dashboard/')
        self.assertEqual(res_dash_chef.status_code, 200)
        self.assertEqual(res_dash_chef.data['contexte_actif']['role_code'], 'chef_departement')

    def test_14_dashboard_unique_meme_role_plusieurs_structures(self):
        ens = self._creer_user_avec_role('ens.multi@un.edu', Role.CodeRole.ENSEIGNANT, self.dept_info)
        aff_math = AffectationStructure.objects.create(
            utilisateur=ens, structure=self.dept_math, fonction='Enseignant'
        )
        AttributionRole.objects.create(
            utilisateur=ens,
            affectation_structure=aff_math,
            role=self.roles[Role.CodeRole.ENSEIGNANT],
        )
        res_ctx = self._client(ens).get('/api/utilisateurs/comptes/me/contextes/')
        self.assertFalse(res_ctx.data['selection_requise'])
        self.assertEqual(len(res_ctx.data['roles'][0]['structures']), 2)

    def test_15_refus_acces_structure_non_autorisee(self):
        res = self._client(self.chef_dept_info).get(
            f'/api/utilisateurs/dashboard/?structure_id={self.dept_iut.pk}'
        )
        self.assertEqual(res.status_code, 403)

    def test_16_refus_acces_apres_expiration_affectation(self):
        expire = self._creer_user_avec_role(
            'expire@un.edu',
            Role.CodeRole.CHEF_DEPARTEMENT,
            self.dept_info,
            date_fin=timezone.now() - timedelta(days=1),
        )
        self.assertFalse(expire.has_role(Role.CodeRole.CHEF_DEPARTEMENT, structure_id=self.dept_info.pk))
        res = self._client(
            expire,
            {'HTTP_X_ACTIVE_ROLE': 'chef_departement', 'HTTP_X_ACTIVE_STRUCTURE': str(self.dept_info.pk)},
        ).get('/api/utilisateurs/dashboard/')
        self.assertEqual(res.status_code, 403)

    def test_17_dashboard_administrateur(self):
        Panne.objects.create(
            declarant=self.chef_dept_info,
            equipement=self.eq_info,
            categorie=self.cat_info,
            description='Panne Info',
        )
        Panne.objects.create(
            declarant=self.chef_etab,
            equipement=self.eq_iut,
            categorie=self.cat_info,
            description='Panne IUT',
        )
        res = self._client(self.admin).get('/api/utilisateurs/dashboard/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['stats']['total_pannes'], 2)
        self.assertIn('total_utilisateurs', res.data['stats'])
        self.assertIn('total_structures', res.data['stats'])
