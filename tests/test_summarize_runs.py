import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_runs import summarize


class SummarizeRunsTests(unittest.TestCase):
    def test_counts_per_station_sorted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\tRFormosa\tENA\n"
                "ERR2\tBanyuls\tENA\n"
                "ERR3\tRFormosa\tENA\n",
                encoding="utf-8",
            )
            self.assertEqual(summarize(path), {"Banyuls": 1, "RFormosa": 2})

    def test_empty_table_is_refused_by_the_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text("run_accession\tstation\tsource_route\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeRunsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text("run_accession\tstation\tsource_route\n" + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_runs.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_sorted_counts_and_total(self) -> None:
        result = self._run_cli(
            "ERR1\tRFormosa\tENA\nERR2\tBanyuls\tENA\nERR3\tRFormosa\tENA\n"
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(), ["Banyuls: 1", "RFormosa: 2", "total: 3"]
        )

    def test_cli_empty_table_fails(self) -> None:
        result = self._run_cli("")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class SummarizeRunsToleranceTests(unittest.TestCase):
    def test_padded_station_counts_under_clean_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\t RFormosa \tENA\n"
                "ERR2\tRFormosa\tENA\n",
                encoding="utf-8",
            )
            self.assertEqual(summarize(path), {"RFormosa": 2})

    def test_crlf_table_summarizes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_bytes(
                b"run_accession\tstation\tsource_route\r\n"
                b"ERR1\tBanyuls\tENA\r\nERR2\tBanyuls\tENA\r\nERR3\tRFormosa\tENA\r\n"
            )
            self.assertEqual(summarize(path), {"Banyuls": 2, "RFormosa": 1})


class InvalidCliTests(unittest.TestCase):
    def test_cli_duplicate_accession_fails(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\tRFormosa\tENA\nERR1\tBanyuls\tENA\n",
                encoding="utf-8",
            )
            script = Path(__file__).resolve().parents[1] / "scripts" / "summarize_runs.py"
            result = subprocess.run(
                [sys.executable, str(script), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL:"))
            self.assertIn("duplicate run_accession ERR1", result.stdout)


if __name__ == "__main__":
    unittest.main()
