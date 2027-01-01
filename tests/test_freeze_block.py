import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from freeze_block import freeze_block


class FreezeBlockTests(unittest.TestCase):
    def test_block_lists_all_frozen_stations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\tRFormosa\tENA\n"
                "ERR2\tRFormosa\tENA\n"
                "ERR3\tBanyuls\tENA\n",
                encoding="utf-8",
            )
            block = freeze_block(path)
            self.assertIn("- RFormosa: 2 runs", block)
            self.assertIn("- Banyuls: 1 runs", block)
            self.assertIn("- HCMR-1: 0 runs", block)
            self.assertIn("- total_runs: 3", block)
            self.assertIn("- checker: PASS", block)

    def test_invalid_table_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\nERR1\tNowhere\tENA\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                freeze_block(path)


class FreezeBlockCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text("run_accession\tstation\tsource_route\n" + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "freeze_block.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_prints_freeze_block(self) -> None:
        result = self._run_cli("ERR1\tRFormosa\tENA\nERR2\tBanyuls\tENA\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("- RFormosa: 1 runs", result.stdout)
        self.assertIn("- HCMR-1: 0 runs", result.stdout)
        self.assertIn("- total_runs: 2", result.stdout)
        self.assertIn("- checker: PASS", result.stdout)

    def test_cli_invalid_table_fails(self) -> None:
        result = self._run_cli("ERR1\tNowhere\tENA\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class FreezeZeroStationTests(unittest.TestCase):
    def test_absent_stations_are_listed_with_zero_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\tRFormosa\tENA\nERR2\tRFormosa\tENA\n",
                encoding="utf-8",
            )
            self.assertEqual(
                freeze_block(path),
                "## Freeze record (from validated run table)\n"
                "\n"
                "- RFormosa: 2 runs\n"
                "- Banyuls: 0 runs\n"
                "- HCMR-1: 0 runs\n"
                "- total_runs: 2\n"
                "- checker: PASS\n",
            )


class FreezeBlockCliInvalidTests(unittest.TestCase):
    def test_cli_duplicate_accession_fails(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\tRFormosa\tENA\nERR1\tBanyuls\tENA\n",
                encoding="utf-8",
            )
            script = Path(__file__).resolve().parents[1] / "scripts" / "freeze_block.py"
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
