#!/usr/bin/env python3
"""Validate an AMR/mobile-element signal table (AMR_SIGNALS.md).

Checks the fixed columns, the signal_type vocabulary, non-empty
mag/contig/name/context_note on every row, and no duplicate
(mag, contig, type, name) signals.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["mag_id", "contig", "signal_type", "name", "context_note"]
TYPES = {"amr", "mobile_element"}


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
        return ["signal table has no data rows"]
    seen: set[tuple[str, str, str, str]] = set()
    for number, row in enumerate(rows, start=2):
        values = {c: (row.get(c) or "").strip() for c in REQUIRED}
        for column in REQUIRED:
            if not values[column]:
                problems.append(f"row {number}: empty {column}")
        if values["signal_type"] not in TYPES:
            problems.append(f"row {number}: signal_type {values['signal_type']!r} not in {sorted(TYPES)}")
        key = (values["mag_id"], values["contig"], values["signal_type"], values["name"])
        if key in seen:
            problems.append(f"row {number}: duplicate signal {key}")
        seen.add(key)
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an AMR/mobile-element signal table (TSV).")
    parser.add_argument("table", help="Signal table TSV")
    args = parser.parse_args()

    problems = check(Path(args.table))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: signal table satisfies the AMR_SIGNALS.md format.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
