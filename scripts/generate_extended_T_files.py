"""Generate T_g files for classes found by extended eta-quotient search."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eta_products import phi_power, _mul, _invert_unit


def compute(exponents, levels, order=15):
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
    return {n: series[n + 1] + (const if n == 0 else 0) for n in range(-1, order + 1)}


# GAP name -> (exponents, levels)
NEW = {
    "9B":  ([3, -3], [1, 9]),
    "10C": ([2, 2, -2, -2], [1, 2, 5, 10]),
    "10D": ([-6, 6, 6, -6], [1, 2, 5, 10]),
    "10E": ([-2, 4, 2, -4], [1, 2, 5, 10]),
    "15B": ([2, -2, 2, -2], [1, 3, 5, 15]),
    "15C": ([-3, 3, 3, -3], [1, 3, 5, 15]),
    "15D": ([2, -2], [3, 15]),
    "18A": ([1, 1, -1, -1], [1, 2, 9, 18]),
    "18B": ([-2, -2, 4, 4, -2, -2], [1, 2, 3, 6, 9, 18]),
    "18C": ([-1, -1, 6, -2, -1, -1], [1, 2, 3, 6, 9, 18]),
    "18D": ([-1, 2, 1, -2], [1, 2, 9, 18]),
    "18E": ([-3, 3, 3, -3], [1, 2, 9, 18]),
    "8D":  ([4, -4], [2, 8]),
    "8E":  ([-4, 10, -2, -4], [1, 2, 4, 8]),
    "8F":  ([6, -6], [4, 8]),
}


def main():
    for name, (exps, lvls) in NEW.items():
        result = compute(exps, lvls, 15)
        formula_parts = []
        for e, l in zip(exps, lvls):
            if e != 0:
                formula_parts.append(f"eta({l}*tau)^{e}")
        payload = {
            "_comment": f"T_{{{name}}}(tau). Validated iter 65 by extended eta-quotient search + GAP.",
            "class": name,
            "_sources": [f"eta-quotient: {' * '.join(formula_parts)}"],
            "_computed_through": 15,
            "coefficients": {str(k): v for k, v in sorted(result.items())},
        }
        (ROOT / "data/mckay_thompson" / f"{name}.json").write_text(json.dumps(payload, indent=2))
        print(f"{name}: {[result[n] for n in range(-1, 10)]}")


if __name__ == "__main__":
    main()
