import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_mag_table import check, computed_tier

HEADER = "mag_id\tcompleteness\tcontamination\trrna_5s\trrna_16s\trrna_23s\ttrna_count\ttier\tstation\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "mags.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class ComputedTierTests(unittest.TestCase):
    def test_mimag_boundaries(self) -> None:
        self.assertEqual(computed_tier(95, 3, True, 20), "high")
        self.assertEqual(computed_tier(90, 3, True, 20), "medium")  # >90 required for high
        self.assertEqual(computed_tier(95, 5, True, 20), "medium")  # <5 required for high
        self.assertEqual(computed_tier(95, 3, False, 20), "medium")  # rRNA missing
        self.assertEqual(computed_tier(95, 3, True, 17), "medium")  # <18 tRNAs
        self.assertEqual(computed_tier(49, 3, True, 20), "low")
        self.assertEqual(computed_tier(80, 10, True, 20), "low")  # <10 required for medium


class CheckMagTableTests(unittest.TestCase):
    def test_valid_rows_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\t95\t3\ttrue\ttrue\ttrue\t20\thigh\tRFormosa\n"
                "MAG2\t70\t7\tfalse\tfalse\tfalse\t5\tmedium\tRFormosa\n",
            )
            self.assertEqual(check(path), [])

    def test_mislabelled_tier_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MAG1\t70\t7\tfalse\tfalse\tfalse\t5\thigh\tRFormosa\n")
            problems = check(path)
            self.assertTrue(any("compute 'medium'" in p for p in problems))

    def test_duplicate_and_bad_numbers_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\t95\t3\ttrue\ttrue\ttrue\t20\thigh\tRFormosa\n"
                "MAG1\t150\t3\ttrue\ttrue\ttrue\t20\thigh\tRFormosa\n",
            )
            problems = check(path)
            self.assertTrue(any("duplicate mag_id" in p for p in problems))
            self.assertTrue(any("outside 0-100" in p for p in problems))


class CheckMagTableCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_mag_table.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("MAG1\t95\t3\ttrue\ttrue\ttrue\t20\thigh\tRFormosa\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: every MAG tier matches its MIMAG columns.")

    def test_cli_mislabelled_tier_fails(self) -> None:
        result = self._run_cli("MAG1\t70\t7\tfalse\tfalse\tfalse\t5\thigh\tRFormosa\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class MagSpellingAcceptanceTests(unittest.TestCase):
    HEADER = (
        "mag_id\tcompleteness\tcontamination\trrna_5s\trrna_16s\trrna_23s\ttrna_count\ttier\tstation\n"
    )

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "mags.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_high_tier_accepts_case_and_rrna_spellings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MAG1\t95\t3\tpresent\tY\t1\t20\tHigh\tRFormosa\n")
            self.assertEqual(check(path), [])

    def test_medium_tier_accepts_uppercase_tier_label(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MAG1\t80\t3\ttrue\ttrue\ttrue\t20\tMEDIUM\tRFormosa\n")
            self.assertEqual(check(path), [])


class MagNumericEdgeTests(unittest.TestCase):
    HEADER = (
        "mag_id\tcompleteness\tcontamination\trrna_5s\trrna_16s\trrna_23s\ttrna_count\ttier\tstation\n"
    )

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "mags.tsv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_trna_decimal_spelling_is_a_numeric_problem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MAG1\t80\t3\ttrue\ttrue\ttrue\t18.0\tmedium\tRFormosa\n")
            problems = check(path)
            self.assertTrue(any("must be numeric" in p for p in problems))

    def test_nan_completeness_is_outside_the_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MAG1\tnan\t3\ttrue\ttrue\ttrue\t20\tmedium\tRFormosa\n")
            problems = check(path)
            self.assertTrue(any("outside 0-100" in p for p in problems))

    def test_range_bounds_inclusives_are_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MAG1\t100\t0\tfalse\tfalse\tfalse\t0\tmedium\tRFormosa\n")
            self.assertEqual(check(path), [])


class MagEmptyFieldTests(unittest.TestCase):
    HEADER = (
        "mag_id\tcompleteness\tcontamination\trrna_5s\trrna_16s\trrna_23s\ttrna_count\ttier\tstation\n"
    )

    def test_empty_mag_id_and_station_are_reported_per_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mags.tsv"
            path.write_text(
                self.HEADER
                + "\t10\t50\tfalse\tfalse\tfalse\t0\tlow\tRFormosa\n"
                + "\t10\t50\tfalse\tfalse\tfalse\t0\tlow\t\n",
                encoding="utf-8",
            )
            problems = check(path)
            self.assertEqual(sum(1 for p in problems if "empty mag_id" in p), 2)
            self.assertTrue(any("duplicate mag_id" in p for p in problems))
            self.assertTrue(any("empty station" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
