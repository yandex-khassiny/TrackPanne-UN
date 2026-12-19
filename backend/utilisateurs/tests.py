"""Tests unitaires du module utilisateurs."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase
from rest_framework.test import APIClient

from .models import AttributionRole, Role, Utilisateur


class UtilisateursModelsTests(TestCase):
    def setUp(self):
        self.role_etudiant = Role.objects.create(
            code=Role.CodeRole.ETUDIANT,
            libelle='Étudiant',
        )
        self.user = Utilisateur.objects.create_user(
            email='etudiant@un.edu',
            password='MotDePasseSolide123!',
            nom='Diallo',
            prenom='Amina',
        )

    def test_mot_de_passe_hache(self):
        self.assertNotEqual(self.user.password, 'MotDePasseSolide123!')
        self.assertTrue(self.user.check_password('MotDePasseSolide123!'))

    def test_desactiver_compte(self):
        self.user.desactiver_compte()
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        self.assertEqual(self.user.statut, Utilisateur.StatutCompte.INACTIF)

    def test_attribution_role_unique_actif(self):
        AttributionRole.objects.create(utilisateur=self.user, role=self.role_etudiant)
        self.assertTrue(self.user.has_role(Role.CodeRole.ETUDIANT))
        with self.assertRaises(IntegrityError):
            AttributionRole.objects.create(utilisateur=self.user, role=self.role_etudiant)

    def test_dates_attribution_invalides(self):
        from datetime import timedelta
        from django.utils import timezone

        maintenant = timezone.now()
        attribution = AttributionRole(
            utilisateur=self.user,
            role=self.role_etudiant,
            date_attribution=maintenant,
            date_fin=maintenant - timedelta(days=1),
        )
        with self.assertRaises(ValidationError):
            attribution.clean()

    def test_endpoint_me_protege(self):
        client = APIClient()
        self.assertEqual(client.get('/api/utilisateurs/comptes/me/').status_code, 403)
        client.force_authenticate(user=self.user)
        reponse = client.get('/api/utilisateurs/comptes/me/')
        self.assertEqual(reponse.status_code, 200)
        self.assertEqual(reponse.data['email'], 'etudiant@un.edu')
