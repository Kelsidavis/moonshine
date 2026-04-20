"""Attempt to derive V^flat_12 via partial-orthogonality reconstruction.

Dawsey-Ono r=1: m_i(n) = sum_g chi_i(g) * T_g(tau)_n / |C(g)|.

We have T_g(tau)_12 for 21 classes (eta-quotient) + 4 "high-prime" mod-p
classes via the T_{pA}_n ≡ j_n mod p identity. That's 25 of 194 classes.

The idea: the orthogonality formula weights class g by 1/|C(g)|. Monster has
some classes with TINY |C(g)| (e.g., 71A with |C|=71) that dominate the sum.
If our 25 known classes cover enough of the "1/|C| mass", we might be close
to the true integer m_i(12) — close enough that rounding picks it out.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


# Our classes with independent T_g(tau)_12 values.
OUR_CLASSES = {
    "1a": "1A", "2a": "2A", "2b": "2B", "3a": "3A", "3b": "3B",
    "4a": "4A", "4c": "4B", "4d": "4D",
    "5a": "5A", "5b": "5B",
    "6a": "6A", "6b": "6B",
    "7a": "7A", "7b": "7B",
    "8a": "8A", "8b": "8B",
    "9a": "9A", "10b": "10B",
    "12b": "12B",
    "13a": "13A", "13b": "13B",
}


def j_mod_p_signed(j_n, p):
    r = j_n % p
    return r - p if r > p // 2 else r


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    cens = gap["centralizer_orders"]
    M_order = cens[0]
    j_c = json.loads((ROOT / "data/j_coefficients.json").read_text())

    n = 12
    j_n = j_c[str(n)]

    # Load T_g_12 for our 21 classes
    T = {"1a": j_n}  # T_{1A}_n = j_n exactly
    for gap_name, our_name in OUR_CLASSES.items():
        if our_name == "1A":
            continue
        path = ROOT / "data/mckay_thompson" / f"{our_name}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        v = data["coefficients"].get(str(n))
        if v is not None:
            T[gap_name] = v

    # Add mod-p exact values for the 4 "high" supersingular primes
    for gap_name, p in [("41a", 41), ("47a", 47), ("59a", 59), ("71a", 71)]:
        T[gap_name] = j_mod_p_signed(j_n, p)

    print(f"Known T_g_12 values for {len(T)} classes out of 194")

    # Total "1/|C|" weight coverage
    total_weight = sum(Fraction(1, cens[names.index(g)]) for g in T)
    all_weight = sum(Fraction(1, c) for c in cens)
    print(f"Coverage: {float(total_weight / all_weight):.6f} of total inverse-centralizer mass")
    # Note: actually sum_g 1/|C(g)| over all classes g = 194 / some average.
    # The "mass" here is about how much the partial sum captures.

    # Partial orthogonality reconstruction for each i:
    # m_i(n)_partial = sum_{known g} chi_i(g) * T[g] / |C(g)|
    print(f"\n{'i':<4} {'partial m_i(12)':<30} {'rounded':<12}")
    partial_m = {}
    for i in range(1, 25):
        total = Fraction(0)
        for gap_name, T_val in T.items():
            g_idx = names.index(gap_name)
            chi_i_g = ct[i-1][g_idx]
            if not isinstance(chi_i_g, int):
                continue
            total += Fraction(chi_i_g * T_val, cens[g_idx])
        partial_m[i] = total
        rounded = round(float(total))
        print(f"{i:<4} {float(total):<30.10g} {rounded:<12}")


if __name__ == "__main__":
    main()
