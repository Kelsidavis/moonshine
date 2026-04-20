"""Tabulate chi_2 for all 15 supersingular primes (primes dividing |M|).

For each prime p, find the 'pA' class (smallest-order representative) and
examine chi_2(pA) = T_{pA}_1 - 1 as structural prediction.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"


# Known group minimal non-trivial complex irrep dimensions.
# Sporadics + relevant small classical/almost-simple groups.
# Source: ATLAS / Wikipedia / standard references.
SPORADIC_MIN_IRREP = {
    # Sporadic groups
    "M_11":   10,
    "M_12":   11,
    "M_22":   21,
    "M_23":   22,
    "M_24":   23,
    "J_1":    56,
    "J_2":    14,
    "J_3":    85,
    "J_4":    1333,
    "Co_1":   276,
    "Co_2":   23,
    "Co_3":   23,
    "Fi_22":  78,
    "Fi_23":  782,
    "Fi_24'": 8671,
    "HS":     22,
    "McL":    22,
    "He":     51,
    "Ru":     28,
    "Suz":    143,
    "O'N":    10944,
    "HN":     133,
    "Ly":     2480,
    "Th":     248,
    "B":      4371,
    "M":      196883,
    # Classical / almost-simple
    "L_3(3)": 12,
    "L_2(7)": 3,   # = PSL_2(F_7) = L_3(2); smallest non-triv is 3-dim
    "L_2(8)": 7,
    "L_2(11)": 5,
    "L_2(13)": 7,
    "L_2(17)": 9,
    "L_2(19)": 9,
    "A_5":    3,   # 3, 3, 4, 5
    "A_6":    5,
    "A_7":    6,
    "S_3":    2,
    "S_4":    2,   # 1, 1, 2, 3, 3
    "S_5":    4,
    "S_7":    6,
    "D_10":   2,
    "Frobenius_20":  4,  # order 20, irreps 1, 1, 1, 1, 4
}


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    orders = gap["orders"]
    cens = gap["centralizer_orders"]

    supersingular = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71]

    print("Happy Family pattern: chi_2(pA) across all 15 supersingular primes.")
    print(f"{'p':<4} {'pA':<6} {'chi_2':<8} {'|C(pA)|/p':<14} {'structural match':<50}")
    print("-" * 95)

    for p in supersingular:
        # Find all classes of order p, take the first (= "pA" in ATLAS convention).
        p_classes = [(i, names[i], cens[i]) for i in range(len(orders)) if orders[i] == p]
        if not p_classes:
            print(f"{p:<4} (no class of order {p})")
            continue
        # The first class of order p is "pA"; GAP lists them in the Atlas order.
        idx, name, cen = p_classes[0]
        chi2 = ct[1][idx]
        if not isinstance(chi2, int):
            print(f"{p:<4} {name:<6} {str(chi2):<14} {cen:<30} (non-integer)")
            continue

        # Find groups whose minimal non-triv irrep equals chi_2 OR chi_2+1.
        matches = []
        for grp, mindim in SPORADIC_MIN_IRREP.items():
            if mindim == chi2:
                matches.append(f"{grp}={mindim} (direct)")
            elif mindim == chi2 + 1:
                matches.append(f"{grp}={mindim} (off-by-1)")

        match_str = ", ".join(matches) if matches else "(no match yet)"
        cen_over_p = cen // p
        print(f"{p:<4} {name:<6} {chi2:<8} {cen_over_p:<14} {match_str:<50}")


if __name__ == "__main__":
    main()
