"""Extended eta-quotient search over additional level sets."""

from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eta_products import phi_power, _mul, _invert_unit


def compute(exponents, levels, order=10):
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


def search_level_set(levels, max_exp, d, target_sigs):
    """Search all integer exponents (a_1, ..., a_m) with |a_i| <= max_exp such that
    sum a_i = 0 and sum (a_i * l_i) = -24.
    """
    found = {}
    # Solve last two for consistency
    # a_m = -sum_{i<m} a_i  (weight)
    # After substitution: sum_{i<m} a_i * (l_i - l_m) = -24  (q-power)
    # For levels [l_1, ..., l_m]: loop over a_1..a_{m-2}, solve a_{m-1}, a_m.
    m = len(levels)
    if m < 2:
        return found
    R = range(-max_exp, max_exp + 1)

    for free in product(R, repeat=m - 2):
        # We have m-2 free vars. Two constraints. Solve remaining two.
        # Weight: sum a_i = 0  →  a_{m-1} + a_m = -sum(free)
        # q-power: sum a_i l_i = -24  →  a_{m-1} l_{m-1} + a_m l_m = -24 - sum(free_i l_i)
        rhs1 = -sum(free)
        rhs2 = -24 - sum(f * l for f, l in zip(free, levels[:-2]))
        # Solve: a_{m-1} + a_m = rhs1, l_{m-1} a_{m-1} + l_m a_m = rhs2
        # det = l_{m-1} - l_m (wait l_m - l_{m-1})
        lp, lq = levels[-2], levels[-1]
        det = lq - lp
        if det == 0:
            continue
        # From rhs1: a_m = rhs1 - a_{m-1}. Sub in rhs2: l_{m-1} a_{m-1} + l_m (rhs1 - a_{m-1}) = rhs2
        # (l_{m-1} - l_m) a_{m-1} = rhs2 - l_m rhs1
        # a_{m-1} = (rhs2 - l_m rhs1) / (l_{m-1} - l_m) = (rhs2 - lq * rhs1) / -det = (lq * rhs1 - rhs2) / det
        num = lq * rhs1 - rhs2
        if num % det != 0:
            continue
        aq = num // det  # a_{m-1}
        ap = rhs1 - aq  # a_m
        if abs(ap) > max_exp or abs(aq) > max_exp:
            continue
        exps = list(free) + [aq, ap]
        # Verify
        try:
            result = compute(exps, levels, 8)
        except Exception:
            continue
        sig = tuple(result[2:10])
        if sig in target_sigs:
            cls = target_sigs[sig]
            if cls not in found:
                found[cls] = (exps, levels)
    return found


def main():
    d = json.load(open(ROOT / "data/all_mckay_thompson_1_to_8.json"))
    target_sigs = {tuple(d[cls][str(n)] for n in range(1, 9)): cls for cls in d}

    all_found = {}
    for levels in [
        [1, 2, 4, 8],
        [1, 3, 9],
        [1, 2, 3, 6, 9, 18],
        [1, 3, 5, 15],
        [1, 5, 25],
        [1, 2, 5, 10],
        [1, 2, 5, 10, 20],
        [1, 7, 14, 49],
    ]:
        max_exp = 16 if len(levels) <= 4 else 10
        found = search_level_set(levels, max_exp, d, target_sigs)
        for cls, (exps, lvls) in found.items():
            if cls not in all_found:
                all_found[cls] = (exps, lvls)

    print(f"Total unique classes matched: {len(all_found)}")
    for cls, (exps, lvls) in sorted(all_found.items()):
        nonzero = [(e, l) for e, l in zip(exps, lvls) if e != 0]
        formula = " * ".join(f"eta({l}tau)^{e}" if e > 0 else f"eta({l}tau)^({e})" for e, l in nonzero)
        print(f"  {cls}: {formula}")


if __name__ == "__main__":
    main()
