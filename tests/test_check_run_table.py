import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_run_table import check

HEADER = "run_accession\tstation\tsource_route\n"


def write_table(directory: str, body: str) -> Path:
    path = Path(directory) / "runs.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckRunTableTests(unittest.TestCase):
    def test_valid_table_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\tRFormosa\tENA PRJEB51661\nERR2\tBanyuls\tENA PRJEB51665\n")
            self.assertEqual(check(path, {"RFormosa", "Banyuls"}), [])

    def test_missing_column_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text("run_accession\tstation\nERR1\tRFormosa\n", encoding="utf-8")
            problems = check(path, {"RFormosa"})
            self.assertTrue(any("missing required columns" in p for p in problems))

    def test_duplicate_accession_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\tRFormosa\tENA\nERR1\tBanyuls\tENA\n")
            problems = check(path, {"RFormosa", "Banyuls"})
            self.assertTrue(any("duplicate" in p for p in problems))

    def test_unknown_station_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\tNowhere\tENA\n")
            problems = check(path, {"RFormosa"})
            self.assertTrue(any("not in frozen stations" in p for p in problems))

    def test_empty_field_and_no_rows_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\t\tENA\n")
            self.assertTrue(any("empty station" in p for p in check(path, {"RFormosa"})))
            empty = write_table(tmp, "")
            self.assertEqual(check(empty, {"RFormosa"}), ["run table has no data rows"])


if __name__ == "__main__":
    unittest.main()
