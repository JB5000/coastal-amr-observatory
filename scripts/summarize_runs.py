#!/usr/bin/env python3
"""Summarise a coastal run table: runs per station.

Refuses to count an invalid table: the checker
(check_run_table.py) runs first and any problem raises ValueError
before counting. Prints run count per station plus the total —
the counts the freeze record states.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_run_table import check as _check_run_table

FROZEN_STATIONS = {"RFormosa", "Banyuls", "HCMR-1"}


def summarize(path: Path) -> dict[str, int]:
    problems = _check_run_table(path, FROZEN_STATIONS)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    counts = Counter((row.get("station") or "").strip() for row in rows)
    return dict(sorted(counts.items()))


def main() -> int:
    parser = argparse.ArgumentParser(description="Count runs per station in a coastal run table (TSV).")
    parser.add_argument("table", help="Run table TSV (validated first)")
    args = parser.parse_args()

    try:
        counts = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for station, count in counts.items():
        print(f"{station}: {count}")
    print(f"total: {sum(counts.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
