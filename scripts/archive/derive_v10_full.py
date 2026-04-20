"""Derive V^flat_10 by:
1. Finding a particular Q-solution to the rank-17 linear system.
2. Finding the 1-dim null space direction.
3. Iterating over integer parameters to find the unique non-negative integer solution.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

OUR_CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "6A", "6B", "7A", "7B", "8B", "9A", "10A", "10B", "13A", "13B"]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c", "5A": "5a", "5B": "5b",
    "6A": "6a", "6B": "6b", "7A": "7a", "7B": "7b",
    "8B": "8b", "9A": "9a", "10A": "10a", "10B": "10b",
    "13A": "13a", "13B": "13b",
}
EXTRA_PA = [("41a", 41), ("47a", 47), ("59a", 59), ("71a", 71)]


def j_mod_p_signed(j_n, p):
    r = j_n % p
    return r - p if r > p // 2 else r


def rref(A: list[list[Fraction]], b: list[Fraction]):
    """Row-reduce augmented [A | b]. Returns reduced matrix and pivot columns."""
    m = [row[:] + [bi] for row, bi in zip(A, b)]
    rows = len(m); cols = len(A[0]) if A else 0
    pivot_cols = []
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if m[i][c] != 0: piv = i; break
        if piv is None: continue
        m[r], m[piv] = m[piv], m[r]
        pv = m[r][c]
        m[r] = [v / pv for v in m[r]]
        for i in range(rows):
            if i != r and m[i][c] != 0:
                factor = m[i][c]
                m[i] = [v - factor * m[r][j] for j, v in enumerate(m[i])]
        pivot_cols.append(c)
        r += 1
    return m, pivot_cols


def main():
    n = 10
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]; names = gap["class_names"]; dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())
    j_n = j_coeffs[str(n)]
    N = 18  # from rank analysis

    # Build A, b
    t_n = {"1A": j_n}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data/mckay_thompson" / f"{cls}.json"
        if path.exists():
            data = json.loads(path.read_text())
            v = data["coefficients"].get(str(n))
            if v is not None: t_n[cls] = v

    A: list[list[Fraction]] = []
    b: list[Fraction] = []
    for cls in OUR_CLASSES:
        if cls not in t_n: continue
        gap_idx = names.index(GAP_MAPPING[cls])
        row = [Fraction(ct[i][gap_idx]) for i in range(N)]
        A.append(row); b.append(Fraction(t_n[cls]))
    for gap_name, p in EXTRA_PA:
        gap_idx = names.index(gap_name)
        A.append([Fraction(ct[i][gap_idx]) for i in range(N)])
        b.append(Fraction(j_mod_p_signed(j_n, p)))

    # RREF on [A | b]
    reduced, pivots = rref(A, b)
    print(f"Pivots: {pivots}, total columns: {N}")
    free_cols = [c for c in range(N) if c not in pivots]
    print(f"Free columns: {free_cols}")

    if len(free_cols) != 1:
        print(f"Expected 1 free column, got {len(free_cols)}. Aborting.")
        return

    free_col = free_cols[0]

    # Particular solution: set free var = 0
    # For each pivot row r (row of reduced form) with pivot column pivots[r]:
    # x[pivots[r]] = reduced[r][N] - sum over non-pivot cols c (reduced[r][c] * x[c])
    x_part = [Fraction(0)] * N
    for r, pc in enumerate(pivots):
        x_part[pc] = reduced[r][N]

    # Null direction: set free var = 1, pivots derived
    x_null = [Fraction(0)] * N
    x_null[free_col] = Fraction(1)
    for r, pc in enumerate(pivots):
        x_null[pc] = -reduced[r][free_col]

    print(f"\nParticular solution x_part = {[str(v) for v in x_part]}")
    print(f"Null direction x_null = {[str(v) for v in x_null]}")

    # Search: find integer t such that x_part + t * x_null is non-negative integer vector.
    # x_part[i] + t * x_null[i] must be non-negative integer for all i.
    # First determine range of t from denominators.
    # Then iterate.

    # Get LCM of denominators to set integer scale
    from math import lcm
    denom = 1
    for v in x_part + x_null:
        denom = lcm(denom, v.denominator)
    print(f"LCM of denominators: {denom}")

    # Parameterize t = s / denom for integer s
    # x_part[i] + t * x_null[i] integer-valued requires t such that ...
    # Actually simpler: just try t in some range.

    for t_int in range(-50, 51):
        t = Fraction(t_int)
        candidate = [x_part[i] + t * x_null[i] for i in range(N)]
        if all(v.denominator == 1 for v in candidate):
            m_int = [int(v) for v in candidate]
            if all(m >= 0 for m in m_int):
                total = sum(m_int[i] * dims[i] for i in range(N))
                if total == j_n:
                    nonzero = {i + 1: m for i, m in enumerate(m_int) if m > 0}
                    print(f"\n*** FOUND non-negative integer solution at t = {t_int} ***")
                    print(f"V^flat_10 = {nonzero}")
                    print(f"Total dim = {total}, matches j_10 = {j_n}")
                    return

    print("No solution found in search range")


if __name__ == "__main__":
    main()
