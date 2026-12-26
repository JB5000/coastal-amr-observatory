#!/usr/bin/env python3
"""Validate a MAG quality table against the MIMAG tiers (MAG_QUALITY.md).

Expects a TSV with mag_id, completeness, contamination, rrna_5s,
rrna_16s, rrna_23s, trna_count and tier. The tier column must
equal the tier computed from the numeric columns with the
published MIMAG thresholds; a mislabelled MAG fails here instead
of reaching the report.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = [
    "mag_id",
    "completeness",
    "contamination",
    "rrna_5s",
    "rrna_16s",
    "rrna_23s",
    "trna_count",
    "tier",
    "station",
]
TRUTHY = {"true", "yes", "1", "present", "y"}
TIERS = {"high", "medium", "low"}


def computed_tier(completeness: float, contamination: float, rrna_present: bool, trna_count: int) -> str:
    if completeness > 90 and contamination < 5 and rrna_present and trna_count >= 18:
        return "high"
    if completeness >= 50 and contamination < 10:
        return "medium"
    return "low"


def check(path: Path) -> list[str]:
    if not path.is_file():
        return [f"input file not found: {path}"]
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["MAG table has no data rows"]
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        mag_id = (row.get("mag_id") or "").strip()
        if not mag_id:
            problems.append(f"row {number}: empty mag_id")
        if mag_id in seen:
            problems.append(f"row {number}: duplicate mag_id {mag_id}")
        seen.add(mag_id)
        if not (row.get("station") or "").strip():
            problems.append(f"row {number}: empty station")
        try:
            completeness = float(row.get("completeness") or "")
            contamination = float(row.get("contamination") or "")
            trna_count = int(row.get("trna_count") or "")
        except ValueError:
            problems.append(f"row {number}: completeness/contamination/trna_count must be numeric")
            continue
        if not (0 <= completeness <= 100 and 0 <= contamination <= 100):
            problems.append(f"row {number}: completeness/contamination outside 0-100")
            continue
        if trna_count < 0:
            problems.append(f"row {number}: trna_count is negative")
            continue
        rrna_present = all(
            (row.get(column) or "").strip().lower() in TRUTHY
            for column in ("rrna_5s", "rrna_16s", "rrna_23s")
        )
        tier = (row.get("tier") or "").strip().lower()
        expected = computed_tier(completeness, contamination, rrna_present, trna_count)
        if tier not in TIERS:
            problems.append(f"row {number}: tier {tier!r} not in {sorted(TIERS)}")
        elif tier != expected:
            problems.append(f"row {number}: tier {tier!r} but MIMAG columns compute {expected!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a MAG quality TSV against MIMAG tiers.")
    parser.add_argument("table", help="MAG table TSV")
    args = parser.parse_args()

    problems = check(Path(args.table))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: every MAG tier matches its MIMAG columns.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
