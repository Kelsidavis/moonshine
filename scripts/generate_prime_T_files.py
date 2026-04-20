"""Generate T_g files for prime-level classes found in iter 70."""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from eta_products import phi_power, _mul, _invert_unit

def compute(exponents, levels, order=15):
    N = order + 2
    series = [1] + [0] * N
    for e, l in zip(exponents, levels):
        if e == 0: continue
        f = phi_power(abs(e), l, N)
        series = _mul(series, f, N) if e > 0 else _mul(series, _invert_unit(f, N), N)
    const = -series[1]
    return {n: series[n + 1] + (const if n == 0 else 0) for n in range(-1, order + 1)}

NEW = {
    "14B": ([3, -3, 3, -3], [1, 2, 7, 14]),
    "14C": ([-4, 4, 4, -4], [1, 2, 7, 14]),
    "21B": ([1, 1, -1, -1], [1, 3, 7, 21]),
    "21D": ([-2, 2, 2, -2], [1, 3, 7, 21]),
    "22B": ([2, -2, 2, -2], [1, 2, 11, 22]),
    "26B": ([-2, 2, 2, -2], [1, 2, 13, 26]),
    "28C": ([1, -1, 1, -1], [1, 4, 7, 28]),
    "46B": ([1, -1, 1, -1], [1, 2, 23, 46]),
}

for name, (exps, lvls) in NEW.items():
    r = compute(exps, lvls, 15)
    formula = " * ".join(f"eta({l}tau)^{e}" for e, l in zip(exps, lvls) if e != 0)
    payload = {
        "_comment": f"T_{{{name}}}(tau). Validated iter 70 by eta-quotient search + GAP.",
        "class": name,
        "_sources": [f"eta-quotient: {formula}"],
        "_computed_through": 15,
        "coefficients": {str(k): v for k, v in sorted(r.items())},
    }
    (ROOT / "data/mckay_thompson" / f"{name}.json").write_text(json.dumps(payload, indent=2))
    print(f"{name}: {[r[n] for n in range(-1, 10)]}")
