"""Verify the identity  T_{4A}(tau) = -T_{2B}(tau + 1/2).

Under tau -> tau + 1/2, q = e^{2 pi i tau} transforms to -q. So if
  T_{2B}(tau) = sum_n a_n q^n,
then
  T_{2B}(tau + 1/2) = sum_n a_n (-q)^n = sum_n (-1)^n a_n q^n.

The identity T_{4A}(tau) = -T_{2B}(tau + 1/2) therefore reads

  coefficient of q^n in T_{4A}  =  -(-1)^n a_n  =  (-1)^{n+1} a_n  =  (-1)^{n-1} T_{2B}_n.

That is the "sign twist" T_{4A}_n = (-1)^{n-1} T_{2B}_n noted in iteration 13.

This script just re-derives T_{4A} and T_{2B} from eta-product formulas and
checks the equality coefficient-by-coefficient up to q^20.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from eta_products import compute_T_4A, compute_T_pB


def main() -> None:
    order = 20
    t4a = compute_T_4A(order)
    t2b = compute_T_pB(2, order)

    mismatches = []
    for n in range(-1, order + 1):
        lhs = t4a[n]
        # (-1)^{n-1} * t2b[n]  is the predicted value for t4a[n].
        sign = -1 if (n - 1) % 2 else 1
        rhs = sign * t2b[n]
        if lhs != rhs:
            mismatches.append((n, lhs, rhs))

    print(f"Checked T_{{4A}}_n vs (-1)^{{n-1}} T_{{2B}}_n for n = -1..{order}.")
    if mismatches:
        print("MISMATCHES:")
        for n, lhs, rhs in mismatches:
            print(f"  n={n}: T_{{4A}} = {lhs}, predicted = {rhs}")
        raise SystemExit(1)
    print("All coefficients match. Identity T_{4A}(tau) = -T_{2B}(tau + 1/2) holds through q^{order}.")
    print()
    print("Interpretation: this is the shift-by-1/2 symmetry connecting the Gamma_0(4)+")
    print("and Gamma_0(2) Hauptmoduln. It is the explicit form of the power-map")
    print("relationship (4A)^2 = 2B at the level of McKay-Thompson series.")


if __name__ == "__main__":
    main()
