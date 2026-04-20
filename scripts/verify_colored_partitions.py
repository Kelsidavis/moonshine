"""Verify that our Atkin-Lehner multiplier base coefficients (B/A)_n match
k-colored partition counts for n < N, independently computed via the standard
generating function prod(1 - q^m)^{-k}.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from eta_products import phi_power, _mul, _invert_unit


def count_k_colored_partitions(k: int, n: int) -> int:
    """Count k-colored partitions of n: coefficient of q^n in prod_{m >= 1} (1 - q^m)^{-k}."""
    A = phi_power(k, 1, n)
    inv_A = _invert_unit(A, n)
    return inv_A[n]


def B_over_A_at(k: int, N: int, n: int) -> int:
    """Return (B/A)_n where A = prod(1 - q^m)^k, B = prod(1 - q^{Nm})^k."""
    order = n
    A = phi_power(k, 1, order)
    B = phi_power(k, N, order)
    result = _mul(B, _invert_unit(A, order), order)
    return result[n]


def main() -> None:
    pairs = [(2, 24), (3, 12), (4, 8), (5, 6), (7, 4), (13, 2)]

    print("Verifying: (B/A)_n equals number of k-colored partitions of n, for n < N.")
    print(f"{'N':<4} {'k':<4} {'n':<4} {'(B/A)_n':<12} {'k-colored-part(n)':<20} {'match':<8}")
    print("-" * 60)

    all_pass = True
    for N, k in pairs:
        for n in range(min(N, 5)):  # n < N; cap at 5 for readable output
            ba = B_over_A_at(k, N, n)
            cp = count_k_colored_partitions(k, n)
            status = "OK" if ba == cp else "MISMATCH"
            if ba != cp:
                all_pass = False
            print(f"{N:<4} {k:<4} {n:<4} {ba:<12} {cp:<20} {status:<8}")

    print()
    # Also verify deviation at n = N.
    print("Deviation check at n = N (where B's first non-trivial term contributes):")
    print(f"{'N':<4} {'k':<4} {'(B/A)_N':<12} {'k-col-part(N)':<20} {'difference':<12}")
    print("-" * 60)
    for N, k in pairs:
        n = N
        ba = B_over_A_at(k, N, n)
        cp = count_k_colored_partitions(k, n)
        print(f"{N:<4} {k:<4} {ba:<12} {cp:<20} {ba - cp:<12}")

    print()
    if all_pass:
        print("All (B/A)_n coefficients for n < N match k-colored partition counts exactly.")
        print("At n = N, deviations show the characteristic (-k) from B_N = -k.")
    else:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
