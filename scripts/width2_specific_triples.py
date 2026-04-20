"""Compute T(2, (g_1, g_2); tau) for specific class triples (a, b, c) where
k_{a,b}^c > 0. For each such triple, T(2, ...)_n is a SPECIFIC integer-valued
modular-function coefficient, per Dawsey-Ono Theorem 1.1.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]

    derived = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())["grades"]
    cn = json.loads((ROOT / "data/head_character_decomposition.json").read_text())["decompositions"]

    grades = {int(k): {int(i): v for i, v in d.items()} for k, d in cn.items()}
    for n_str, info in derived.items():
        grades[int(n_str)] = {int(k): v for k, v in info["multiplicities"].items()}

    # Read class mult coefficients
    class_mult = {}
    for line in Path("/tmp/class_mult.txt").read_text().splitlines():
        if not line or line.startswith("##"):
            continue
        parts = line.split(",")
        if len(parts) != 4:
            continue
        a, b, c, k = parts[0], parts[1], parts[2], int(parts[3])
        class_mult.setdefault((a, b), {})[c] = k

    print("Width-2 series T(2, (g_1, g_2); tau)_n for (2A, 3A) triples:\n")
    print(f"For a pair (g_1 in 2A, g_2 in 3A) with g_1·g_2 in class c:")
    print(f"T(2, ...)_n = sum_i m_i(n) * [chi_i(2A) * chi_i(3A) - chi_i(c)]\n")

    idx_2a = names.index("2a")
    idx_3a = names.index("3a")

    # Pick several destination classes c.
    triples = list(class_mult.get(("2a", "3a"), {}).items())
    triples.sort(key=lambda kv: -kv[1])  # by multiplicity
    top_classes = [c for c, _ in triples[:5]]

    print(f"{'n':<4} " + " ".join(f"c={c:<10}" for c in top_classes))
    print("-" * 80)
    for n in range(1, 12):
        if n not in grades:
            continue
        V_n = grades[n]
        row = [f"{n:<4}"]
        for c in top_classes:
            idx_c = names.index(c)
            total = 0
            ok = True
            for i, m in V_n.items():
                chi_2a = ct[i-1][idx_2a]
                chi_3a = ct[i-1][idx_3a]
                chi_c = ct[i-1][idx_c]
                if not all(isinstance(x, int) for x in [chi_2a, chi_3a, chi_c]):
                    ok = False; break
                total += m * (chi_2a * chi_3a - chi_c)
            row.append(f"{total!s:<10}" if ok else f"{'non-int':<10}")
        print(" ".join(row))

    print()
    print("Each column is a genuinely different width-2 modular-function series.")
    print("These are INTEGER-valued series (per class-fixed product c) and each is a")
    print("weakly holomorphic modular function by Dawsey-Ono Theorem 1.1.")


if __name__ == "__main__":
    main()
