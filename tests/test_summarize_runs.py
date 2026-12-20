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


if __name__ == "__main__":
    unittest.main()
