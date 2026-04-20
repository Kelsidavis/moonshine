"""Verify bootstrap character values match GAP character table.

In iter 30 (before GAP installation), we derived 60 Monster character
values chi_i(g) by moonshine self-consistency:
    T_g(n) = Σ m_i(n) chi_i(g)
gives an over-determined linear system for chi_i(g) when we know T_g(n)
(from eta-quotient) and m_i(n) (from Conway-Norton + derivation).

Once GAP was installed, we can verify these bootstrapped values match
the authoritative character table. This tests the entire derivation
chain pre-GAP.

Expected: 60 values, 0 fails.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    boot = json.loads((ROOT / "data/character_values_bootstrap.json").read_text())
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]

    # Conway-Norton to GAP naming
    cn_to_gap = {
        "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
        "4A": "4a", "4B": "4c", "4D": "4d",
        "5A": "5a", "5B": "5b",
        "6A": "6a", "6B": "6b", "6C": "6c", "6D": "6d", "6E": "6e", "6F": "6f",
        "7A": "7a", "7B": "7b",
        "8A": "8a", "8B": "8b", "8D": "8d", "8E": "8e", "8F": "8f",
        "9A": "9a", "9B": "9b",
        "10B": "10b", "10C": "10c", "10D": "10d", "10E": "10e",
        "12A": "12a", "12B": "12b",
        "13A": "13a", "13B": "13b",
        "14B": "14b", "14C": "14c",
        "15B": "15b", "15C": "15c", "15D": "15d",
    }

    checked = 0
    fails = 0
    for cls, data in boot["classes"].items():
        if cls not in cn_to_gap:
            continue
        idx = names.index(cn_to_gap[cls])
        for i_str, val in data.get("derived", {}).items():
            i = int(i_str) - 1
            gap_val = ct[i][idx]
            if not isinstance(gap_val, int):
                continue
            checked += 1
            if val != gap_val:
                fails += 1
                print(f"  FAIL: {cls}={cn_to_gap[cls]} chi_{i+1}: "
                      f"bootstrap={val}, GAP={gap_val}")

    print(f"Bootstrap vs GAP: {checked} values checked, {fails} fails")


if __name__ == "__main__":
    main()
