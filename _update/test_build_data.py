"""Regression tests for DES decision numbers and source filename consistency."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from build_data import kep_from_workbook


class DecisionNumberTest(unittest.TestCase):
    excel = Path(__file__).parent / "ojk_excel"

    def test_full_decision_number_from_official_excel(self):
        for period, filename, expected in [
            ("2026_P1", "DES_2026_P1_KEP21.xlsx", "KEP-21/D.04/2026"),
            ("2026_P2", "DES_2026_P2_KEP31.xlsx", "KEP-31/PM.01/2026"),
        ]:
            with self.subTest(period=period):
                self.assertEqual(kep_from_workbook(self.excel / filename, period), expected)

    def test_rejects_conflicting_number_in_filename(self):
        with TemporaryDirectory() as folder:
            copy = Path(folder) / "DES_2026_P2_KEP30.xlsx"
            shutil.copyfile(self.excel / "DES_2026_P2_KEP31.xlsx", copy)
            with self.assertRaisesRegex(ValueError, "bertentangan"):
                kep_from_workbook(copy, "2026_P2")


if __name__ == "__main__":
    unittest.main()
