import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_signals import summarize

HEADER = "mag_id\tcontig\tsignal_type\tname\tcontext_note\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "signals.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class SummarizeSignalsTests(unittest.TestCase):
    def test_counts_by_type_and_mags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\tctg1\tamr\ttetA\tplasmid-like\n"
                "MAG1\tctg2\tmobile_element\tIS1\tisolated hit\n"
                "MAG2\tctg1\tamr\tblaTEM\tchromosomal context\n",
            )
            self.assertEqual(
                summarize(path),
                {"by_type": {"amr": 2, "mobile_element": 1}, "mags": 2, "total": 3},
            )

    def test_bad_type_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MAG1\tctg1\tother\tgeneX\tctx\n")
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()
