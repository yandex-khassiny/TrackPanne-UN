"""Tests unitaires du module signalements."""

from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient

from structure.models import Equipement, Local, Structure, TypeStructure
from utilisateurs.models import AttributionRole, Role, Technicien, Utilisateur

from .models import (
    Affectation,
    Categorie,
    DemandeAcquisition,
    HistoriqueStatut,
    LigneDemandeAcquisition,
    Notification,
    Panne,
)


class SignalementsModelsTests(TestCase):
    def setUp(self):
        self.etudiant = Utilisateur.objects.create_user(
            email='etu@un.edu', password='Password123!', nom='Sow', prenom='Moussa'
        )
        self.autre_etudiant = Utilisateur.objects.create_user(
            email='autre@un.edu', password='Password123!', nom='Ba', prenom='Fatou'
        )
        self.chef = Utilisateur.objects.create_user(
            email='chef@un.edu', password='Password123!', nom='Ndiaye', prenom='Ibrahima'
        )
        self.tech_user = Utilisateur.objects.create_user(
            email='tech@un.edu', password='Password123!', nom='Fall', prenom='Oumar'
        )
        self.role_chef = Role.objects.create(
            code=Role.CodeRole.CHEF_DEPARTEMENT,
            libelle='Chef de département',
        )
        AttributionRole.objects.create(utilisateur=self.chef, role=self.role_chef)

        self.cat_info = Categorie.objects.create(libelle='Informatique')
        self.cat_elec = Categorie.objects.create(libelle='Électricité')
        self.tech = Technicien.objects.create(
            utilisateur=self.tech_user,
            specialite='Informatique',
        )
        self.tech.categories_competences.add(self.cat_info)

        type_s = TypeStructure.objects.create(libelle='Département')
        self.structure = Structure.objects.create(nom='Maths-Info', type_structure=type_s)
        self.local = Local.objects.create(nom='Salle 12', structure=self.structure)
        self.equipement = Equipement.objects.create(
            code_inventaire='INV-001',
            designation='Vidéoprojecteur',
            local=self.local,
        )
        self.panne = Panne.objects.create(
            declarant=self.etudiant,
            equipement=self.equipement,
            categorie=self.cat_info,
            description='Ne s’allume plus.',
        )

    def test_reference_auto_et_statut_en_attente(self):
        self.assertTrue(self.panne.reference.startswith('PAN-'))
        self.assertTrue(self.panne.peut_etre_modifiee_ou_supprimee())

    def test_changer_statut_cree_historique(self):
        self.panne.changer_statut(
            Panne.StatutPanne.RESOLUE,
            auteur=self.tech_user,
            commentaire='Lampe remplacée.',
        )
        self.panne.refresh_from_db()
        self.assertEqual(self.panne.statut, Panne.StatutPanne.RESOLUE)
        self.assertIsNotNone(self.panne.date_cloture)
        self.assertFalse(self.panne.peut_etre_modifiee_ou_supprimee())
        self.assertEqual(HistoriqueStatut.objects.filter(panne=self.panne).count(), 1)

    def test_affectation_verifie_competence_technicien(self):
        panne_elec = Panne.objects.create(
            declarant=self.etudiant,
            equipement=self.equipement,
            categorie=self.cat_elec,
            description='Prise défectueuse.',
        )
        affectation = Affectation(
            panne=panne_elec,
            technicien=self.tech,
            affecte_par=self.chef,
        )
        with self.assertRaises(ValidationError):
            affectation.clean()

    def test_demande_acquisition_multi_lignes(self):
        client = APIClient()
        client.force_authenticate(user=self.chef)
        reponse = client.post(
            '/api/signalements/demandes-acquisition/',
            {
                'panne': self.panne.pk,
                'description': 'Remplacement pièces vidéoprojecteur',
                'motif': 'Équipement critique en salle de cours',
                'lignes': [
                    {'designation': 'Lampe projecteur', 'quantite': 2, 'unite': 'unité'},
                    {'designation': 'Câble HDMI 10m', 'quantite': 1, 'unite': 'pièce'},
                ],
            },
            format='json',
        )
        self.assertEqual(reponse.status_code, 201)
        demande = DemandeAcquisition.objects.get(pk=reponse.data['id'])
        self.assertEqual(LigneDemandeAcquisition.objects.filter(demande=demande).count(), 2)

    def test_visibilite_pannes_par_etudiant(self):
        client = APIClient()
        client.force_authenticate(user=self.autre_etudiant)
        reponse = client.get('/api/signalements/pannes/')
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(len(reponse.data), 0)

    def test_notification_marquer_comme_lue(self):
        notif = Notification.objects.create(
            destinataire=self.etudiant,
            panne=self.panne,
            titre='Test',
            message='Message test',
        )
        notif.marquer_comme_lue()
        notif.refresh_from_db()
        self.assertTrue(notif.statut_lecture)
        self.assertIsNotNone(notif.date_lecture)
