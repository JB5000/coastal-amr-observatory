#!/usr/bin/env python3
"""Count MAGs by MIMAG tier in a validated MAG table.

Refuses invalid input: check_mag_table.py runs first and any
problem raises ValueError before counting. Prints counts in
tier order high, medium, low, plus the total.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_mag_table import check as _check_mag_table

TIER_ORDER = ["high", "medium", "low"]


def summarize(path: Path) -> dict[str, int]:
    problems = _check_mag_table(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    counts = Counter((row.get("tier") or "").strip().lower() for row in rows)
    result = {tier: counts.get(tier, 0) for tier in TIER_ORDER}
    result["total"] = len(rows)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Count MAGs by MIMAG tier (validated first).")
    parser.add_argument("table", help="MAG quality TSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.table))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for tier, count in summary.items():
        print(f"{tier}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
