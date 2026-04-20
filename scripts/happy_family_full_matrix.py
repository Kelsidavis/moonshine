"""Systematic structural-match check: for every supersingular prime p and every
Monster irrep chi_i (i = 2..8), compare chi_i(pA) against the library of
known group irrep dimensions. Highlight 'direct' or 'off-by-1' matches.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"


# Reference group irrep dimensions. Extended iter 35.
GROUP_IRREPS = {
    "B":       [1, 4371, 96255, 96256, 1139374, 9458750, 9550635, 10506240, 47696832],
    "Co_1":    [1, 276, 299, 1771, 8855, 17250, 27300, 37674, 80730, 94875],
    "Co_2":    [1, 23, 253, 275, 2024, 2277, 3520, 4025, 7084],
    "Co_3":    [1, 23, 230, 253, 275, 896, 2024, 2277, 3520],
    "Fi_22":   [1, 78, 429, 1001, 3080, 3003, 13650],
    "Fi_23":   [1, 782, 3588, 5083, 25806, 30888],
    "Fi_24'":  [1, 8671, 57477, 249458, 306306, 306305],
    "HN":      [1, 133, 760, 3344, 8778, 8910, 9405],
    "He":      [1, 51, 153, 680, 1275, 1920, 4080],
    "Th":      [1, 248, 4123, 27000, 27000, 30628],
    "HS":      [1, 22, 77, 154, 175, 231, 693, 770],
    "McL":     [1, 22, 231, 252, 896, 1750, 3520, 4500],
    "M_11":    [1, 10, 11, 16, 44, 45, 55],
    "M_12":    [1, 11, 11, 16, 45, 54, 55, 55, 66, 99, 120, 144, 176],
    "M_22":    [1, 21, 45, 55, 99, 154, 210, 231, 280, 385],
    "M_23":    [1, 22, 45, 230, 231, 231, 252, 253, 770, 896],
    "M_24":    [1, 23, 45, 45, 231, 252, 253, 483, 770, 770, 990, 990, 1035, 1035, 1035, 1771, 2024, 2277, 3312, 3520, 5313, 5544, 5796, 10395, 10395, 10395],
    "J_1":     [1, 56, 56, 76, 77, 77, 77, 120, 133, 133, 133, 209],
    "J_2":     [1, 14, 14, 21, 21, 36, 63, 70, 70, 90, 126, 160, 175, 189, 189, 224, 224, 288, 300, 336, 378],
    "Suz":     [1, 143, 364, 780, 1001, 3432, 3520, 5005, 5940],
    "Ru":      [1, 28, 28, 378, 378, 406, 783, 784],
    "Ly":      [1, 2480, 2480, 45694, 45694, 48174],
    "O'N":     [1, 10944, 13376, 25916, 26752],
    "L_3(3)":  [1, 12, 13, 16, 16, 26, 27, 39],
    "L_2(7)":  [1, 3, 3, 6, 7, 8],
    "L_2(8)":  [1, 7, 7, 7, 8, 9],
    "L_2(11)": [1, 5, 5, 10, 10, 11, 12],
    "L_2(13)": [1, 7, 7, 12, 12, 13, 14],
    "L_2(17)": [1, 9, 9, 16, 16, 17, 18],
    "L_2(19)": [1, 9, 9, 10, 10, 18, 18, 19, 20],
    "A_5":     [1, 3, 3, 4, 5],
    "A_6":     [1, 5, 5, 8, 8, 9, 10],
    "A_7":     [1, 6, 10, 14, 14, 15, 21, 35],
    "A_8":     [1, 7, 14, 20, 21, 21, 28, 35, 45, 56, 64, 70],
    "S_3":     [1, 1, 2],
    "S_4":     [1, 1, 2, 3, 3],
    "S_5":     [1, 1, 4, 4, 5, 5, 6],
    "S_7":     [1, 1, 6, 6, 14, 14, 15, 15, 20, 21, 21, 35, 35],
    "D_10":    [1, 1, 2, 2],
}


# Known centralizer-quotient groups for each supersingular-prime pA class.
# Source: Atlas of Finite Groups, Monster centralizer info.
PA_QUOTIENT = {
    2:  "B",
    3:  "Fi_24'",  # or Fi_23 for some irrep values
    5:  "HN",
    7:  "He",
    11: "M_12",
    13: "L_3(3)",
    17: "L_2(7)",
    19: "A_5",
    23: "L_2(7)",  # via 23:(7:3)? structurally A_5 or L_2(7)
    29: "S_3",
    31: "S_3",
    41: None,  # trivial
    47: None,
    59: None,
    71: None,
}


def classify(chi_val: int, dims: list[int]) -> list[str]:
    """Return match descriptions."""
    matches = []
    if chi_val in dims:
        matches.append(f"direct:{chi_val}")
    for d in dims:
        if chi_val == d - 1:
            matches.append(f"{d}-1")
        elif chi_val == d + 1:
            matches.append(f"{d}+1")
        elif chi_val == -d:
            matches.append(f"-{d}")
    return matches


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    orders = gap["orders"]

    supers = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71]

    print(f"Structural match: chi_i(pA) for i = 2..8 vs centralizer-quotient irrep dims.\n")
    print(f"{'p':<4} {'quot':<8} {'irrep':<6} {'chi_i':<10} {'matches':<50}")
    print("-" * 80)

    for p in supers:
        # Find pA
        idx = None
        for i, (nm, o) in enumerate(zip(names, orders)):
            if o == p:
                idx = i
                break
        if idx is None:
            continue

        quot = PA_QUOTIENT.get(p)
        if quot is None or quot not in GROUP_IRREPS:
            continue
        dims = GROUP_IRREPS[quot]

        for i in range(2, 9):
            chi = ct[i - 1][idx]
            if not isinstance(chi, int):
                print(f"{p:<4} {quot:<8} chi_{i}  non-int")
                continue
            matches = classify(chi, dims)
            match_str = ", ".join(matches) if matches else ""
            print(f"{p:<4} {quot:<8} chi_{i:<2} {chi:<10} {match_str:<50}")
        print()


if __name__ == "__main__":
    main()
