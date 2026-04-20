"""Search eta-quotient formulas at level sets involving the 'hard' supersingular
primes: 11, 17, 19, 23, 29, 31 plus their multiples. Try to cover 11A, 22A,
14A/B/C, 21A-D, 23A/B, 26A/B, etc.
"""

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
        if e == 0: continue
        factor = phi_power(abs(e), l, N)
        if e > 0:
            series = _mul(series, factor, N)
        else:
            series = _mul(series, _invert_unit(factor, N), N)
    const = -series[1]
    return [series[n + 1] + (const if n == 0 else 0) for n in range(-1, order + 1)]


def search_level_set(levels, max_exp, target_sigs):
    found = {}
    m = len(levels)
    if m < 2:
        return found
    R = range(-max_exp, max_exp + 1)
    for free in product(R, repeat=m - 2):
        rhs1 = -sum(free)
        rhs2 = -24 - sum(f * l for f, l in zip(free, levels[:-2]))
        lp, lq = levels[-2], levels[-1]
        det = lq - lp
        if det == 0:
            continue
        num = lq * rhs1 - rhs2
        if num % det != 0:
            continue
        aq = num // det
        ap = rhs1 - aq
        if abs(ap) > max_exp or abs(aq) > max_exp:
            continue
        exps = list(free) + [aq, ap]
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
    LEVEL_SETS = [
        [1, 2, 11, 22],
        [1, 11, 22],
        [1, 2, 13, 26],
        [1, 13, 26],
        [1, 2, 17, 34],
        [1, 17, 34],
        [1, 2, 19, 38],
        [1, 19, 38],
        [1, 2, 23, 46],
        [1, 23, 46],
        [1, 2, 29, 58],
        [1, 2, 31, 62],
        [1, 2, 7, 14],
        [1, 7, 14],
        [1, 2, 3, 7, 21],
        [1, 3, 7, 21],
        [1, 7, 49],
        [1, 2, 7, 14, 28],
        [1, 4, 7, 28],
    ]
    for levels in LEVEL_SETS:
        max_exp = 16 if len(levels) <= 4 else 10
        found = search_level_set(levels, max_exp, target_sigs)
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
