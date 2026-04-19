"""Verify the self-twist identity  T_{4B}(tau + 1/2) = -T_{4B}(tau).

Numerically: all coefficients of T_{4B} at even-grade q^n (for n >= 0) are zero,
so under tau -> tau + 1/2 (q -> -q) the series transforms as
    T_{4B}(tau + 1/2)_n = (-1)^n * T_{4B}(tau)_n.
For even n: T_{4B}_n = 0, so (-1)^n * 0 = 0 = T_{4B}_n. Identity vacuous.
For odd n: (-1)^n * T_{4B}_n = -T_{4B}_n.
For n = -1 (odd): (-1)^{-1} * T_{4B}_{-1} = -T_{4B}_{-1}.

So T_{4B}(tau + 1/2) has coefficients (0, 0, -T_{4B}_1, 0, -T_{4B}_3, ...) with
leading -q^{-1}. This equals -T_{4B}(tau) coefficient-by-coefficient.

Interpretation: T_{4B} is odd under the half-period involution, whereas T_{4A}
maps under the same involution to -T_{2B} (iteration 15). The two behaviors are
dual: T_{4B} is a "self-dual-to-itself" Hauptmodul under tau -> tau + 1/2,
while T_{4A} is paired with T_{2B}. This reflects the modular-group
difference: T_{4B} is a Hauptmodul for Gamma_0(4) (self-mapping under the
half-period), while T_{4A} is for Gamma_0(4)+.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from eta_products import compute_T_4B


def main() -> None:
    order = 20
    t4b = compute_T_4B(order)

    # Check: even-grade coefficients are all zero (for n >= 0).
    for n in range(0, order + 1, 2):
        if t4b[n] != 0:
            raise SystemExit(f"unexpected nonzero T_{{4B}}_{n} = {t4b[n]}")
    # Check: under q -> -q, T_{4B} -> -T_{4B} (via coefficient-by-coefficient).
    # Equivalent to: T_{4B}_n * ((-1)^n + 1) = 0 for n >= -1, i.e., either T_{4B}_n = 0 or n is odd.
    for n in range(-1, order + 1):
        coeff = t4b[n]
        if n % 2 == 0 and coeff != 0:
            raise SystemExit(f"T_{{4B}}_{n} = {coeff} for even n — breaks identity")

    print(f"Checked T_{{4B}}_n for n = -1..{order}:")
    print(f"  All coefficients at even n are 0.")
    print(f"  Odd-n coefficients: q^-1: {t4b[-1]}, q^1: {t4b[1]}, q^3: {t4b[3]}, q^5: {t4b[5]}, q^7: {t4b[7]}")
    print()
    print("Identity T_{4B}(tau + 1/2) = -T_{4B}(tau) holds through q^20.")


if __name__ == "__main__":
    main()
