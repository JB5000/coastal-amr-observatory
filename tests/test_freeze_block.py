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



if __name__ == "__main__":
    unittest.main()
