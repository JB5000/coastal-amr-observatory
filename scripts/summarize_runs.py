#!/usr/bin/env python3
"""Summarise a validated coastal run table: runs per station.

Reads the TSV checked by check_run_table.py and prints the run
count per station plus the total — the counts the freeze record
states. Assumes the table already passed the checker.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path


def summarize(path: Path) -> dict[str, int]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    counts = Counter((row.get("station") or "").strip() for row in rows)
    return dict(sorted(counts.items()))


def main() -> int:
    parser = argparse.ArgumentParser(description="Count runs per station in a coastal run table (TSV).")
    parser.add_argument("table", help="Validated run table TSV")
    args = parser.parse_args()

    counts = summarize(Path(args.table))
    for station, count in counts.items():
        print(f"{station}: {count}")
    print(f"total: {sum(counts.values())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
