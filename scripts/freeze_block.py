#!/usr/bin/env python3
"""Emit the draft freeze-record block for the coastal run table.

Runs the checker and the station counter, then prints the count
lines the freeze record in DATASET_SELECTION.md will carry.
Refuses invalid tables (ValueError) instead of freezing them.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_run_table import check as _check_run_table
from summarize_runs import FROZEN_STATIONS, summarize as _summarize_runs

STATION_ORDER = ["RFormosa", "Banyuls", "HCMR-1"]


def freeze_block(path: Path) -> str:
    problems = _check_run_table(path, FROZEN_STATIONS)
    if problems:
        raise ValueError("; ".join(problems))
    counts = _summarize_runs(path)
    lines = ["## Freeze record (from validated run table)", ""]
    for station in STATION_ORDER:
        lines.append(f"- {station}: {counts.get(station, 0)} runs")
    lines.append(f"- total_runs: {sum(counts.values())}")
    lines.append("- checker: PASS")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the coastal freeze-record block from a run table.")
    parser.add_argument("table", help="Run table TSV (validated first)")
    args = parser.parse_args()

    try:
        print(freeze_block(Path(args.table)))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
