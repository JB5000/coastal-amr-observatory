import subprocess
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


class CheckRunTableCliTests(unittest.TestCase):
    def _run_cli(self, body: str, extra: list[str] | None = None) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_run_table.py"), str(path), *extra] if extra else [sys.executable, str(ROOT / "scripts" / "check_run_table.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("ERR1\tRFormosa\tENA\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: run table satisfies the frozen selection columns.")

    def test_cli_custom_stations_flag(self) -> None:
        body = "ERR1\tElsewhere\tENA\n"
        rejected = self._run_cli(body)
        self.assertEqual(rejected.returncode, 1)
        self.assertTrue(rejected.stdout.startswith("FAIL:"))
        accepted = self._run_cli(body, ["--stations", "Elsewhere,RFormosa"])
        self.assertEqual(accepted.returncode, 0, msg=accepted.stderr)



class RunTableToleranceTests(unittest.TestCase):
    def test_whitespace_is_stripped_before_duplicate_and_station_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, " ERR1 \t RFormosa \t ENA \nERR1\tBanyuls\tENA\n")
            problems = check(path, {"RFormosa", "Banyuls"})
            self.assertTrue(any("duplicate run_accession ERR1" in p for p in problems))
            self.assertFalse(any("empty" in p for p in problems))

    def test_crlf_line_endings_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_bytes(b"run_accession\tstation\tsource_route\r\nERR1\tRFormosa\tENA\r\n")
            self.assertEqual(check(path, {"RFormosa"}), [])

    def test_extra_columns_and_extra_fields_are_tolerated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\tnote\nERR1\tRFormosa\tENA\tfirst\tEXTRA\n",
                encoding="utf-8",
            )
            self.assertEqual(check(path, {"RFormosa"}), [])


class EmptyAccessionTests(unittest.TestCase):
    def test_two_empty_accessions_are_empty_and_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "\tRFormosa\tENA\n\tBanyuls\tENA\n")
            problems = check(path, {"RFormosa", "Banyuls"})
            self.assertEqual(sum(1 for p in problems if "empty run_accession" in p), 2)
            self.assertTrue(any("duplicate run_accession" in p for p in problems))

    def test_cli_empty_stations_rejects_every_station(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\tRFormosa\tENA\n")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_run_table.py"), str(path), "--stations", ""],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("not in frozen stations []", result.stdout)


class TabsOnlyRowTests(unittest.TestCase):
    def test_tabs_only_row_reports_every_empty_column(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\tRFormosa\tENA\n\t\t\n")
            self.assertEqual(
                check(path, {"RFormosa"}),
                [
                    "row 3: empty run_accession",
                    "row 3: empty station",
                    "row 3: empty source_route",
                ],
            )


class StationsFlagSpaceTests(unittest.TestCase):
    def test_cli_stations_with_space_after_comma(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_table(tmp, "ERR1\tRFormosa\tENA\nERR2\tBanyuls\tENA\n")
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "check_run_table.py"),
                    str(path),
                    "--stations",
                    "RFormosa, Banyuls",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("OK: run table satisfies", result.stdout)


if __name__ == "__main__":
    unittest.main()
