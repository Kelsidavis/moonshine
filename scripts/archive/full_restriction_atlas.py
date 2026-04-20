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


def _signed(*dims: int) -> set:
    """Return {0, ±d for each d in dims}."""
    s = {0}
    for d in dims:
        s.add(d)
        s.add(-d)
    return s


# Groups whose signed-irrep-dim sets we can check V(g) against.
# For each group, include ALL distinct irrep dimensions.
GROUP_DIM_SETS = {
    "trivial":   _signed(1),
    "S_3":       _signed(1, 2),
    "D_5":       _signed(1, 2),            # same as S_3's dim set
    "S_4":       _signed(1, 2, 3),
    "A_4":       _signed(1, 3),
    "2.A_4":     _signed(1, 2, 3),
    "A_5":       _signed(1, 3, 4, 5),
    "2.A_5":     _signed(1, 2, 3, 4, 5, 6),  # SL_2(5), adds 2,4,6
    "S_5":       _signed(1, 4, 5, 6),
    "L_2(7)":    _signed(1, 3, 6, 7, 8),
    "2.L_2(7)":  _signed(1, 3, 4, 6, 7, 8),  # adds 4, 8 faithful
    "A_6":       _signed(1, 5, 8, 9, 10),
    "S_6":       _signed(1, 5, 9, 10, 16),
    "L_2(8)":    _signed(1, 7, 8, 9),
    "A_7":       _signed(1, 6, 10, 14, 15, 21, 35),
    "L_2(11)":   _signed(1, 5, 10, 11, 12),
    "L_2(13)":   _signed(1, 7, 12, 13, 14),
    "M_11":      _signed(1, 10, 11, 16, 44, 45, 55),
    "M_12":      _signed(1, 11, 16, 45, 54, 55, 66, 99, 120, 144, 176),
    "L_3(3)":    _signed(1, 12, 13, 16, 26, 27, 39),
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
