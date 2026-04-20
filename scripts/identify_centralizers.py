"""For each Monster class g, compute S(g) = {|v| : v in V(g), v != 0},
which by the restriction-coverage theorem should EQUAL the centralizer-
quotient group's irrep-dim set (as a set of positive integers).

Then try to identify the centralizer-quotient group by matching S(g) against
a library of known group irrep-dim sets.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"


# Known group irrep-dim SETS (just positive dims, no signs/zero).
# The distinct non-zero values |v| in V(g) should equal this for some G.
IRREP_SETS = {
    "trivial":   {1},
    "C_n":       {1},
    "S_3":       {1, 2},
    "D_5":       {1, 2},
    "D_7":       {1, 2, 3},
    "A_4":       {1, 3},
    "2.A_4=SL_2(3)": {1, 2, 3},
    "S_4":       {1, 2, 3},
    "A_5":       {1, 3, 4, 5},
    "2.A_5=SL_2(5)": {1, 2, 3, 4, 5, 6},
    "S_5":       {1, 4, 5, 6},
    "A_6":       {1, 5, 8, 9, 10},
    "2.A_6":     {1, 3, 5, 6, 8, 9, 10, 15},
    "A_7":       {1, 6, 10, 14, 15, 21, 35},
    "2.A_7":     {1, 6, 10, 14, 15, 21, 35, 10, 14, 20, 36, 36, 84, 140},
    "S_7":       {1, 6, 14, 15, 20, 21, 35},
    "L_2(7)":    {1, 3, 6, 7, 8},
    "2.L_2(7)=SL_2(7)": {1, 3, 4, 6, 7, 8},
    "L_2(8)":    {1, 7, 8, 9},
    "L_2(11)":   {1, 5, 10, 11, 12},
    "L_2(13)":   {1, 7, 12, 13, 14},
    "L_2(16)":   {1, 15, 16, 17},
    "L_2(17)":   {1, 9, 16, 17, 18},
    "L_2(19)":   {1, 9, 10, 18, 19, 20},
    "L_2(23)":   {1, 11, 22, 23, 24},
    "L_2(25)":   {1, 13, 24, 25, 26},
    "L_3(2)=L_2(7)":  {1, 3, 6, 7, 8},
    "L_3(3)":    {1, 12, 13, 16, 26, 27, 39},
    "L_3(4)":    {1, 20, 35, 45, 63, 64},
    "M_11":      {1, 10, 11, 16, 44, 45, 55},
    "M_12":      {1, 11, 16, 45, 54, 55, 66, 99, 120, 144, 176},
    "M_22":      {1, 21, 45, 55, 99, 154, 210, 231, 280, 385},
    "He":        {1, 51, 153, 680, 1275, 1920, 4080},
    "HN":        {1, 133, 760, 3344, 8778, 8910, 9405, 35112, 65835, 267520, 270864, 365750, 374528, 374528, 653125, 718200},
    # many more; truncated for brevity
}


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    orders = gap["orders"]
    cens = gap["centralizer_orders"]

    print(f"{'class':<7} {'ord':<5} {'|cen|':<22} {'|S(g)|':<8} {'S(g) first values':<40} {'candidate groups':<40}")
    print("-" * 125)

    summary = {"exact_fit": 0, "subset": 0, "no_match": 0}
    per_class = []
    for g_idx, g_name in enumerate(names):
        S = set()
        for i in range(194):
            v = ct[i][g_idx]
            if isinstance(v, int) and v != 0:
                S.add(abs(v))

        S_sorted = sorted(S)
        s_preview = str(S_sorted[:8]) + (f"...({len(S_sorted)})" if len(S_sorted) > 8 else "")

        # Find groups matching exactly or being supersets of S.
        exact = [g for g, dims in IRREP_SETS.items() if dims == S]
        supers = [g for g, dims in IRREP_SETS.items() if S.issubset(dims) and dims != S]

        candidates = exact[:2] + ([f"⊆{s}" for s in supers[:1]] if not exact else [])
        candidates_str = ", ".join(candidates) if candidates else "(?)"

        cen_str = str(cens[g_idx])[:20]
        print(f"{g_name:<7} {orders[g_idx]:<5} {cen_str:<22} {len(S):<8} {s_preview:<40} {candidates_str:<40}")

        per_class.append((g_name, orders[g_idx], cens[g_idx], len(S), S_sorted, exact, supers))

        if exact:
            summary["exact_fit"] += 1
        elif supers:
            summary["subset"] += 1
        else:
            summary["no_match"] += 1

    print()
    print(f"Summary: exact fit={summary['exact_fit']}, subset of library group={summary['subset']}, no-match-in-library={summary['no_match']}")


if __name__ == "__main__":
    main()
