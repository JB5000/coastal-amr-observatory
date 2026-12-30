import subprocess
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


class CheckAmrSignalsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_amr_signals.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli("MAG1\tctg1\tamr\ttetA\tplasmid-like context\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: signal table satisfies the AMR_SIGNALS.md format.")

    def test_cli_bad_type_fails(self) -> None:
        result = self._run_cli("MAG1\tctg1\tother\tgeneX\tctx\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL:", result.stdout)
        self.assertIn("signal_type", result.stdout)



class CompositeKeyTests(unittest.TestCase):
    def test_same_signal_under_other_type_is_not_a_duplicate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\tctg1\tamr\tgeneX\tctx one\n"
                "MAG1\tctg1\tmobile_element\tgeneX\tctx one\n",
            )
            self.assertEqual(check(path), [])

    def test_context_note_is_not_part_of_the_duplicate_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\tctg1\tamr\tgeneX\tctx one\n"
                "MAG1\tctg1\tamr\tgeneX\ta different context\n",
            )
            problems = check(path)
            self.assertTrue(any("duplicate signal" in p for p in problems))

    def test_padded_mag_duplicates_after_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\tctg1\tamr\tgeneX\tctx\n"
                " MAG1 \tctg1\tamr\tgeneX\tctx\n",
            )
            problems = check(path)
            self.assertTrue(any("duplicate signal" in p for p in problems))


class SignalCaseAndEmptyTests(unittest.TestCase):
    def test_uppercase_signal_type_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MAG1\tctg1\tAMR\tgeneX\tctx\n")
            problems = check(path)
            self.assertTrue(any("signal_type 'AMR' not in" in p for p in problems))

    def test_header_only_table_has_no_data_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "")
            self.assertEqual(check(path), ["signal table has no data rows"])


if __name__ == "__main__":
    unittest.main()
