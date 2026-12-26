import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import uchet


class EquipmentAccountingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "equipment.db"
        self.patcher = mock.patch.object(uchet, "DB_PATH", self.db)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.tmp.cleanup()

    def test_add_and_find(self):
        args = mock.Mock(
            inventory_no="INV-001",
            eq_type="ноутбук",
            model="ThinkPad E14",
            serial_no="SN-1001",
            location="кабинет 214",
            owner="Иванова А.С.",
            status="в эксплуатации",
        )
        uchet.add_item(args)
        conn = uchet.connect()
        row = conn.execute(
            "SELECT model, status FROM equipment WHERE inventory_no = ?",
            ("INV-001",),
        ).fetchone()
        self.assertEqual(row["model"], "ThinkPad E14")
        self.assertEqual(row["status"], "в эксплуатации")

    def test_duplicate_inventory_number(self):
        args = mock.Mock(
            inventory_no="INV-002",
            eq_type="ПК",
            model="Office PC",
            serial_no="SN-1002",
            location="склад",
            owner="Петров И.И.",
            status="на складе",
        )
        uchet.add_item(args)
        with self.assertRaises(SystemExit):
            uchet.add_item(args)

    def test_status_change(self):
        args = mock.Mock(
            inventory_no="INV-003",
            eq_type="принтер",
            model="HP LaserJet",
            serial_no="SN-1003",
            location="кабинет 101",
            owner="Сидорова М.П.",
            status="в эксплуатации",
        )
        uchet.add_item(args)
        uchet.set_status(mock.Mock(inventory_no="INV-003", status="в ремонте"))
        conn = sqlite3.connect(self.db)
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT status FROM equipment WHERE inventory_no = ?",
            ("INV-003",),
        ).fetchone()
        self.assertEqual(row["status"], "в ремонте")


if __name__ == "__main__":
    unittest.main()
