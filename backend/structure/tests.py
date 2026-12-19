"""Tests unitaires du module structure."""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Equipement, Laboratoire, Salle, Structure, TypeStructure


class StructureModelsTests(TestCase):
    def setUp(self):
        self.type_etab = TypeStructure.objects.create(libelle='Établissement')
        self.type_dept = TypeStructure.objects.create(libelle='Département')
        self.etab = Structure.objects.create(
            nom='Faculté des Sciences',
            type_structure=self.type_etab,
        )
        self.dept = Structure.objects.create(
            nom='Informatique',
            type_structure=self.type_dept,
            parent=self.etab,
        )

    def test_hierarchie_et_descendants(self):
        ids = self.etab.get_descendants_ids()
        self.assertEqual(ids, {self.etab.pk, self.dept.pk})

    def test_cycle_interdit(self):
        self.etab.parent = self.dept
        with self.assertRaises(ValidationError):
            self.etab.clean()

    def test_equipement_rattache_a_salle_et_coordonnees(self):
        salle = Salle.objects.create(
            nom='Salle A101',
            structure=self.dept,
            batiment='Bâtiment A',
            etage='1er étage',
            latitude=Decimal('14.692778'),
            longitude=Decimal('-17.446667'),
            type_salle=Salle.TypeSalle.TP,
            capacite=30,
        )
        equipement = Equipement.objects.create(
            code_inventaire='INV-PC-001',
            designation='Ordinateur fixe',
            local=salle,
        )
        self.assertEqual(equipement.local.type_local, 'salle')
        self.assertEqual(equipement.local.structure, self.dept)

    def test_exclusion_salle_et_laboratoire(self):
        labo = Laboratoire.objects.create(
            nom='Labo Réseau',
            structure=self.dept,
            domaine='Réseaux',
        )
        salle_conflit = Salle(pk=labo.pk, nom='Conflit', structure=self.dept)
        with self.assertRaises(ValidationError):
            salle_conflit.clean()
