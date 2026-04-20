"""Solve V^flat_25 via sympy + reduced HNF on the 93x47 integer system.

Pipeline:
1. gauss_jordan_solve: 140 rational expressions in 47 taus (fast, ~2s)
2. For each pivot col (93 of them), extract integer congruence:
     Σ_k a_{pc,k} tau_k ≡ -c_pc (mod D_pc)
3. Combine congruences: LCM of D_pc gives common modulus D
4. Solve Σ a_pc,k * tau_k ≡ -c_pc (mod D) for integer tau_k
5. Verify resulting V^flat_25 is non-negative integer with correct dim sum
"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
from math import gcd
from functools import reduce

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive_v_flat_hnf import build_system

from sympy import Matrix, Poly, simplify, Rational, Integer
from sympy.matrices.normalforms import hermite_normal_form

ROOT = Path(__file__).resolve().parent.parent


def lcm(a, b):
    return a * b // gcd(a, b) if a and b else 0


def main(n=25):
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())

    A, b, merged, j_n = build_system(n, ct, names, dims, j_coeffs)
    print(f"n={n}: A = {len(A)}x{len(merged)}")

    A_sym = Matrix(A)
    b_sym = Matrix(b)

    t0 = time.time()
    x_part, free = A_sym.gauss_jordan_solve(b_sym)
    print(f"gauss_jordan_solve: {time.time() - t0:.1f}s, "
          f"x_part: {x_part.shape}, free: {free.shape}")

    tau_syms = list(free[:, 0])
    K = len(tau_syms)

    # Extract pivot-col structure: which cols are "free" (entry = tau_k) vs "pivot"
    # Free col i has x_part[i] = tau_k for some k (coefficient 1 on tau_k, 0 on others, no constant)
    free_cols = []
    pivot_cols = []
    col_tau_idx = [None] * x_part.rows  # for free col, the tau index
    for i in range(x_part.rows):
        expr = x_part[i]
        # Check if expr is just a single tau symbol
        is_free = False
        if expr in tau_syms:
            is_free = True
            col_tau_idx[i] = tau_syms.index(expr)
            free_cols.append(i)
        else:
            pivot_cols.append(i)
    print(f"Pivot cols: {len(pivot_cols)}, free cols: {len(free_cols)}")

    # For each pivot col, extract integer congruence
    # x_part[pc] = c_pc/D_pc + sum_k (a_{pc,k}/D_pc) * tau_k
    # For integer: sum_k a_{pc,k} * tau_k ≡ -c_pc (mod D_pc)
    t0 = time.time()
    rows_a = []  # list of [a_{pc,k}] for k=0..K-1
    rows_c = []  # list of c_pc
    row_D = []  # list of D_pc
    for pc in pivot_cols:
        expr = x_part[pc]
        # Parse as polynomial
        if K == 0:
            const = int(expr)
            coefs = []
            D = 1
        else:
            poly = Poly(expr, *tau_syms)
            const_rat = poly.nth(*(0,) * K)  # constant term
            coefs_rat = []
            for k in range(K):
                idx = [0] * K
                idx[k] = 1
                coefs_rat.append(poly.nth(*idx))
            # Common denom
            def q(x):
                return int(x.q) if hasattr(x, "q") else 1
            D = abs(q(const_rat))
            for c in coefs_rat:
                D = lcm(D, abs(q(c)))
            const = int(const_rat * D)
            coefs = [int(c * D) for c in coefs_rat]

        rows_a.append(coefs)
        rows_c.append(const)
        row_D.append(D)
    print(f"Coef extraction: {time.time() - t0:.1f}s")

    # Global modulus: LCM of all row D's
    D_global = reduce(lcm, row_D, 1)
    print(f"Global modulus D: {D_global} (digits: {len(str(D_global))-1})")

    # Scale each row so its modulus becomes D_global
    # Row (a, c, D) becomes ((D_global/D) * a, (D_global/D) * c, D_global)
    scaled_a = []
    scaled_c = []
    for a, c, D in zip(rows_a, rows_c, row_D):
        factor = D_global // D
        scaled_a.append([ai * factor for ai in a])
        scaled_c.append(c * factor)
    print(f"Scaled to global modulus.")

    # Now solve: B tau ≡ -c (mod D_global) where B is M x K integer, tau ∈ Z^K
    # Equivalent: B tau + D_global * y = -c for some integer y ∈ Z^M
    # This is a linear diophantine system.
    # Solve via HNF of the augmented matrix [B | D_global * I_M | -c]

    M = len(pivot_cols)
    if K == 0:
        # No free params; check consistency
        inconsistent = any(c % D_global != 0 for c in scaled_c)
        print(f"K=0: inconsistent={inconsistent}")
        return

    # Build augmented matrix: [B (M x K) | D_global * I_M (M x M) | -c (M x 1)]
    # Total M x (K + M + 1)
    t0 = time.time()
    rows_aug = []
    for i in range(M):
        row = scaled_a[i][:]  # K entries
        # D_global * I_M row
        for j in range(M):
            row.append(D_global if i == j else 0)
        row.append(-scaled_c[i])
        rows_aug.append(row)

    print(f"Aug shape: {M}x{K+M+1}", flush=True)
    # This is 93 x (47 + 93 + 1) = 93 x 141. Same size as earlier HNF attempt...

    # Alternative: reduced system. Apply HNF on just the coefficient matrix B.
    # Then use back-substitution.
    B_sym = Matrix(scaled_a)
    print(f"B matrix: {B_sym.shape}", flush=True)
    t0 = time.time()
    H_B = hermite_normal_form(B_sym)
    print(f"HNF of B: shape {H_B.shape}, time {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    main(n)
