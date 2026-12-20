import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_runs import summarize


class SummarizeGuardTests(unittest.TestCase):
    def test_invalid_table_raises_instead_of_counting(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.tsv"
            path.write_text(
                "run_accession\tstation\tsource_route\n"
                "ERR1\tRFormosa\tENA\n"
                "ERR1\tBanyuls\tENA\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
