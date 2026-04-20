"""Verify every chi_i(g) value we derived via moonshine bootstrap matches
GAP's authoritative Monster character table. Detect any mislabeled classes.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"
BOOT_FILE = ROOT / "data" / "character_values_bootstrap.json"


# Our naming to GAP naming.
OUR_TO_GAP = {
    "2A": "2a",
    "2B": "2b",
    "3A": "3a",
    "3B": "3b",
    "4A": "4a",
    "4B": "4c",   # <-- mislabeling discovered iter 31
    "5A": "5a",
    "5B": "5b",
    "7A": "7a",
    "7B": "7b",
    "13A": "13a",
    "13B": "13b",
}


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    boot = json.loads(BOOT_FILE.read_text())["classes"]

    print("Cross-checking bootstrap values against GAP character table:")
    print(f"{'our-class':<8} {'GAP-class':<10} {'irrep':<6} {'our':<14} {'GAP':<14} {'match':<8}")
    print("-" * 65)

    mismatches = []
    for our_cls, gap_cls in OUR_TO_GAP.items():
        gap_idx = names.index(gap_cls)
        for i_str, our_val in boot[our_cls]["derived"].items():
            i = int(i_str)
            gap_val = ct[i - 1][gap_idx]
            status = "OK" if our_val == gap_val else "MISMATCH"
            if our_val != gap_val:
                mismatches.append((our_cls, gap_cls, i, our_val, gap_val))
            print(f"{our_cls:<8} {gap_cls:<10} chi_{i:<2} {our_val:<14} {gap_val!s:<14} {status:<8}")

    print()
    if mismatches:
        print(f"Mismatches: {len(mismatches)}")
        for our_cls, gap_cls, i, ours, gap in mismatches:
            print(f"  {our_cls} (= {gap_cls}), chi_{i}: ours={ours}, GAP={gap}")
    else:
        print(f"All {sum(len(boot[c]['derived']) for c in OUR_TO_GAP)} derived character values match GAP exactly.")


if __name__ == "__main__":
    main()
