import subprocess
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


class SummarizeSignalsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_signals.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_counts_including_zero_type(self) -> None:
        result = self._run_cli("MAG1\tctg1\tamr\ttetA\tplasmid-like\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["amr: 1", "mobile_element: 0", "mags: 1", "total: 1"],
        )

    def test_cli_invalid_table_fails(self) -> None:
        result = self._run_cli("MAG1\tctg1\tother\tgeneX\tctx\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class SummarizeSignalsToleranceTests(unittest.TestCase):
    HEADER = "mag_id\tcontig\tsignal_type\tname\tcontext_note\n"

    def test_padded_mag_and_type_count_under_clean_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signals.tsv"
            path.write_text(
                self.HEADER
                + "MAG1\tctg1\t amr \tgeneX\tctx\n"
                + " MAG1 \tctg2\tamr\tgeneY\tctx\n",
                encoding="utf-8",
            )
            self.assertEqual(
                summarize(path),
                {"by_type": {"amr": 2, "mobile_element": 0}, "mags": 1, "total": 2},
            )

    def test_crlf_signals_summarize(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signals.tsv"
            path.write_bytes(
                b"mag_id\tcontig\tsignal_type\tname\tcontext_note\r\n"
                b"MAG1\tctg1\tmobile_element\tIS1\tctx\r\n"
            )
            self.assertEqual(
                summarize(path),
                {"by_type": {"amr": 0, "mobile_element": 1}, "mags": 1, "total": 1},
            )


class ByTypeOrderTests(unittest.TestCase):
    def test_by_type_keeps_fixed_order_with_zero_fill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "signals.tsv"
            path.write_text(
                "mag_id\tcontig\tsignal_type\tname\tcontext_note\n"
                "MAG1\tctg1\tmobile_element\tIS1\tctx\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(list(summary["by_type"]), ["amr", "mobile_element"])
            self.assertEqual(summary["by_type"], {"amr": 0, "mobile_element": 1})


if __name__ == "__main__":
    unittest.main()
