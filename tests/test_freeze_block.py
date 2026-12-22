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


if __name__ == "__main__":
    unittest.main()
