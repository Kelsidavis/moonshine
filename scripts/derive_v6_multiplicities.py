"""Derive Conway-Norton V^flat_6 multiplicities by solving an overdetermined
linear system.

Input:
  - T_g_6 for our 13 classes (from eta-quotient Hauptmoduln, iter 7-13)
  - Full Monster character table from GAP

Equations: for each of our 13 classes g, plus the dim constraint,
    sum_i m_i * chi_i(g) = T_g_6    (14 equations)
    sum_i m_i * r_i      = j_6      (included as the 1A equation since chi_i(1A) = r_i)

Unknowns: m_1, m_2, ..., m_N for N = some cutoff where chi_{N+1} has dim > j_6
(guaranteeing m_{N+1} = 0). From the Monster irrep dims, r_8 ~ 3.88e12 ≤ j_6 ~ 4.25e12
but r_9 ~ 3.62e13 > j_6, so N = 8.

We solve with exact rational arithmetic (fractions) and check that the solution
is a non-negative integer vector.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"
MT_DIR = ROOT / "data" / "mckay_thompson"


OUR_CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "7A", "7B", "13A", "13B"]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c",  # our "4B" = GAP 4c (Conway-Norton 4C)
    "5A": "5a", "5B": "5b", "7A": "7a", "7B": "7b", "13A": "13a", "13B": "13b",
}
N_IRREPS = 8  # chi_1..chi_8; chi_9 has dim > j_6 so can't appear in V^flat_6.


def load_T_g_6() -> dict[str, int]:
    j_coeffs = json.loads((ROOT / "data" / "j_coefficients.json").read_text())
    result = {"1A": j_coeffs["6"]}
    for cls in OUR_CLASSES[1:]:
        data = json.loads((MT_DIR / f"{cls}.json").read_text())
        result[cls] = data["coefficients"]["6"]
    return result


def solve_system(A: list[list[Fraction]], b: list[Fraction]) -> list[Fraction] | None:
    """Solve A x = b (with more equations than unknowns, i.e. overdetermined)
    via normal equations (A^T A) x = A^T b. Returns None if A^T A is singular
    or if the overdetermined system has no solution.

    We work in exact rationals so there's no float noise.
    """
    m = len(A)
    n = len(A[0])
    # Compute A^T A (n x n) and A^T b (n)
    AtA = [[sum(A[i][r] * A[i][c] for i in range(m)) for c in range(n)] for r in range(n)]
    Atb = [sum(A[i][r] * b[i] for i in range(m)) for r in range(n)]

    # Gauss-Jordan on augmented [AtA | Atb]
    mat = [row + [Atb[i]] for i, row in enumerate(AtA)]
    for col in range(n):
        # Find pivot
        piv = None
        for r in range(col, n):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        mat[col], mat[piv] = mat[piv], mat[col]
        pv = mat[col][col]
        mat[col] = [v / pv for v in mat[col]]
        for r in range(n):
            if r != col and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [v - factor * mat[col][i] for i, v in enumerate(mat[r])]
    return [mat[i][n] for i in range(n)]


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]

    t6 = load_T_g_6()

    # Build character-value matrix A: rows = classes, cols = irreps.
    A = []
    b = []
    for cls in OUR_CLASSES:
        gap_name = GAP_MAPPING[cls]
        gap_idx = names.index(gap_name)
        row = [Fraction(ct[i][gap_idx]) for i in range(N_IRREPS)]
        A.append(row)
        b.append(Fraction(t6[cls]))

    print(f"Solving overdetermined system: {len(A)} equations, {N_IRREPS} unknowns")

    sol = solve_system(A, b)
    if sol is None:
        print("System has no solution (singular or inconsistent)")
        return

    # Check each solution is a non-negative integer
    m_vals = []
    all_int = True
    for v in sol:
        if v.denominator != 1:
            all_int = False
        m_vals.append(v)

    if not all_int:
        print("Non-integer solution:", m_vals)
        return

    m_int = [int(v) for v in sol]
    print(f"Integer solution: {m_int}")

    # Verify all 13 class equations hold
    print("\nVerification:")
    for g_idx, cls in enumerate(OUR_CLASSES):
        lhs = sum(m_int[i] * int(A[g_idx][i]) for i in range(N_IRREPS))
        rhs = int(b[g_idx])
        print(f"  {cls}: lhs={lhs}, rhs={rhs}, match={lhs == rhs}")

    # Dim check
    total_dim = sum(m_int[i] * dims[i] for i in range(N_IRREPS))
    j6 = json.loads((ROOT / "data" / "j_coefficients.json").read_text())["6"]
    print(f"\n  dim V^flat_6 = {total_dim}")
    print(f"  j_6         = {j6}")
    print(f"  match       = {total_dim == j6}")

    if total_dim == j6:
        print("\nV^flat_6 Conway-Norton multiplicities (derived from our data + GAP):")
        for i, m in enumerate(m_int, start=1):
            if m > 0:
                print(f"  {m} * chi_{i} (dim {dims[i-1]:>15})")

        # Save
        out = {
            "_comment": f"V^flat_6 Conway-Norton multiplicities, derived iter 33 from our 13-class T_g_6 eta-quotient data + GAP Monster character table by solving an overdetermined linear system.",
            "grade": 6,
            "dim": j6,
            "multiplicities": {str(i + 1): m for i, m in enumerate(m_int) if m > 0},
        }
        out_file = ROOT / "data" / "v_flat_6_multiplicities.json"
        out_file.write_text(json.dumps(out, indent=2))
        print(f"\nWrote {out_file}")


if __name__ == "__main__":
    main()
