"""Width-2 McKay-Thompson series for Monster — concrete implementation based on
Dawsey-Ono 2019.

For a pair of Monster elements (g_1, g_2), the width-2 MKT series is

    T(2, (g_1, g_2); tau) = sum_n [sum_i m_i(n) * chi_i^{(2)}(g_1, g_2)] q^n

where chi_i^{(2)}(g_1, g_2) = chi_i(g_1)*chi_i(g_2) - chi_i(g_1*g_2).

For the Monster at fixed conjugacy-class pair (a, b), g_1*g_2 lands in a
mixture of classes c weighted by class-multiplication coefficients k_{a,b}^c.
We can compute T(2, ...) SUMMED over the class product:

    T_sum(2, a, b; tau)_n = sum_i m_i(n) * [chi_i(a) * chi_i(b)] - sum_c (k_{a,b}^c / class_size(c)) * T_c(tau)_n

Computing this for specific (a, b) gives a modular-form series, which per
Dawsey-Ono is itself modular.

Here: verify that the 1-character orthogonality formula we used in iter 33
is the r=1 case of Dawsey-Ono Theorem 1.2, and explicitly compute some
width-2 quantities.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    cens = gap["centralizer_orders"]
    dims = gap["irrep_dims"]
    M_order = cens[0]

    # ---- Verify Dawsey-Ono r=1 formula against our iter 33 approach ----
    # r=1 Multiplicity formula: M_i(tau) = (1/|G|) sum_g chi_i(g) * |[g]| * T_g(tau)
    #                                    = sum_g T_g(tau) * chi_i(g) / |C(g)|
    # where |[g]| = |G| / |C(g)|.
    # This is exactly the formula we used in iter 33/49.

    # Load V^flat_9 multiplicities (iter 48 derivation)
    V9 = {1: 12, 2: 23, 3: 16, 4: 14, 5: 8, 6: 12, 7: 7, 8: 7, 9: 3, 10: 2,
          11: 1, 12: 1, 15: 1}

    # Compute T_g_9 for all 194 classes
    T9 = []
    for g_idx in range(194):
        total = 0
        ok = True
        for i, m in V9.items():
            v = ct[i-1][g_idx]
            if not isinstance(v, int):
                ok = False; break
            total += m * v
        T9.append(total if ok else None)

    # Recover V9 via r=1 orthogonality formula
    print("Verifying Dawsey-Ono r=1 formula reproduces V^flat_9 exactly:")
    print(f"{'i':<4} {'m_i(9) derived':<16} {'m_i(9) stored':<16} {'match':<8}")
    for i in range(1, 16):
        numerator = Fraction(0)
        for g_idx in range(194):
            if T9[g_idx] is None:
                continue
            chi_i_g = ct[i-1][g_idx]
            if not isinstance(chi_i_g, int):
                continue
            numerator += Fraction(T9[g_idx] * chi_i_g, cens[g_idx])
        stored = V9.get(i, 0)
        match = numerator == stored
        print(f"{i:<4} {numerator!s:<16} {stored:<16} {match!s}")

    # ---- Compute a width-2 McKay-Thompson quantity ----
    # Dawsey-Ono Theorem 1.2 at r=2:
    #   M_i(tau) = dim(chi_i) / (2 |G|^2 (dim(chi_i)-1)) * sum_{g1,g2} chi_i^{(2)}(g1, g2) T(2, (g1, g2); tau)
    # So the new information is encoded in T(2, ...) across all pairs.

    # We illustrate by computing, for all Monster IRREPS chi_i, the
    # 2-character chi_i^{(2)}(g_1, g_2) at a specific pair (g_1, g_2) of class reps.
    # Choose (2A, 3A): Monster's 2A and 3A classes famously GENERATE M (Griess).
    # Product 2A * 3A lands in some specific distribution of classes; without class
    # multiplication constants from GAP, we can only compute chi_i(2a) * chi_i(3a)
    # and note that chi_i(2A*3A) is a specific weighted sum.

    idx_2a = names.index("2a")
    idx_3a = names.index("3a")
    print()
    print(f"{'i':<4} {'chi_i(2A)':<10} {'chi_i(3A)':<10} {'product (no g1g2 term)':<30}")
    for i in range(1, 16):
        a = ct[i-1][idx_2a]
        b = ct[i-1][idx_3a]
        if isinstance(a, int) and isinstance(b, int):
            print(f"{i:<4} {a:<10} {b:<10} {a*b:<30}")

    # The SECOND term - chi_i(g_1 g_2) - requires knowing where 2A*3A lands.
    # For Monster, GAP's class multiplication coefficients tell us:
    #   2a * 3a = {linear combination of classes}
    # The specific coefficients are available via ClassMultiplicationCoefficient(ct, 2a, 3a, c).
    # Without computing those, we can note: chi_i^(2)(2a, 3a) = chi_i(2A) chi_i(3A) - <chi_i on class product>.
    # This is ALWAYS a specific integer (2-character) for each i.

    print()
    print("Note: to complete width-2 we need class-multiplication coefficients k_{2a,3a}^c")
    print("from GAP (ClassMultiplicationCoefficient). Each pair gives ONE new T(2, ...) value.")


if __name__ == "__main__":
    main()
