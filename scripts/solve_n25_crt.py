"""Solve integer system for V^flat_25 via mod-p Gauss + CRT.

Steps:
1. sympy gauss_jordan_solve → parameterize solution in 47 free taus
2. For each of 93 pivot cols, get integer congruence:
     Σ_k B[pc][k] tau_k ≡ -c[pc]  (mod D_pc)
3. Scale to common modulus D_global = 2²·3·5·37·P where P ~8.4e23
4. For each prime p ∈ {4, 3, 5, 37, P}:
     Gauss-eliminate 93x47 system mod p → find tau_k mod p
5. CRT combine → tau_k mod D_global
6. Reduce tau_k to [0, max_m_k] if possible and verify
"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
from math import gcd
from functools import reduce

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive_v_flat_hnf import build_system

from sympy import Matrix, Poly

ROOT = Path(__file__).resolve().parent.parent

def lcm(a, b):
    return a * b // gcd(a, b) if a and b else 0


def solve_mod_p(A, b, p, m, n):
    """Solve Ax = b over Z/pZ where p is prime. Returns (x_dict_col->val, rank) or (None, ...) if inconsistent."""
    M = [[A[i][j] % p for j in range(n)] + [b[i] % p] for i in range(m)]
    r = 0
    pivots = {}
    for c in range(n):
        piv = None
        for i in range(r, m):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        try:
            inv_pv = pow(pv, -1, p)
        except ValueError:
            continue
        M[r] = [(v * inv_pv) % p for v in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(n + 1)]
        pivots[c] = r
        r += 1
    # Check consistency
    for i in range(r, m):
        if M[i][n] != 0:
            return None, pivots
    x = [0] * n
    for c, rc in pivots.items():
        x[c] = M[rc][n]
    return x, pivots


def crt_combine(values_mods):
    """Given list of (value, modulus), return (combined_value, combined_modulus) via CRT.
    All moduli assumed pairwise coprime."""
    x, M = 0, 1
    for v, m in values_mods:
        # x ≡ x mod M; want x' ≡ v mod m, x' ≡ x mod M
        # x' = x + M * k where M*k ≡ v - x (mod m)
        delta = (v - x) % m
        M_inv = pow(M % m, -1, m)
        k = (delta * M_inv) % m
        x = x + M * k
        M = M * m
    return x, M


def main(n=25):
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())

    A, b, merged, j_n = build_system(n, ct, names, dims, j_coeffs)
    print(f"n={n}: A = {len(A)}x{len(merged)}", flush=True)

    A_sym = Matrix(A)
    b_sym = Matrix(b)

    t0 = time.time()
    x_part, free = A_sym.gauss_jordan_solve(b_sym)
    print(f"gauss_jordan_solve: {time.time()-t0:.1f}s", flush=True)

    tau_syms = list(free[:, 0])
    K = len(tau_syms)

    # Extract pivot/free col structure
    pivot_cols = []
    free_col_to_tau = {}  # col_index -> tau index
    tau_to_col = {}  # tau index -> col index
    for i in range(x_part.rows):
        expr = x_part[i]
        if expr in tau_syms:
            tau_idx = tau_syms.index(expr)
            free_col_to_tau[i] = tau_idx
            tau_to_col[tau_idx] = i
        else:
            pivot_cols.append(i)

    print(f"Pivot: {len(pivot_cols)}, free: {K}", flush=True)

    # Extract congruences
    t0 = time.time()
    rows_a = []
    rows_c = []
    row_D = []
    for pc in pivot_cols:
        expr = x_part[pc]
        poly = Poly(expr, *tau_syms)
        const_rat = poly.nth(*(0,) * K)
        coefs_rat = [poly.nth(*([0]*k + [1] + [0]*(K-k-1))) for k in range(K)]
        def q(x):
            return int(x.q) if hasattr(x, "q") else 1
        D = abs(q(const_rat))
        for c in coefs_rat:
            D = lcm(D, abs(q(c)))
        rows_a.append([int(c * D) for c in coefs_rat])
        rows_c.append(int(const_rat * D))
        row_D.append(D)
    print(f"Congruence extraction: {time.time()-t0:.1f}s", flush=True)

    # Global modulus
    D_global = reduce(lcm, row_D, 1)
    print(f"D_global digits: {len(str(D_global))-1}", flush=True)

    # Scale rows to common modulus
    scaled_a = []
    scaled_c = []
    for a, c, D in zip(rows_a, rows_c, row_D):
        f = D_global // D
        scaled_a.append([ai * f for ai in a])
        scaled_c.append(-c * f)  # -c since we want Σ a tau ≡ -c

    # Factor D_global
    from sympy import factorint
    factors = factorint(D_global)
    print(f"D_global factors: {factors}", flush=True)

    # Convert to list of prime powers
    prime_powers = [p ** e for p, e in factors.items()]
    print(f"Prime powers: {prime_powers}", flush=True)

    # Solve mod each prime power
    M = len(pivot_cols)
    mod_solutions = []  # list of (tau_mod_p_list, modulus)
    for pp in prime_powers:
        t0 = time.time()
        # For prime powers p^e, just use mod p^e (not prime but should still work if p > 0)
        # For non-prime modulus, Gauss can fail. Let's use the actual prime.
        # For simplicity assume e=1 or small e; we'll use pp directly.
        result = solve_mod_p_prime_power(scaled_a, scaled_c, pp, M, K)
        dt = time.time() - t0
        if result is None:
            print(f"  mod {pp}: INCONSISTENT ({dt:.1f}s)", flush=True)
            return
        x_mod, pivots_mod = result
        print(f"  mod {pp}: rank={len(pivots_mod)}/{K}, time={dt:.1f}s", flush=True)
        mod_solutions.append((x_mod, pp))

    # CRT
    t0 = time.time()
    tau_crt = []
    for k in range(K):
        values_mods = [(xs[k], mm) for xs, mm in mod_solutions]
        v, M_total = crt_combine(values_mods)
        tau_crt.append((v, M_total))
    print(f"CRT: {time.time()-t0:.1f}s", flush=True)

    # Reduce each tau to smallest non-negative representative and check max_m
    print(f"Tau values mod D_global:", flush=True)
    for k in range(K):
        v, M_total = tau_crt[k]
        # The tau corresponds to multiplicity of merged[free_col_index]
        col_idx = tau_to_col[k]
        rep, group = merged[col_idx]
        gdim = sum(dims[i] for i in group)
        max_m = j_n // gdim
        # v is mod D_global (huge). If v > max_m, maybe we need negative representative or shift
        # Valid tau ∈ [0, max_m]. Check if any integer in that range matches v mod M_total.
        # Since M_total = D_global is huge and max_m is small, usually only one choice: v mod D_global if <= max_m.
        v_norm = v % M_total
        valid = v_norm <= max_m
        if k < 10:
            print(f"  tau_{k} (merged {[i+1 for i in group]}, max_m={max_m}): v={v_norm}, valid={valid}", flush=True)

    # Construct full solution: evaluate x_part at the tau values
    tau_values = [tau_crt[k][0] % tau_crt[k][1] for k in range(K)]
    subst_dict = {tau_syms[k]: tau_values[k] for k in range(K)}
    # x_full[i] = x_part[i] evaluated
    print(f"\\nEvaluating full x...", flush=True)
    x_full = [int(x_part[i].subs(subst_dict)) for i in range(x_part.rows)]
    # Check non-negativity
    neg = sum(1 for v in x_full if v < 0)
    print(f"Negative entries: {neg}", flush=True)
    total_dim = sum(x_full[j] * sum(dims[i] for i in merged[j][1]) for j in range(len(merged)))
    print(f"Total dim: {total_dim}, j_n: {j_n}, match={total_dim == j_n}", flush=True)
    if neg == 0 and total_dim == j_n:
        mults = {}
        for j, (rep, group) in enumerate(merged):
            m = x_full[j]
            if m > 0:
                for i in group:
                    mults[i + 1] = m
        print(f"V^flat_{n} has {len(mults)} nonzero mults", flush=True)
        print(f"chi_16 = {mults.get(16, 0)}, chi_17 = {mults.get(17, 0)}", flush=True)


def solve_mod_p_prime_power(A, b, pp, m, n):
    """Solve Ax = b mod pp. Returns (solution_list, pivots) or (None, pivots) if inconsistent."""
    # For prime power: use Hensel lifting or direct Gauss mod pp.
    # Direct Gauss works if we use gcd-based inverses instead of prime inverses.
    # Simpler: if pp is prime, use solve_mod_p. Otherwise fall back to inverse-via-ext-gcd.
    # Let's do the general case.
    M = [[A[i][j] % pp for j in range(n)] + [b[i] % pp] for i in range(m)]
    r = 0
    pivots = {}
    for c in range(n):
        piv = None
        for i in range(r, m):
            if gcd(M[i][c], pp) == 1:  # need invertible
                piv = i
                break
        if piv is None:
            # No invertible pivot; could try row reduction differently
            # For our case (prime pp or prime power where most entries coprime), skip
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        inv_pv = pow(pv, -1, pp)
        M[r] = [(v * inv_pv) % pp for v in M[r]]
        for i in range(m):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [(M[i][j] - f * M[r][j]) % pp for j in range(n + 1)]
        pivots[c] = r
        r += 1
    for i in range(r, m):
        if M[i][n] != 0:
            return None
    x = [0] * n
    for c, rc in pivots.items():
        x[c] = M[rc][n]
    return x, pivots


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    main(n)
