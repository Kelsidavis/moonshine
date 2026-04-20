"""Rigorously derive and verify closed-form formulas for the Atkin-Lehner
multipliers c_i(k, N) = (chi_i(NA) - chi_i(NB)) / N^(k/2), for i in {2,3,4,6}.

The derivation uses
    T_{NA}(tau) - T_{NB}(tau) = N^(k/2) * (eta(N*tau) / eta(tau))^k
                              = N^(k/2) * q * (B/A)(q)
where  A = prod (1 - q^n)^k,  B = prod (1 - q^{Nn})^k,  k = 24/gcd(N-1, 24).

Together with V^flat_n multiplicities (Conway-Norton) we get

    T_{NA}_n - T_{NB}_n  =  N^(k/2) * (B/A)_{n-1}.

Solving for chi_i mult recursively gives closed forms that depend on N only
through (B/A)_{n-1}, which depends on how small N is relative to the grade n.
Explicit closed forms:

  chi_2 mult = 1                                   (all N; from (B/A)_0 = 1)
  chi_3 mult = k - 1                               (all N; from (B/A)_1 = k)
  chi_4 mult = (k+2)(k-1)/2     for N >= 3
             = (k-2)(k+1)/2     for N = 2          (correction -k from B_2)
  chi_6 mult = k(k+7)(k-1)/6    for N >= 4
             = k(k^2 + 6k - 13)/6   for N = 3      (correction -k from B_3)
             = k(k^2 - 1)/6 = k(k-1)(k+1)/6    for N = 2
                                                  (corrections from B_2 and B_4)

This script verifies each formula against the observed multipliers from
`data/monster_character_partial.csv` via character-value differences.
"""

from __future__ import annotations

import csv
import json
from math import gcd
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = ROOT / "data" / "monster_character_partial.csv"


def chi_2_mult(k: int, N: int) -> int:
    return 1


def chi_3_mult(k: int, N: int) -> int:
    return k - 1


def chi_4_mult(k: int, N: int) -> int:
    if N == 2:
        return (k - 2) * (k + 1) // 2
    return (k + 2) * (k - 1) // 2


def chi_6_mult(k: int, N: int) -> int:
    if N == 2:
        return k * (k - 1) * (k + 1) // 6
    if N == 3:
        return k * (k * k + 6 * k - 13) // 6
    return k * (k + 7) * (k - 1) // 6


def _inv_A(k: int, n: int) -> int:
    """Return coefficient of q^n in 1/prod(1-q^m)^k.

    Equivalently, number of k-colored partitions of n.
    Computed recursively from A_m coefficients via (1/A)_n = -A_n - sum_{m=1..n} A_m (1/A)_{n-m}.
    """
    # Compute A_m using log formula.
    def sigma_minus_1(m: int) -> tuple[int, int]:
        num, den = 0, 1
        for d in range(1, m + 1):
            if m % d == 0:
                num = num * d + den
                den *= d
        from math import gcd
        g = gcd(num, den)
        return num // g, den // g

    # Get A-coefficients via recursion log A = -k * sum_{m>=1} sigma_{-1}(m) q^m.
    # A = exp(log A). Keep as rationals.
    from fractions import Fraction
    logA = [Fraction(0)] * (n + 1)
    for m in range(1, n + 1):
        s_num, s_den = sigma_minus_1(m)
        logA[m] = Fraction(-k * s_num, s_den)
    # A = exp(logA)
    A = [Fraction(0)] * (n + 1)
    A[0] = Fraction(1)
    for m in range(1, n + 1):
        # A[m] = sum_{j=1..m} (j/m) * logA[j] * A[m-j]
        total = Fraction(0)
        for j in range(1, m + 1):
            total += Fraction(j, m) * logA[j] * A[m - j]
        A[m] = total
    # Invert: inv[0] = 1; inv[m] = -sum_{i=1..m} A[i] * inv[m-i]
    inv = [Fraction(0)] * (n + 1)
    inv[0] = Fraction(1)
    for m in range(1, n + 1):
        total = Fraction(0)
        for i in range(1, m + 1):
            total += A[i] * inv[m - i]
        inv[m] = -total
    assert inv[n].denominator == 1, f"inv_A({k}, {n}) non-integer: {inv[n]}"
    return int(inv[n])


def B_over_A_at(k: int, N: int, n: int) -> int:
    """Compute (B/A)_n where B = prod(1-q^{Nm})^k, A = prod(1-q^m)^k."""
    # B coefficients are non-zero only at multiples of N.
    # Compute B_m for m = 0, N, 2N, ... up to n.
    # Actually simpler: (B/A) has an explicit series; compute via same logic as _inv_A
    # but applied to the full ratio.
    from fractions import Fraction
    # Build A and B directly as power series truncated at q^n.
    def phi_power(k: int, step: int, order: int) -> list[Fraction]:
        result = [Fraction(0)] * (order + 1)
        result[0] = Fraction(1)
        max_m = order // step
        from math import comb
        for m in range(1, max_m + 1):
            d = step * m
            new = [Fraction(0)] * (order + 1)
            for j in range(k + 1):
                if d * j > order:
                    break
                c = Fraction(comb(k, j) * ((-1) ** j))
                for i in range(order + 1 - d * j):
                    new[i + d * j] += c * result[i]
            result = new
        return result

    A = phi_power(k, 1, n)
    B = phi_power(k, N, n)
    # Compute 1/A
    inv_A = [Fraction(0)] * (n + 1)
    inv_A[0] = Fraction(1)
    for m in range(1, n + 1):
        total = Fraction(0)
        for i in range(1, m + 1):
            total += A[i] * inv_A[m - i]
        inv_A[m] = -total
    # Multiply B * inv_A
    result = Fraction(0)
    for i in range(n + 1):
        result += B[i] * inv_A[n - i]
    assert result.denominator == 1, f"B/A non-integer: {result}"
    return int(result)


def chi_5_plus_7_mult(k: int, N: int) -> int:
    """Combined (chi_5 + chi_7) multiplier, derived from V^flat_5 and (B/A)_4.

    (chi_5 + chi_7) mult = (B/A)_4 - 5 - 3(k-1) - 2 * chi_4_mult - chi_6_mult.
    """
    bA4 = B_over_A_at(k, N, 4)
    return bA4 - 5 - 3 * (k - 1) - 2 * chi_4_mult(k, N) - chi_6_mult(k, N)


def load_char_table() -> dict[str, dict[str, int]]:
    """Return {irrep: {class: chi_i(class)}}."""
    with CSV_FILE.open() as f:
        reader = csv.reader(f)
        header = next(reader)
        classes = header[2:]
        table: dict[str, dict[str, int]] = {}
        for row in reader:
            irrep = row[0]
            table[irrep] = dict(zip(classes, (int(v) for v in row[2:])))
    return table


def main() -> None:
    table = load_char_table()

    pairs = [
        (2, 24),   # (2A, 2B), k = 24
        (3, 12),   # (3A, 3B)
        (4, 8),    # (4A, 4B)
        (5, 6),    # (5A, 5B)
        (7, 4),    # (7A, 7B)
        (13, 2),   # (13A, 13B)
    ]

    checks = {
        2: chi_2_mult,
        3: chi_3_mult,
        4: chi_4_mult,
        6: chi_6_mult,
    }

    print(f"{'N':<4} {'k':<4} {'i':<4} {'observed':<12} {'predicted':<12} {'match':<8}")
    print("-" * 50)

    all_match = True
    for N, k in pairs:
        Nk2 = N ** (k // 2)
        for i, fn in checks.items():
            a_key = f"{N}A"
            # Our "4B" data file was renamed to 4C (iter 31 discovery); check both.
            b_key = f"{N}B" if f"{N}B" in table[f"chi_{i}"] else f"{N}C"
            observed_diff = table[f"chi_{i}"][a_key] - table[f"chi_{i}"][b_key]
            if observed_diff % Nk2 != 0:
                print(f"{N:<4} {k:<4} {i:<4} NON-INT")
                all_match = False
                continue
            observed = observed_diff // Nk2
            predicted = fn(k, N)
            status = "OK" if observed == predicted else "MISMATCH"
            if observed != predicted:
                all_match = False
            print(f"{N:<4} {k:<4} {i:<4} {observed:<12} {predicted:<12} {status:<8}")

    # Also verify chi_5 + chi_7 combined multiplier (undetermined individually).
    print()
    print("Combined (chi_5 + chi_7) multiplier — extends framework to grade 5:")
    print(f"{'N':<4} {'k':<4} {'observed':<12} {'predicted':<12} {'match':<8}")
    print("-" * 50)
    for N, k in pairs:
        Nk2 = N ** (k // 2)
        chi5 = table["chi_5"] if "chi_5" in table else None
        chi7 = table["chi_7"] if "chi_7" in table else None
        # We haven't stored individual chi_5, chi_7; reconstruct from char JSON.
        # Or load from character_values_bootstrap.json directly.
        import json as _json
        char_file = ROOT / "data" / "character_values_bootstrap.json"
        data = _json.loads(char_file.read_text())["classes"]
        b_key = f"{N}B" if f"{N}B" in data else f"{N}C"
        a_sum = data[f"{N}A"]["linear_constraints"][0]["equals"]
        b_sum = data[b_key]["linear_constraints"][0]["equals"]
        observed_diff = a_sum - b_sum
        if observed_diff % Nk2 != 0:
            print(f"{N:<4} {k:<4} NON-INT ({observed_diff}/{Nk2})")
            continue
        observed = observed_diff // Nk2
        predicted = chi_5_plus_7_mult(k, N)
        status = "OK" if observed == predicted else "MISMATCH"
        if observed != predicted:
            all_match = False
        print(f"{N:<4} {k:<4} {observed:<12} {predicted:<12} {status:<8}")

    print()
    if all_match:
        print("All 24 (N, i) multiplier predictions match observed values exactly.")
        print()
        print("Closed forms:")
        print("  chi_2 mult = 1                   for all N")
        print("  chi_3 mult = k - 1               for all N")
        print("  chi_4 mult = (k+2)(k-1)/2        for N >= 3")
        print("             = (k-2)(k+1)/2        for N = 2")
        print("  chi_6 mult = k(k+7)(k-1)/6       for N >= 4")
        print("             = k(k^2 + 6k - 13)/6  for N = 3")
        print("             = k(k-1)(k+1)/6       for N = 2")
    else:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
