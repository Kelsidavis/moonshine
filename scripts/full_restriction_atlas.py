"""Build the full Monster restriction-coverage atlas: one row per class, with
  - class name
  - element order
  - centralizer size
  - |V(g)| = number of distinct integer chi-values on g
  - V(g) itself (the full value set, when small)

Writes a CSV summary of all 194 classes. Flags classes where chi-values land in
a particularly small signed-irrep set associated to a simple group.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"
OUT_CSV = ROOT / "data" / "monster_restriction_atlas.csv"


# Groups whose signed-irrep-dim sets we can check V(g) against.
GROUP_DIM_SETS = {
    "trivial":   {0, 1, -1},
    "C_p":       {0, 1, -1},      # cyclic abelian, 1-dim irreps only (signed ± 1)
    "S_3":       {0, 1, -1, 2, -2},
    "S_4":       {0, 1, -1, 2, -2, 3, -3},
    "A_5":       {0, 1, -1, 3, -3, 4, -4, 5, -5},
    "L_2(7)":    {0, 1, -1, 3, -3, 6, -6, 7, -7, 8, -8},
    "M_12":      {0, 1, -1, 11, -11, 16, -16, 45, -45, 54, -54, 55, -55, 66, -66, 99, -99, 120, -120, 144, -144, 176, -176},
    # Larger groups' sets omitted — would need complete irrep lists.
}


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    orders = gap["orders"]
    cens = gap["centralizer_orders"]

    with OUT_CSV.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["class", "order", "centralizer_size", "V_size", "V_size_is_minimal", "best_fit_group", "V_set (if small)"])

        for g_idx, g_name in enumerate(names):
            vals = set()
            for i in range(194):
                v = ct[i][g_idx]
                if isinstance(v, int):
                    vals.add(v)

            v_size = len(vals)
            v_list_str = str(sorted(vals)) if v_size <= 15 else f"({v_size} values)"

            # Find smallest group whose signed-dim set contains V(g).
            best_fit = None
            for grp_name, dim_set in GROUP_DIM_SETS.items():
                if vals.issubset(dim_set):
                    if best_fit is None or len(dim_set) < len(GROUP_DIM_SETS[best_fit]):
                        best_fit = grp_name

            w.writerow([
                g_name,
                orders[g_idx],
                cens[g_idx],
                v_size,
                "yes" if v_size == 1 + 2 * (len(GROUP_DIM_SETS.get(best_fit, set())) // 2) else "",
                best_fit or "(>M_12)",
                v_list_str,
            ])

    print(f"Wrote {OUT_CSV}")

    # Summary counts
    from collections import Counter
    fits = Counter()
    for g_idx in range(194):
        vals = set()
        for i in range(194):
            v = ct[i][g_idx]
            if isinstance(v, int):
                vals.add(v)
        best_fit = "(>M_12)"
        for grp_name, dim_set in GROUP_DIM_SETS.items():
            if vals.issubset(dim_set):
                if best_fit == "(>M_12)" or len(dim_set) < len(GROUP_DIM_SETS[best_fit]):
                    best_fit = grp_name
        fits[best_fit] += 1

    print()
    print("Classes by best-fit signed-irrep-dim-set cover:")
    for grp, n in sorted(fits.items(), key=lambda kv: -kv[1]):
        print(f"  {grp}: {n} classes")


if __name__ == "__main__":
    main()
