#!/usr/bin/env python3
"""Validate the frozen coastal run table before any download.

The table is the selection record from DATASET_SELECTION.md as a
TSV: one row per run, with run_accession, station and
source_route. Exit 0 means the table can be frozen as-is; exit 1
prints every problem found. Nothing is downloaded by this script.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["run_accession", "station", "source_route"]
DEFAULT_STATIONS = "RFormosa,Banyuls,HCMR-1"


def check(path: Path, stations: set[str]) -> list[str]:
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
        return ["run table has no data rows"]
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        for column in REQUIRED:
            if not (row.get(column) or "").strip():
                problems.append(f"row {number}: empty {column}")
        accession = (row.get("run_accession") or "").strip()
        if accession in seen:
            problems.append(f"row {number}: duplicate run_accession {accession}")
        seen.add(accession)
        station = (row.get("station") or "").strip()
        if station and station not in stations:
            problems.append(f"row {number}: station {station!r} not in frozen stations {sorted(stations)}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a coastal run selection table (TSV).")
    parser.add_argument("table", help="TSV with run_accession, station, source_route columns")
    parser.add_argument("--stations", default=DEFAULT_STATIONS, help="Comma-separated allowed stations")
    args = parser.parse_args()

    stations = {s.strip() for s in args.stations.split(",") if s.strip()}
    problems = check(Path(args.table), stations)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: run table satisfies the frozen selection columns.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
