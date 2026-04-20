"""Derive V^flat_n Conway-Norton multiplicities for n = 6..10 using our
13-class T_g_n data + full Monster character table from GAP.

Solves an overdetermined linear system at each grade.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"
MT_DIR = ROOT / "data" / "mckay_thompson"
J_FILE = ROOT / "data" / "j_coefficients.json"


OUR_CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "7A", "7B", "13A", "13B"]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c",
    "5A": "5a", "5B": "5b", "7A": "7a", "7B": "7b", "13A": "13a", "13B": "13b",
}


def load_T_g_n(n: int, j_coeffs: dict) -> dict[str, int]:
    result = {"1A": j_coeffs[str(n)]}
    for cls in OUR_CLASSES[1:]:
        data = json.loads((MT_DIR / f"{cls}.json").read_text())
        result[cls] = data["coefficients"][str(n)]
    return result


def solve_overdetermined(A: list[list[Fraction]], b: list[Fraction]) -> list[Fraction] | None:
    m = len(A)
    n = len(A[0])
    AtA = [[sum(A[i][r] * A[i][c] for i in range(m)) for c in range(n)] for r in range(n)]
    Atb = [sum(A[i][r] * b[i] for i in range(m)) for r in range(n)]
    mat = [row + [Atb[i]] for i, row in enumerate(AtA)]
    for col in range(n):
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
    j_coeffs = json.loads(J_FILE.read_text())

    derived = {}

    for n in range(6, 11):
        j_n = j_coeffs[str(n)]
        # Determine N_IRREPS cutoff: smallest N such that r_{N+1} > j_n (ensuring m_{n,N+1} = 0).
        N_IRREPS = 1
        while N_IRREPS < len(dims) and dims[N_IRREPS] <= j_n:
            N_IRREPS += 1
        # N_IRREPS irreps needed (indexing starts at 1).

        t_n = load_T_g_n(n, j_coeffs)

        A = []
        b = []
        for cls in OUR_CLASSES:
            gap_idx = names.index(GAP_MAPPING[cls])
            row = []
            for i in range(N_IRREPS):
                v = ct[i][gap_idx]
                if not isinstance(v, int):
                    row.append(None)  # flag
                    break
                row.append(Fraction(v))
            if None in row:
                continue  # skip this class if it has non-integer chi values (irrational)
            A.append(row)
            b.append(Fraction(t_n[cls]))

        if N_IRREPS > len(A):
            print(f"n={n}: need {N_IRREPS} irreps but only {len(A)} equations. Underdetermined.")
            continue

        sol = solve_overdetermined(A, b)
        if sol is None:
            print(f"n={n}: no solution (singular)")
            continue

        m_int = []
        all_int = True
        for v in sol:
            if v.denominator != 1:
                all_int = False
                break
            m_int.append(int(v))

        if not all_int:
            print(f"n={n}: solution non-integer: {sol}")
            continue

        # Verify
        total_dim = sum(m_int[i] * dims[i] for i in range(N_IRREPS))
        dim_ok = total_dim == j_n
        print(f"n={n}: dim V^flat_n = {total_dim}, j_n = {j_n}, match = {dim_ok}")

        if dim_ok and all(m >= 0 for m in m_int):
            nonzero = {i + 1: m for i, m in enumerate(m_int) if m != 0}
            derived[n] = {
                "multiplicities": nonzero,
                "dim": j_n,
                "N_irreps_cutoff": N_IRREPS,
            }
            print(f"   V^flat_{n} multiplicities: {nonzero}")
        else:
            print(f"   Invalid: m_int = {m_int}")

    # Save combined output
    out = {
        "_comment": "Conway-Norton V^flat_n multiplicities for n = 6..10, derived iter 33 from our 13-class T_g_n eta-quotient data + GAP's full Monster character table.",
        "grades": {str(n): info for n, info in derived.items()},
    }
    out_path = ROOT / "data" / "v_flat_multiplicities_6_to_10.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
