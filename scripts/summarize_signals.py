#!/usr/bin/env python3
"""Count AMR/mobile-element signals by type in a validated table.

Refuses invalid input: check_amr_signals.py runs first and any
problem raises ValueError before counting. Prints counts per
signal_type, distinct MAGs carrying signals, and the total.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_amr_signals import check as _check_amr_signals

TYPES = ["amr", "mobile_element"]


def summarize(path: Path) -> dict:
    problems = _check_amr_signals(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    counts = Counter((row.get("signal_type") or "").strip() for row in rows)
    return {
        "by_type": {kind: counts.get(kind, 0) for kind in TYPES},
        "mags": len({(row.get("mag_id") or "").strip() for row in rows}),
        "total": len(rows),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Count AMR signals by type (validated first).")
    parser.add_argument("table", help="Signal table TSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for kind, count in summary["by_type"].items():
        print(f"{kind}: {count}")
    print(f"mags: {summary['mags']}")
    print(f"total: {summary['total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
