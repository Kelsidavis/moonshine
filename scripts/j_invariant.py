"""Compute the q-expansion of the j-invariant from Eisenstein series.

j(tau) = E_4(tau)^3 / Delta(tau) = q^{-1} + 744 + 196884 q + 21493760 q^2 + ...

All arithmetic is over Z (integer coefficients); integrality of j is a theorem
(Atkin), and we assert it at each step as a sanity check.
"""

from __future__ import annotations

import json
from pathlib import Path


def divisor_power_sum(n: int, k: int) -> int:
    """sigma_k(n): sum of k-th powers of positive divisors of n."""
    total = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            total += i**k
            j = n // i
            if j != i:
                total += j**k
        i += 1
    return total


def eisenstein(k: int, order: int) -> list[int]:
    """Normalized Eisenstein series E_k as a list of coefficients for q^0..q^order.

    E_4 = 1 + 240 sum_{n>=1} sigma_3(n) q^n
    E_6 = 1 - 504 sum_{n>=1} sigma_5(n) q^n
    """
    coeffs = [0] * (order + 1)
    coeffs[0] = 1
    if k == 4:
        for n in range(1, order + 1):
            coeffs[n] = 240 * divisor_power_sum(n, 3)
    elif k == 6:
        for n in range(1, order + 1):
            coeffs[n] = -504 * divisor_power_sum(n, 5)
    else:
        raise NotImplementedError(f"E_{k} not implemented")
    return coeffs


def mul(a: list[int], b: list[int], order: int) -> list[int]:
    """Truncated product of two power series: coefficients for q^0..q^order."""
    out = [0] * (order + 1)
    for i in range(min(len(a), order + 1)):
        ai = a[i]
        if ai == 0:
            continue
        jmax = min(len(b), order + 1 - i)
        for j in range(jmax):
            out[i + j] += ai * b[j]
    return out


def invert_unit(a: list[int], order: int) -> list[int]:
    """Multiplicative inverse of a power series with a[0] = 1, truncated to q^order.

    Requires integer inverse (caller checks): computes via recursion
    inv[n] = -sum_{k=1..n} a[k] * inv[n-k].
    """
    if a[0] != 1:
        raise ValueError(f"leading coefficient must be 1, got {a[0]}")
    inv = [0] * (order + 1)
    inv[0] = 1
    for n in range(1, order + 1):
        s = 0
        for k in range(1, n + 1):
            if k < len(a):
                s += a[k] * inv[n - k]
        inv[n] = -s
    return inv


def cube(a: list[int], order: int) -> list[int]:
    return mul(mul(a, a, order), a, order)


def j_invariant(max_exponent: int) -> dict[int, int]:
    """Return {k: j_k} for k in [-1, max_exponent], where j = sum_k j_k q^k."""
    # (j*q) = E4^3 / d where d = Delta/q has d[0] = 1.
    # To reach q^{max_exponent+1} in (j*q) we need d and E4^3 to that order,
    # hence Delta to q^{max_exponent+2}, hence E4, E6 to q^{max_exponent+2}.
    N = max_exponent + 2
    e4 = eisenstein(4, N)
    e6 = eisenstein(6, N)
    e4_3 = cube(e4, N)
    e6_2 = mul(e6, e6, N)

    M = max_exponent + 1
    d = [0] * (M + 1)
    for n in range(M + 1):
        num = e4_3[n + 1] - e6_2[n + 1]
        if num % 1728 != 0:
            raise AssertionError(f"Delta coefficient non-integer at q^{n+1}")
        d[n] = num // 1728
    if d[0] != 1:
        raise AssertionError(f"Delta/q constant term should be 1, got {d[0]}")

    d_inv = invert_unit(d, M)
    jq = mul(e4_3[: M + 1], d_inv, M)
    return {k: jq[k + 1] for k in range(-1, max_exponent + 1)}


REFERENCE_HEAD = {
    -1: 1,
    0: 744,
    1: 196884,
    2: 21493760,
    3: 864299970,
    4: 20245856256,
    5: 333202640600,
    6: 4252023300096,
    7: 44656994071935,
    8: 401490886656000,
    9: 3176440229784420,
    10: 22567393309593600,
}


def main() -> None:
    order = 50
    coeffs = j_invariant(order)

    for k, expected in REFERENCE_HEAD.items():
        got = coeffs[k]
        if got != expected:
            raise SystemExit(f"MISMATCH at j_{k}: expected {expected}, got {got}")
        print(f"j_{{{k:>2}}} = {got}")
    print(f"\nVerified head through k={max(REFERENCE_HEAD)}; computed through k={order}.")

    out = Path(__file__).resolve().parent.parent / "data" / "j_coefficients.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({str(k): v for k, v in coeffs.items()}, indent=2))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
