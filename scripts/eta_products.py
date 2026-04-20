"""Power-series arithmetic for eta-product expressions.

eta(tau) = q^{1/24} * prod_{n>=1} (1 - q^n).

Many Hauptmoduln in monstrous moonshine (for Gamma_0(p)+ with p in {2,3,5,7,13})
admit closed-form expressions as integer-coefficient eta quotients:

    T_{pA}(tau) = (eta(tau)/eta(p*tau))^k + p^(k/2) * (eta(p*tau)/eta(tau))^k + k

where k = 24/(p-1). The q^{k/24} fractional-power factors of eta cancel in the
ratio, leaving a power series with an integer-exponent leading term at q^{-1}.

Representation: coefficients of q^0, q^1, ..., q^order as a list[int]. Negative
q-powers are handled explicitly in callers (q^{-1} shift).
"""

from __future__ import annotations

from math import comb


def _mul(a: list[int], b: list[int], order: int) -> list[int]:
    out = [0] * (order + 1)
    for i in range(min(len(a), order + 1)):
        ai = a[i]
        if ai == 0:
            continue
        jmax = min(len(b), order + 1 - i)
        for j in range(jmax):
            out[i + j] += ai * b[j]
    return out


def _invert_unit(a: list[int], order: int) -> list[int]:
    if a[0] != 1:
        raise ValueError(f"need a[0] = 1, got {a[0]}")
    inv = [0] * (order + 1)
    inv[0] = 1
    for n in range(1, order + 1):
        s = 0
        for k in range(1, n + 1):
            if k < len(a):
                s += a[k] * inv[n - k]
        inv[n] = -s
    return inv


def phi_power(power: int, step: int, order: int) -> list[int]:
    """(prod_{n>=1} (1 - q^{step*n}))^power, as coefficients q^0 .. q^order.

    `power` may be positive or negative. For negative exponents we first
    compute the positive-exponent series then invert.
    """
    if power == 0:
        out = [0] * (order + 1)
        out[0] = 1
        return out
    if power < 0:
        return _invert_unit(phi_power(-power, step, order), order)

    # Multiply by (1 - q^{step*n})^power for n = 1, 2, ...
    result = [0] * (order + 1)
    result[0] = 1
    max_n = order // step
    for n in range(1, max_n + 1):
        d = step * n
        # (1 - q^d)^power = sum_{j=0..power} C(power, j) * (-1)^j * q^{d*j}
        new = [0] * (order + 1)
        for j in range(power + 1):
            if d * j > order:
                break
            coeff = comb(power, j) * (-1 if j % 2 else 1)
            for i in range(order + 1 - d * j):
                new[i + d * j] += coeff * result[i]
        result = new
    return result


def compute_T_pA(p: int, max_exponent: int) -> dict[int, int]:
    """Compute the McKay-Thompson series T_{pA}(tau) for p in {2,3,5,7,13}.

    Returns {m: coeff of q^m} for m in [-1, max_exponent].
    Uses the eta-quotient formula in the moonshine normalization (q^0 term = 0).

    Class pA corresponds to the Hauptmodul for Gamma_0(p)+, which is the
    normalizer-enlarged modular group (adding the Fricke involution).
    """
    if p not in (2, 3, 5, 7, 13):
        raise ValueError(f"formula only valid for p in 2,3,5,7,13; got {p}")
    k = 24 // (p - 1)
    assert 24 % (p - 1) == 0

    N = max_exponent + 2
    A = phi_power(k, 1, N)       # prod(1 - q^n)^k
    B = phi_power(k, p, N)       # prod(1 - q^{pn})^k
    A_over_B = _mul(A, _invert_unit(B, N), N)
    B_over_A = _mul(B, _invert_unit(A, N), N)

    mult = p ** (k // 2)
    const = k

    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        term_X = A_over_B[m + 1] if 0 <= m + 1 <= N else 0
        term_Y = mult * B_over_A[m - 1] if m - 1 >= 0 and m - 1 <= N else 0
        term_C = const if m == 0 else 0
        out[m] = term_X + term_Y + term_C
    return out


def compute_T_4A(max_exponent: int) -> dict[int, int]:
    """Compute T_{4A}(tau), the Hauptmodul for Gamma_0(4)+.

    Formula (derivation: Conway-Norton convention, using the level-4 analog of
    the prime case with k = 24/gcd(N-1, 24) = 8 and Fricke coefficient N^(k/2) = 256):

        T_{4A}(tau) = (eta(tau)/eta(4*tau))^8 + 256 * (eta(4*tau)/eta(tau))^8 + 8

    Cross-check: T_{4A}_1 = 276 should equal T_{2B}_1, since (4A)^2 = 2B and the
    grade-1 moonshine character often coincides for power-related classes. This
    matches Conway-Norton Table 3.
    """
    k = 8
    N_order = max_exponent + 2
    A = phi_power(k, 1, N_order)
    B = phi_power(k, 4, N_order)
    A_over_B = _mul(A, _invert_unit(B, N_order), N_order)
    B_over_A = _mul(B, _invert_unit(A, N_order), N_order)

    mult = 4 ** (k // 2)  # 256
    const = k  # 8

    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        term_X = A_over_B[m + 1] if 0 <= m + 1 <= N_order else 0
        term_Y = mult * B_over_A[m - 1] if m - 1 >= 0 and m - 1 <= N_order else 0
        term_C = const if m == 0 else 0
        out[m] = term_X + term_Y + term_C
    return out


def compute_T_4B(max_exponent: int) -> dict[int, int]:
    """T_{4B}(tau), the Hauptmodul for Gamma_0(4) (no Fricke involution).

        T_{4B}(tau) = (eta(tau)/eta(4*tau))^8 + 8
    """
    k = 8
    N_order = max_exponent + 2
    A = phi_power(k, 1, N_order)
    B = phi_power(k, 4, N_order)
    A_over_B = _mul(A, _invert_unit(B, N_order), N_order)

    const = k

    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        term_X = A_over_B[m + 1] if 0 <= m + 1 <= N_order else 0
        term_C = const if m == 0 else 0
        out[m] = term_X + term_C
    return out


def compute_T_12B(max_exponent: int) -> dict[int, int]:
    """T_{12B}(tau). Validated iter 56.
    Formula: (eta(tau)*eta(4*tau)*eta(6*tau) / (eta(2*tau)*eta(3*tau)*eta(12*tau)))^4 + const.
    First: 6, -4, -3, 12, -8, -12, 30, -20."""
    N_order = max_exponent + 2
    num = _mul(_mul(phi_power(4, 1, N_order), phi_power(4, 4, N_order), N_order), phi_power(4, 6, N_order), N_order)
    den = _mul(_mul(phi_power(4, 2, N_order), phi_power(4, 3, N_order), N_order), phi_power(4, 12, N_order), N_order)
    ratio = _mul(num, _invert_unit(den, N_order), N_order)
    const = -ratio[1]
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        val = ratio[m + 1] if 0 <= m + 1 <= N_order else 0
        if m == 0: val += const
        out[m] = val
    return out


def compute_T_8A(max_exponent: int) -> dict[int, int]:
    """T_{8A}(tau). Validated iter 55 against GAP. Fricke-symmetric.
    Formula: (eta(2*tau)*eta(4*tau)/(eta(tau)*eta(8*tau)))^8 + const.
    First: 36, 128, 386, 1024, 2488, 5632, 12031, 24576.
    """
    N_order = max_exponent + 2
    num = _mul(phi_power(8, 2, N_order), phi_power(8, 4, N_order), N_order)
    den = _mul(phi_power(8, 1, N_order), phi_power(8, 8, N_order), N_order)
    ratio = _mul(num, _invert_unit(den, N_order), N_order)
    const = -ratio[1]
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        val = ratio[m + 1] if 0 <= m + 1 <= N_order else 0
        if m == 0:
            val += const
        out[m] = val
    return out


def compute_T_4D(max_exponent: int) -> dict[int, int]:
    """T_{4D}(tau). Validated iter 55. Formula: (eta(2*tau)/eta(4*tau))^12 + const."""
    N_order = max_exponent + 2
    num = phi_power(12, 2, N_order)
    den = phi_power(12, 4, N_order)
    ratio = _mul(num, _invert_unit(den, N_order), N_order)
    const = -ratio[1]
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        val = ratio[m + 1] if 0 <= m + 1 <= N_order else 0
        if m == 0:
            val += const
        out[m] = val
    return out


def compute_T_6A(max_exponent: int) -> dict[int, int]:
    """T_{6A}(tau), Gamma_0(6)+ Hauptmodul. Validated iter 53.

    Fricke-symmetric form: T_{6A} = X + X^{-1} - 12, where
    X = (eta(2*tau)*eta(3*tau)/(eta(tau)*eta(6*tau)))^{12}.
    First coefficients: 79, 352, 1431, 4160, 13015, ...
    """
    N_order = max_exponent + 2
    # X = q^{-1} * (num_X / den_X), with leading q^{-1} coefficient 1.
    num_X = _mul(phi_power(12, 2, N_order), phi_power(12, 3, N_order), N_order)
    den_X = _mul(phi_power(12, 1, N_order), phi_power(12, 6, N_order), N_order)
    X_series = _mul(num_X, _invert_unit(den_X, N_order), N_order)
    # X_inv = q * (num_Xinv / den_Xinv), with leading q coefficient 1.
    Xinv_series = _mul(den_X, _invert_unit(num_X, N_order), N_order)
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        # X at q^m = X_series[m+1]; X^{-1} at q^m for m>=1: Xinv_series[m-1].
        X_m = X_series[m + 1] if 0 <= m + 1 <= N_order else 0
        Xinv_m = Xinv_series[m - 1] if m >= 1 and m - 1 <= N_order else 0
        const = -12 if m == 0 else 0
        out[m] = X_m + Xinv_m + const
    return out


def compute_T_12A(max_exponent: int) -> dict[int, int]:
    """T_{12A}(tau), Gamma_0(12)+ Hauptmodul. Validated iter 56.

    X = (eta(3*tau)*eta(4*tau)/(eta(tau)*eta(12*tau)))^4.
    T_{12A} = X + X^{-1} − const. First: 15, 32, 87, 192, 343, 672, ...
    """
    N_order = max_exponent + 2
    num_X = _mul(phi_power(4, 3, N_order), phi_power(4, 4, N_order), N_order)
    den_X = _mul(phi_power(4, 1, N_order), phi_power(4, 12, N_order), N_order)
    X = _mul(num_X, _invert_unit(den_X, N_order), N_order)
    Xi = _mul(den_X, _invert_unit(num_X, N_order), N_order)
    raw: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        X_m = X[m + 1] if 0 <= m + 1 <= N_order else 0
        Xi_m = Xi[m - 1] if m >= 1 and m - 1 <= N_order else 0
        raw[m] = X_m + Xi_m
    const = -raw[0]
    return {m: v + (const if m == 0 else 0) for m, v in raw.items()}


def compute_T_10A(max_exponent: int) -> dict[int, int]:
    """T_{10A}(tau), Gamma_0(10)+ Hauptmodul. Validated iter 55.

    Fricke-symmetric: T_{10A} = X + X^{-1} - X_at_q0, where
    X = (eta(2*tau)*eta(5*tau)/(eta(tau)*eta(10*tau)))^6. First: 22, 56, 177, 352, ...
    """
    N_order = max_exponent + 2
    num_X = _mul(phi_power(6, 2, N_order), phi_power(6, 5, N_order), N_order)
    den_X = _mul(phi_power(6, 1, N_order), phi_power(6, 10, N_order), N_order)
    X_series = _mul(num_X, _invert_unit(den_X, N_order), N_order)
    Xinv_series = _mul(den_X, _invert_unit(num_X, N_order), N_order)
    raw: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        X_m = X_series[m + 1] if 0 <= m + 1 <= N_order else 0
        Xinv_m = Xinv_series[m - 1] if m >= 1 and m - 1 <= N_order else 0
        raw[m] = X_m + Xinv_m
    const = -raw[0]
    return {m: v + (const if m == 0 else 0) for m, v in raw.items()}


def compute_T_10B(max_exponent: int) -> dict[int, int]:
    """T_{10B}(tau). Validated iter 51. Formula: (eta(tau)*eta(5tau)/(eta(2tau)*eta(10tau)))^4 + const."""
    N_order = max_exponent + 2
    num = _mul(phi_power(4, 1, N_order), phi_power(4, 5, N_order), N_order)
    den = _mul(phi_power(4, 2, N_order), phi_power(4, 10, N_order), N_order)
    ratio = _mul(num, _invert_unit(den, N_order), N_order)
    const = -ratio[1]
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        val = ratio[m + 1] if 0 <= m + 1 <= N_order else 0
        if m == 0:
            val += const
        out[m] = val
    return out


def compute_T_8B(max_exponent: int) -> dict[int, int]:
    """Compute T_{8B}(tau). Validated iter 51 by exact match against GAP.

    Formula: (eta(4*tau)^2 / (eta(2*tau) * eta(8*tau)))^{12}, zeroed at q^0.
    First coefficients: 12, 0, 66, 0, 232, 0, 639, 0, 1596, ... (all even n are 0).
    """
    N_order = max_exponent + 2
    num = phi_power(24, 4, N_order)
    den1 = phi_power(12, 2, N_order)
    den2 = phi_power(12, 8, N_order)
    den = _mul(den1, den2, N_order)
    ratio = _mul(num, _invert_unit(den, N_order), N_order)
    const = -ratio[1]
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        val = ratio[m + 1] if 0 <= m + 1 <= N_order else 0
        if m == 0:
            val += const
        out[m] = val
    return out


def compute_T_6B(max_exponent: int) -> dict[int, int]:
    """Compute T_{6B}(tau), validated iter 48 against GAP-derived values.

    Formula: (eta(2*tau) * eta(3*tau) / (eta(tau) * eta(6*tau)))^12, plus the
    constant that zeroes q^0. First coefficients: 78, 364, 1365, 4380, 12520, ...
    """
    k = 12
    N_order = max_exponent + 2
    P1 = _mul(phi_power(k, 2, N_order), phi_power(k, 3, N_order), N_order)
    P2 = _mul(phi_power(k, 1, N_order), phi_power(k, 6, N_order), N_order)
    Fq = _mul(P1, _invert_unit(P2, N_order), N_order)
    const = -Fq[1]  # cancel q^0 term in moonshine normalization
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        val = Fq[m + 1] if 0 <= m + 1 <= N_order else 0
        if m == 0:
            val += const
        out[m] = val
    return out


def compute_T_9A(max_exponent: int) -> dict[int, int]:
    """Compute T_{9A}(tau), validated iter 48 against GAP-derived values.

    Formula: (eta(tau)/eta(9*tau))^3 + 27*(eta(9*tau)/eta(tau))^3 + 3.
    First coefficients: 27, 86, 243, 594, 1370, 2916, ...
    """
    k = 3
    N_order = max_exponent + 2
    A = phi_power(k, 1, N_order)
    B = phi_power(k, 9, N_order)
    A_over_B = _mul(A, _invert_unit(B, N_order), N_order)
    B_over_A = _mul(B, _invert_unit(A, N_order), N_order)
    mult = 27
    const = 3

    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        term_X = A_over_B[m + 1] if 0 <= m + 1 <= N_order else 0
        term_Y = mult * B_over_A[m - 1] if m - 1 >= 0 and m - 1 <= N_order else 0
        term_C = const if m == 0 else 0
        out[m] = term_X + term_Y + term_C
    return out


def compute_T_pB(p: int, max_exponent: int) -> dict[int, int]:
    """Compute the McKay-Thompson series T_{pB}(tau) for p in {2,3,5,7,13}.

    Class pB corresponds to the Hauptmodul for Gamma_0(p) (without the Fricke
    involution) rather than Gamma_0(p)+. The formula is the "half" of pA:

        T_{pB}(tau) = (eta(tau)/eta(p*tau))^k + k,  k = 24/(p-1)

    in the moonshine normalization. Coefficients can be negative at higher
    grades (reflecting the character-value structure of class-pB elements).
    """
    if p not in (2, 3, 5, 7, 13):
        raise ValueError(f"formula only valid for p in 2,3,5,7,13; got {p}")
    k = 24 // (p - 1)
    assert 24 % (p - 1) == 0

    N = max_exponent + 2
    A = phi_power(k, 1, N)
    B = phi_power(k, p, N)
    A_over_B = _mul(A, _invert_unit(B, N), N)

    const = k
    out: dict[int, int] = {}
    for m in range(-1, max_exponent + 1):
        term_X = A_over_B[m + 1] if 0 <= m + 1 <= N else 0
        term_C = const if m == 0 else 0
        out[m] = term_X + term_C
    return out


if __name__ == "__main__":
    # Self-checks: T_{2A}_1 = 4372, T_{2B}_1 = 276 (1 + 275 = 1 + chi_2(2B);
    # 275 = Co_1 smallest non-trivial irrep dim - 1).
    t_2a = compute_T_pA(2, 5)
    assert t_2a[-1] == 1
    assert t_2a[0] == 0
    assert t_2a[1] == 4372
    assert t_2a[2] == 96256
    t_2b = compute_T_pB(2, 5)
    assert t_2b[-1] == 1
    assert t_2b[0] == 0
    assert t_2b[1] == 276, t_2b
    print("eta_products self-check: T_{2A} head = (4372, 96256, ...); T_{2B} head = (276, ...).")
