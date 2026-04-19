"""Show the generating-function structure behind the Atkin-Lehner multipliers.

For each integer-k pair (N, k), compute the q-expansion of the "Fricke eta quotient"

    F_N(q)  =  (eta(N*tau) / eta(tau))^k  /  q  =  prod(1-q^{Nm})^k / prod(1-q^m)^k

(that is, `(B/A)(q)` in the notation of our derivation), then display the first
6 coefficients. These are the "base multipliers": the chi_i multipliers c_i(k,N)
are specific linear combinations of F_N coefficients (with coefficients from
the Conway-Norton V^flat_n multiplicities).

Explicitly:

    c_2(k, N) = F_N_0 = 1
    c_3(k, N) = F_N_1 - 1                       (V^flat_2 contributes  1*chi_1 + 1*chi_2 + 1*chi_3)
    c_4(k, N) = F_N_2 - (2*c_2 + c_3 + c_3...)   from V^flat_3 multiplicities
    etc.

The formula for each c_i(k, N) is completely determined by:
  (1) the F_N coefficients (= (B/A) q-expansion), which depend on N and k
  (2) the V^flat_n multiplicities (from Conway-Norton, independent of class)
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from eta_products import phi_power, _mul, _invert_unit


def B_over_A(k: int, N: int, order: int) -> list[int]:
    """Return [c_0, c_1, ..., c_order] where sum c_n q^n = prod(1-q^{Nm})^k / prod(1-q^m)^k."""
    B = phi_power(k, N, order)
    A = phi_power(k, 1, order)
    inv_A = _invert_unit(A, order)
    return _mul(B, inv_A, order)


def main() -> None:
    pairs = [(2, 24), (3, 12), (4, 8), (5, 6), (7, 4), (13, 2)]

    print("'Base multiplier' coefficients (B/A)_n = coefficient of q^n in")
    print("prod(1-q^{Nm})^k / prod(1-q^m)^k, for each integer-k pair (N, k):")
    print()
    print(f"{'N':<4} {'k':<4} {'(B/A)_0':<10} {'(B/A)_1':<10} {'(B/A)_2':<10} {'(B/A)_3':<10} {'(B/A)_4':<12} {'(B/A)_5':<12}")
    print("-" * 80)

    for N, k in pairs:
        coeffs = B_over_A(k, N, 5)
        print(f"{N:<4} {k:<4} {coeffs[0]:<10} {coeffs[1]:<10} {coeffs[2]:<10} {coeffs[3]:<10} {coeffs[4]:<12} {coeffs[5]:<12}")

    print()
    print("Each chi_i multiplier c_i(k, N) is a specific linear combination of these coefficients,")
    print("with weights from Conway-Norton V^flat_n multiplicities:")
    print("  c_2 = F_0 = 1                                                        (from V^flat_1 = chi_1 + chi_2)")
    print("  c_3 = F_1 - 1                                                        (from V^flat_2 = chi_1 + chi_2 + chi_3)")
    print("  c_4 = F_2 - 2 - c_3 = F_2 - F_1 - 1                                  (from V^flat_3 = 2chi_1 + 2chi_2 + chi_3 + chi_4)")
    print("  c_6 = F_3 - 3 - 2*c_3 - c_4 = F_3 - F_2 - F_1 - 1 + 2*something_complex")
    print("  c_{5+7} = F_4 - ... (chi_5 and chi_7 appear together in V^flat_5)")
    print()
    print("The small-N 'corrections' to the closed-form polynomials in k arise simply because")
    print("(B/A)_n = (1/A)_n for N > n, but has extra terms B_N * (1/A)_{n-N} etc. for N <= n.")
    print()
    print("For N = 2, k = 24 the sequence (1, 24, 300, 2624, 18126, 105504, ...) is the q-expansion")
    print("of (eta(2 tau)/eta(tau))^24 * q^{-1}. This is a specific modular function on Gamma_0(2)")
    print("encoding the 'twist part' of T_{2A} - T_{2B}. Likely matches an OEIS sequence for")
    print("Fricke-eigenform coefficients at level 2 — not verified from here.")


if __name__ == "__main__":
    main()
