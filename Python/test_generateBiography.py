#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import random
import subprocess
import sys
import unittest

PYTHON_DIR = os.path.dirname(os.path.abspath(__file__))
if PYTHON_DIR not in sys.path:
    sys.path.insert(0, PYTHON_DIR)

from BiographicTable import BiographicTable


class TestBiographyEquipmentAndSoftware(unittest.TestCase):
    """Tests for equipment and software ('logiciels') handling in biography generation."""

    @classmethod
    def setUpClass(cls):
        cls._prev_cwd = os.getcwd()
        os.chdir(PYTHON_DIR)

    @classmethod
    def tearDownClass(cls):
        os.chdir(cls._prev_cwd)

    def test_load_equipment_tables(self):
        equipments = BiographicTable.loadEquipmentTables()
        self.assertIn("Equipement", equipments)
        self.assertIn("OEil-artificiel", equipments)
        self.assertIn("Cablage-de-combat", equipments)
        self.assertIn("Cablage-auditif", equipments)

    def test_select_random_equipment_covers_all_paths(self):
        from BiographicTable import selectRandomEquipment

        equipments = BiographicTable.loadEquipmentTables()
        random.seed(42)
        seen = set()
        for _ in range(200):
            picked = selectRandomEquipment(equipments)
            self.assertIsInstance(picked, str)
            self.assertTrue(len(picked) > 0)
            self.assertNotIn("{Deux équipements auditifs}", picked)
            seen.add(picked)

        self.assertTrue(any(item.startswith("OEil artificiel : ") for item in seen))
        self.assertTrue(any(item.startswith("Câblage de combat : ") for item in seen))
        self.assertTrue(any(item.startswith("Câblage auditif : ") for item in seen))
        self.assertTrue(any(" / " in item and item.startswith("Câblage auditif : ") for item in seen))

    def test_select_random_equipment_handles_invalid_tables(self):
        from BiographicTable import selectRandomEquipment

        self.assertIsNone(selectRandomEquipment({}))
        self.assertIsNone(selectRandomEquipment(None))
        equipments = BiographicTable.loadEquipmentTables()
        self.assertIsNone(selectRandomEquipment(equipments, "UnknownTable"))

    def test_format_equipment_and_software_addins(self):
        from generateBiography import formatEquipmentOrSoftwareAddin

        equipments = BiographicTable.loadEquipmentTables()
        random.seed(7)

        cyber_rand = formatEquipmentOrSoftwareAddin("EquipementCybernetique=*", equipments)
        self.assertIsNotNone(cyber_rand)
        self.assertTrue(cyber_rand.startswith("Équipement cybernétique : "))
        self.assertNotIn("*", cyber_rand)

        cyber_console = formatEquipmentOrSoftwareAddin(
            "EquipementCybernetique=Console de CyberEspace", equipments
        )
        self.assertEqual(cyber_console, "Équipement cybernétique : Console de CyberEspace")

        cyber_broche = formatEquipmentOrSoftwareAddin(
            "EquipementCybernetique=BrocheTypeC", equipments
        )
        self.assertEqual(cyber_broche, "Équipement cybernétique : BrocheTypeC")

        cailloux = formatEquipmentOrSoftwareAddin("Cailloux=Onirogramme[6]", equipments)
        self.assertEqual(cailloux, "Cailloux : Onirogramme (x6)")

        cablage = formatEquipmentOrSoftwareAddin("cablage=*[except total]", equipments)
        self.assertIsNotNone(cablage)
        self.assertIn("Câblage", cablage)
        self.assertIn("sauf total", cablage)
        self.assertNotIn("*", cablage)

        icebreaker = formatEquipmentOrSoftwareAddin("logiciel:BriseGlace=*", equipments)
        self.assertEqual(icebreaker, "Logiciel (BriseGlace) : au choix")

        other_software = formatEquipmentOrSoftwareAddin("logiciel=*[except BriseGlace]", equipments)
        self.assertEqual(other_software, "Logiciel : au choix (sauf BriseGlace)")

        self.assertIsNone(formatEquipmentOrSoftwareAddin("Parrain:Jackeur", equipments))
        self.assertIsNone(formatEquipmentOrSoftwareAddin("debtTo:Yakuza", equipments))
        self.assertIsNone(formatEquipmentOrSoftwareAddin("métier:CyberTek=+1", equipments))

    def test_all_biography_equipment_and_software_addins_resolve(self):
        from generateBiography import formatEquipmentOrSoftwareAddin

        biotables = BiographicTable.loadBiographicsTables()
        equipments = BiographicTable.loadEquipmentTables()
        prefixes = ("EquipementCybernetique", "Cailloux", "cablage", "logiciel")

        random.seed(123)
        checked = 0
        for table in biotables.values():
            for addin_group in table.addins:
                if not addin_group:
                    continue
                for item in addin_group.split(";"):
                    if item.startswith(prefixes):
                        checked += 1
                        formatted = formatEquipmentOrSoftwareAddin(item, equipments)
                        self.assertIsNotNone(formatted, msg=f"Unhandled item: {item}")
                        self.assertNotIn("*", formatted, msg=f"Unresolved wildcard in: {formatted}")

        self.assertGreater(checked, 0)
        divers = biotables["Divers"]
        self.assertIn("EquipementCybernetique=BrocheTypeC;Cailloux=Onirogramme[6]", divers.addins)

    def test_cli_script_runs_cleanly(self):
        proc = subprocess.run(
            [sys.executable, "generateBiography.py"],
            cwd=PYTHON_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertNotIn("EquipementCybernetique=", proc.stdout)
        self.assertNotIn("logiciel:BriseGlace=", proc.stdout)
        self.assertNotIn("logiciel=*", proc.stdout)
        self.assertNotIn("cablage=*", proc.stdout)


if __name__ == "__main__":
    unittest.main()
