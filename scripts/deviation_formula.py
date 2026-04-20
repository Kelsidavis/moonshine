"""Explicit 'deviation formula' connecting (B/A)_n to k-colored partition counts.

Observation (iter 28):

    (B/A)_n  -  (k-colored partitions of n)  =  sum_{j >= 1, Nj <= n} B_{Nj} * p_k(n - Nj)

where:
  - p_k(m) is the number of k-colored partitions of m (= (1/A)_m)
  - B_{Nj} is the coefficient of q^{Nj} in B = prod_{m >= 1} (1 - q^{Nm})^k
  - A = prod_{m >= 1} (1 - q^m)^k

This is algebraically trivial (it's just the convolution definition of B/A written out)
but makes the structure of our Atkin-Lehner multipliers transparent:

  * For n < N, the sum is empty, so (B/A)_n = p_k(n) exactly. [iter 26-27 observation]
  * At n = N, the sum has one term: B_N * p_k(0) = -k * 1 = -k. [iter 27 observation]
  * At n = N+m for 0 <= m < N, the sum has one term: B_N * p_k(m) = -k * p_k(m).
  * Beyond n = 2N, multiple B_{Nj} contribute.

B coefficients themselves have a known form (Ramanujan-tau-like for k=24):

    prod_m (1 - q^{Nm})^k  =  prod_m (1 - y^m)^k  with  y = q^N.

So B_{Nj} equals the coefficient of y^j in prod(1-y^m)^k — classical Euler-like expansion.

For k = 24, this is exactly the Ramanujan tau function coefficients:
  (1, -24, 252, -1472, 4830, -6048, -16744, ...) — OEIS A000594.

So Monster moonshine's Atkin-Lehner multipliers at (N=2, k=24) involve Ramanujan tau values
of the Delta cusp form as correction terms — a direct connection between the Monster and
Ramanujan's 1916 computation.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from eta_products import phi_power, _mul, _invert_unit


def main() -> None:
    pairs = [(2, 24), (3, 12), (4, 8), (5, 6), (7, 4), (13, 2)]

    print("Verifying deviation formula:")
    print("  (B/A)_n - p_k(n)  =  sum over j >= 1 of  B_{Nj} * p_k(n - Nj)")
    print()

    for N, k in pairs:
        order = 4 * N  # go several N-periods deep
        A = phi_power(k, 1, order)
        B = phi_power(k, N, order)
        inv_A = _invert_unit(A, order)
        BA = _mul(B, inv_A, order)

        deviations = [BA[n] - inv_A[n] for n in range(order + 1)]

        print(f"N={N}, k={k}: B_{{N j}} for j=1..{order // N} = {[B[N * j] for j in range(1, order // N + 1)]}")
        print(f"   first {order + 1} deviations: {deviations}")
        # Reconstruct each deviation from the formula.
        for n in range(order + 1):
            reconstructed = sum(
                B[N * j] * inv_A[n - N * j]
                for j in range(1, n // N + 1)
            )
            if reconstructed != deviations[n]:
                print(f"   MISMATCH at n={n}: {reconstructed} vs {deviations[n]}")
                raise SystemExit(1)
        print(f"   all deviations match formula through q^{order}")
        print()

    print("Connection: for k = 24, the B_{Nj} coefficients are exactly the Ramanujan tau function")
    print("values (OEIS A000594), since prod(1-y^m)^{24} = y^{-1} * Delta(y).")
    print("So the Atkin-Lehner multiplier corrections at (N=2, k=24) directly involve Ramanujan tau.")


if __name__ == "__main__":
    main()
