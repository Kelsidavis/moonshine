"""Extend the partial character table with chi_5 and chi_7 values from GAP,
and fix the labeling of what we previously called 4B (actually 4C in
Conway-Norton / GAP convention).

Outputs:
  - data/monster_character_partial.csv   (5 irreps × 13 classes, with 4B→4C relabel)
  - data/monster_character_rows.csv      (7 irreps × 13 classes — adds chi_5, chi_7)
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"
OUT_MAIN = ROOT / "data" / "monster_character_partial.csv"
OUT_EXT = ROOT / "data" / "monster_character_extended.csv"

# Our 13 classes with correct GAP/Conway-Norton labeling.
# Note: what we called "4B" in earlier iterations is really 4C (GAP 4c).
CLASS_LABELS = ["1A", "2A", "2B", "3A", "3B", "4A", "4C", "5A", "5B", "7A", "7B", "13A", "13B"]
CLASS_TO_GAP = {c: c.lower() for c in CLASS_LABELS}

IRREPS_MAIN = [1, 2, 3, 4, 6]  # what we bootstrapped
IRREPS_EXT = [1, 2, 3, 4, 5, 6, 7]  # + chi_5, chi_7 from GAP


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]

    # Main table (5 irreps × 13 classes)
    with OUT_MAIN.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["irrep", "dim"] + CLASS_LABELS)
        for i in IRREPS_MAIN:
            row = [f"chi_{i}", dims[i - 1]]
            for cls in CLASS_LABELS:
                gap_name = CLASS_TO_GAP[cls]
                gap_idx = names.index(gap_name)
                row.append(ct[i - 1][gap_idx])
            w.writerow(row)
    print(f"Wrote {OUT_MAIN}")

    # Extended table (7 irreps × 13 classes)
    with OUT_EXT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["irrep", "dim"] + CLASS_LABELS)
        for i in IRREPS_EXT:
            row = [f"chi_{i}", dims[i - 1]]
            for cls in CLASS_LABELS:
                gap_name = CLASS_TO_GAP[cls]
                gap_idx = names.index(gap_name)
                row.append(ct[i - 1][gap_idx])
            w.writerow(row)
    print(f"Wrote {OUT_EXT}")

    # Pretty print the extended table
    print()
    print("Extended partial Monster character table (chi_i(class), authoritative from GAP):")
    print()
    header = f"{'irrep':<8} {'dim':<16} " + "".join(f"{c:>14} " for c in CLASS_LABELS)
    print(header)
    print("-" * len(header))
    for i in IRREPS_EXT:
        row_vals = []
        for cls in CLASS_LABELS:
            gap_idx = names.index(CLASS_TO_GAP[cls])
            row_vals.append(ct[i - 1][gap_idx])
        print(f"chi_{i:<5} {dims[i-1]:<16} " + "".join(f"{v:>14} " for v in row_vals))


if __name__ == "__main__":
    main()
