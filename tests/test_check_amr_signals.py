import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_amr_signals import check

HEADER = "mag_id\tcontig\tsignal_type\tname\tcontext_note\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "signals.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckAmrSignalsTests(unittest.TestCase):
    def test_valid_rows_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MAG1\tctg1\tamr\ttetA\tplasmid-like context\nMAG1\tctg2\tmobile_element\tIS1\tisolated hit\n")
            self.assertEqual(check(path), [])

    def test_bad_type_missing_context_and_duplicate_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\tctg1\tother\tgeneX\t\n"
                "MAG1\tctg1\tother\tgeneX\tctx\n",
            )
            problems = check(path)
            self.assertTrue(any("signal_type" in p for p in problems))
            self.assertTrue(any("empty context_note" in p for p in problems))
            self.assertTrue(any("duplicate signal" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
