import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_mags import summarize

HEADER = "mag_id\tcompleteness\tcontamination\trrna_5s\trrna_16s\trrna_23s\ttrna_count\ttier\tstation\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "mags.tsv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class SummarizeMagsTests(unittest.TestCase):
    def test_counts_by_tier(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(
                tmp,
                "MAG1\t95\t3\ttrue\ttrue\ttrue\t20\thigh\tRFormosa\n"
                "MAG2\t70\t7\tfalse\tfalse\tfalse\t5\tmedium\tRFormosa\n"
                "MAG3\t60\t8\tfalse\tfalse\tfalse\t2\tmedium\tRFormosa\n"
                "MAG4\t30\t15\tfalse\tfalse\tfalse\t1\tlow\tRFormosa\n",
            )
            self.assertEqual(summarize(path), {"high": 1, "medium": 2, "low": 1, "total": 4})

    def test_mislabelled_tier_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MAG1\t70\t7\tfalse\tfalse\tfalse\t5\thigh\tRFormosa\n")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeMagsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_mags.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_tier_order_and_total(self) -> None:
        result = self._run_cli(
            "MAG1\t95\t3\ttrue\ttrue\ttrue\t20\thigh\tRFormosa\n"
            "MAG2\t70\t7\tfalse\tfalse\tfalse\t5\tmedium\tRFormosa\n"
            "MAG4\t30\t15\tfalse\tfalse\tfalse\t1\tlow\tRFormosa\n"
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            ["high: 1", "medium: 1", "low: 1", "total: 3"],
        )

    def test_cli_mislabelled_tier_fails(self) -> None:
        result = self._run_cli("MAG1\t70\t7\tfalse\tfalse\tfalse\t5\thigh\tRFormosa\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



if __name__ == "__main__":
    unittest.main()
