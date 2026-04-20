"""V^flat_n derivation using sympy's Hermite Normal Form.

Our homegrown rational RREF produces fractional x_part at n=25+ with
LCM denominators ~10^27. sympy's HNF operates directly on integer
matrices and handles the integer lattice correctly.

Requires: sympy (install via `pip install sympy` in a venv).
Run: .venv/bin/python3 scripts/derive_v_flat_hnf.py
"""

from __future__ import annotations
import json, sys, time
from pathlib import Path
from fractions import Fraction

try:
    from sympy import Matrix, Rational, Integer, zeros
    from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form
except ImportError:
    print("ERROR: sympy not installed. Activate venv: "
          "source /Users/k/remote/moonshine/.venv/bin/activate && pip install sympy")
    sys.exit(1)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive_v_flat_rational import OUR_CLASSES, GAP_MAPPING

ROOT = Path(__file__).resolve().parent.parent


def build_system(n, ct, names, dims, j_coeffs):
    """Build integer A, b and merged column groups for grade n."""
    all_rows = [(cls, names.index(GAP_MAPPING[cls])) for cls in OUR_CLASSES]
    rat = [i for i in range(194)
           if all(isinstance(ct[i][idx], int) for _, idx in all_rows)]
    pairs = {}
    for i in rat:
        key = (dims[i], tuple(ct[i][idx] for _, idx in all_rows))
        pairs.setdefault(key, []).append(i)
    galois_pairs = {i: group[0] for group in pairs.values()
                    if len(group) > 1 for i in group}
    unique_rep = {group[0]: group for group in pairs.values() if len(group) > 1}

    j_n = j_coeffs[str(n)]
    rational_unknowns = [i for i in rat if dims[i] <= j_n]
    merged = []
    seen = set()
    for i in rational_unknowns:
        rep = galois_pairs.get(i, i)
        if rep not in seen:
            seen.add(rep)
            group = unique_rep.get(rep, [rep])
            group = [g for g in group if g in rational_unknowns]
            merged.append((rep, group))

    t_n = {"1A": j_n}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data/mckay_thompson" / f"{cls}.json"
        if path.exists():
            v = json.loads(path.read_text())["coefficients"].get(str(n))
            if v is not None:
                t_n[cls] = v

    A, b = [], []
    for cls in OUR_CLASSES:
        if cls not in t_n:
            continue
        gap_idx = names.index(GAP_MAPPING[cls])
        row = [sum(ct[g][gap_idx] for g in group) for rep, group in merged]
        A.append(row)
        b.append(t_n[cls])

    return A, b, merged, j_n


def solve_integer_system(A, b):
    """Find ANY integer solution x to Ax = b using sympy.

    Returns (x_particular, null_basis_int) where null_basis_int is a list
    of integer vectors spanning the integer null space.
    """
    A_sym = Matrix(A)
    b_sym = Matrix(b)
    m, n = A_sym.shape

    # Augmented matrix [A | b]
    # Find rational particular solution first
    try:
        x_rat = A_sym.solve(b_sym)
    except Exception as e:
        return None, None, f"No rational solution: {e}"

    # x_rat is a rational column vector (n x 1). May be fractional.
    # Get null space (list of rational column vectors)
    ns = A_sym.nullspace()

    return x_rat, ns, None


def find_integer_solution(A_sym, b_sym, merged, dims, j_n, max_search=20):
    """Find integer non-neg solution to Ax = b with dim constraint.

    Uses sympy's SNF on A to get structured integer representation.
    """
    m, n = A_sym.shape

    # Compute Smith Normal Form: A = U * D * V where U, V unimodular integer,
    # D diagonal. Then Ax = b becomes D (V x) = U^{-1} b.
    # sympy's smith_normal_form returns just D.
    # To get U, V we'd need a different routine — but for our purposes we just
    # need to find if integer x exists.

    # Simpler: use sympy's solve over integers via HNF of augmented matrix
    aug = A_sym.row_join(b_sym)  # m x (n+1) integer matrix

    # Compute HNF row-wise
    H = hermite_normal_form(aug)  # m x (n+1) HNF

    # In HNF, rows are upper-triangular style. Last row's last entry should be 0
    # for consistency (otherwise no integer solution).
    # Actually HNF gives a row-reduced form with specific structure.

    return H


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 25

    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())

    A, b, merged, j_n = build_system(n, ct, names, dims, j_coeffs)
    print(f"n={n}: {len(A)} equations × {len(merged)} unknowns")

    A_sym = Matrix(A)
    b_sym = Matrix(b)

    # Step 1: find rational particular solution
    t0 = time.time()
    try:
        x_rat = A_sym.solve(b_sym)
        print(f"Rational solve: {time.time()-t0:.1f}s")
    except Exception as e:
        print(f"No rational solution: {e}")
        return

    # Step 2: integer null space via HNF of A (row space → null space via complement)
    t0 = time.time()
    # Compute HNF of A^T to get integer basis for null space
    # Actually: null space of A = kernel of A over Z
    # Via Smith: if A = U D V then ker_Z(A) = V^{-1} * {vectors with 0 in D-pivoted cols}

    # Simpler: use sympy's nullspace which returns rational basis
    ns = A_sym.nullspace()
    print(f"Nullspace ({len(ns)} vectors): {time.time()-t0:.1f}s")

    # For each rational null vector, scale by LCM of denominators to get integer version
    integer_null = []
    for v in ns:
        # v is a Matrix column vector. Find LCM of denominators.
        denoms = [abs(v[i].q) for i in range(v.rows) if v[i] != 0]
        if not denoms:
            continue
        from math import gcd
        lcm = 1
        for d in denoms:
            lcm = lcm * d // gcd(lcm, d)
        scaled = [int(v[i] * lcm) for i in range(v.rows)]
        integer_null.append(scaled)

    print(f"Integer null vectors computed ({len(integer_null)})")

    # Now: x_true = x_rat + Σ c_k (integer_null_vector_k) * (1/lcm_k_maybe)
    # For integer x_true, need proper combinations.
    #
    # Use the HNF / Smith approach:
    # A = U D V (Smith Normal Form with U, V unimodular integer, D diagonal)
    # Then Ax = b has integer solution iff D d | U^{-1} b component-wise for pivots

    # For now, just save the diagnostic info
    print(f"\nDiagnostic info for n={n}:")
    print(f"  Rational x_part sample (first 5): {[x_rat[i] for i in range(min(5, x_rat.rows))]}")
    print(f"  Denominator of rational entries: {set(x_rat[i].q for i in range(x_rat.rows))}")

    # Try direct integer solving via sympy
    # Cleanest: convert Ax = b to Smith form and check
    t0 = time.time()
    try:
        # smith_normal_form returns just diagonal elements
        snf_diag = smith_normal_form(A_sym)
        print(f"Smith normal form: {time.time()-t0:.1f}s")
        # snf_diag is m x n matrix in SNF (with zeros off-diagonal in rank-sized block)
        print(f"SNF shape: {snf_diag.shape}")
        # Count non-zero diagonals
        nonzero_diag = sum(1 for i in range(min(snf_diag.shape)) if snf_diag[i, i] != 0)
        print(f"Non-zero diagonal (rank): {nonzero_diag}")
        print(f"First few diagonal values: {[snf_diag[i, i] for i in range(min(10, nonzero_diag))]}")
    except Exception as e:
        print(f"SNF failed: {e}")


if __name__ == "__main__":
    main()
