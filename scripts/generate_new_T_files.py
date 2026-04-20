"""Generate T_g data files for all newly-found eta-quotient formulas
(iter 61 brute-force search).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eta_products import phi_power, _mul, _invert_unit


LEVELS = [1, 2, 3, 4, 6, 12]


def compute(exponents, order=15):
    N = order + 2
    series = [1] + [0] * N
    for e, l in zip(exponents, LEVELS):
        if e == 0:
            continue
        factor = phi_power(abs(e), l, N)
        if e > 0:
            series = _mul(series, factor, N)
        else:
            series = _mul(series, _invert_unit(factor, N), N)
    const = -series[1]
    return {n: series[n + 1] + (const if n == 0 else 0) for n in range(-1, order + 1)}


# Map of GAP class name to exponent tuple (a_1, a_2, a_3, a_4, a_6, a_12)
NEW_CLASSES = {
    "6C": (6, -6, 6, 0, -6, 0),
    "6D": (4, 4, -4, 0, -4, 0),
    "6E": (5, -1, 1, 0, -5, 0),
    "6F": (0, 0, 8, 0, -8, 0),
    "12A": (-6, 12, -6, -6, 12, -6),
    "12E": (2, 0, 2, -2, 0, -2),
    "12F": (0, -6, 0, 6, 6, -6),
    "12G": (0, 2, 0, 2, -2, -2),
    "12H": (-4, 0, 4, 4, 0, -4),
    "12I": (1, -3, -3, 2, 9, -6),
    "12J": (0, 0, 0, 0, 4, -4),
}


def main():
    for name, exps in NEW_CLASSES.items():
        result = compute(exps, 15)
        formula_parts = []
        for e, l in zip(exps, LEVELS):
            if e != 0:
                formula_parts.append(f"eta({l}*tau)^{e}")
        formula = " * ".join(formula_parts)
        payload = {
            "_comment": f"T_{{{name}}}(tau). Validated iter 61 by brute-force eta-quotient search + GAP comparison.",
            "class": name,
            "_sources": [f"eta-quotient: {formula} + moonshine normalization const"],
            "_computed_through": 15,
            "coefficients": {str(k): v for k, v in sorted(result.items())},
        }
        path = ROOT / "data/mckay_thompson" / f"{name}.json"
        path.write_text(json.dumps(payload, indent=2))
        print(f"{name}: first 10 = {[result[n] for n in range(-1, 10)]}")


if __name__ == "__main__":
    main()
