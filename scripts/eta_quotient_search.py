"""Brute-force search for eta-quotient formulas of the form
    prod_i eta(l_i * tau)^{a_i}
at levels l_i in {1, 2, 3, 4, 6, 12} with exponents a_i in small range.
Check which combinations have q-power -1 and weight 0, then compare their
coefficients against all Monster classes we have T_g values for.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eta_products import phi_power, _mul, _invert_unit


def compute_candidate(exponents, levels, order=10):
    N = order + 2
    series = [1] + [0] * N
    for e, l in zip(exponents, levels):
        if e == 0:
            continue
        factor = phi_power(abs(e), l, N)
        if e > 0:
            series = _mul(series, factor, N)
        else:
            series = _mul(series, _invert_unit(factor, N), N)
    const = -series[1]
    return [series[n + 1] + (const if n == 0 else 0) for n in range(-1, order + 1)]


def main():
    d = json.load(open(ROOT / "data/all_mckay_thompson_1_to_8.json"))
    gap_classes_targets = set(d.keys())

    # Signatures of known classes for fast lookup
    target_by_signature = {}
    for cls in gap_classes_targets:
        sig = tuple(d[cls][str(n)] for n in range(1, 9))
        target_by_signature[sig] = cls

    # Search over exponents for levels (1, 2, 3, 4, 6, 12)
    levels = [1, 2, 3, 4, 6, 12]
    max_exp = 12  # range [-12, 12]

    found = {}
    total_tested = 0
    # Parameterize via 4 free variables (2 constraints fix the rest)
    # But brute-forcing is simpler — iterate all small combos
    # To keep it tractable: fix level-1 exponent, level-12 exponent, and solve for others from constraints.

    # Actually the 2 constraints leave a 4-dim solution space.
    # Let me parameterize by (a_2, a_3, a_4, a_6) and solve for (a_1, a_12):
    # a_1 + a_2 + a_3 + a_4 + a_6 + a_12 = 0     (weight)
    # a_1 + 2 a_2 + 3 a_3 + 4 a_4 + 6 a_6 + 12 a_12 = -24  (q-power -1)
    # Subtract: a_2 + 2 a_3 + 3 a_4 + 5 a_6 + 11 a_12 = -24
    # So a_12 = (-24 - a_2 - 2 a_3 - 3 a_4 - 5 a_6) / 11 — must be integer
    # a_1 = -(a_2 + a_3 + a_4 + a_6 + a_12)

    R = range(-max_exp, max_exp + 1)
    for a2, a3, a4, a6 in product(R, repeat=4):
        # a_12 = (-24 - a2 - 2*a3 - 3*a4 - 5*a6) / 11
        num = -24 - a2 - 2 * a3 - 3 * a4 - 5 * a6
        if num % 11 != 0:
            continue
        a12 = num // 11
        if abs(a12) > max_exp:
            continue
        a1 = -(a2 + a3 + a4 + a6 + a12)
        if abs(a1) > max_exp:
            continue
        # Verify
        assert a1 + a2 + a3 + a4 + a6 + a12 == 0
        assert a1 + 2*a2 + 3*a3 + 4*a4 + 6*a6 + 12*a12 == -24

        exponents = [a1, a2, a3, a4, a6, a12]
        try:
            result = compute_candidate(exponents, levels, 8)
        except Exception:
            continue
        total_tested += 1
        sig = tuple(result[2:10])  # q^1..q^8
        if sig in target_by_signature:
            cls = target_by_signature[sig]
            if cls not in found:
                found[cls] = exponents

    print(f"Total candidates tested: {total_tested}")
    print(f"Classes matched: {len(found)}")
    for cls, exps in sorted(found.items(), key=lambda kv: (len(kv[0]), kv[0])):
        lvl_str = " ".join(f"{'+' if e > 0 else ''}{e}@{l}"
                           for e, l in zip(exps, levels) if e != 0)
        print(f"  {cls}: exponents {exps} → {lvl_str}")


if __name__ == "__main__":
    main()
