"""Derive V^flat_n for n up to 12 using rank-deficiency + non-negative integer
search. Handles the case where the linear system has nullity > 0 by searching
integer combinations of null-space basis vectors.
"""

from __future__ import annotations

import json
from fractions import Fraction
from itertools import product
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

OUR_CLASSES = [
    "1A", "2A", "2B", "3A", "3B", "4A", "4B", "4D",
    "5A", "5B",
    "6A", "6B", "6C", "6D", "6E", "6F",
    "7A", "7B",
    "8A", "8B", "8D", "8E", "8F",
    "9A", "9B",
    "10B", "10C", "10D", "10E",
    "12A", "12B", "12E", "12F", "12G", "12H", "12I", "12J",
    "13A", "13B",
    "14B", "14C",
    "15B", "15C", "15D",
    "16A", "16B",
    "18A", "18B", "18C", "18D", "18E",
    "21B", "21D",
    "22B", "26B", "28C", "46B",
]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c", "4D": "4d",
    "5A": "5a", "5B": "5b",
    "6A": "6a", "6B": "6b", "6C": "6c", "6D": "6d", "6E": "6e", "6F": "6f",
    "7A": "7a", "7B": "7b",
    "8A": "8a", "8B": "8b", "8D": "8d", "8E": "8e", "8F": "8f",
    "9A": "9a", "9B": "9b",
    "10B": "10b", "10C": "10c", "10D": "10d", "10E": "10e",
    "12A": "12a", "12B": "12b", "12E": "12e", "12F": "12f",
    "12G": "12g", "12H": "12h", "12I": "12i", "12J": "12j",
    "13A": "13a", "13B": "13b",
    "14B": "14b", "14C": "14c",
    "15B": "15b", "15C": "15c", "15D": "15d",
    "16A": "16a", "16B": "16b",
    "18A": "18a", "18B": "18b", "18C": "18c", "18D": "18d", "18E": "18e",
    "21B": "21b", "21D": "21d",
    "22B": "22b", "26B": "26b", "28C": "28c", "46B": "46b",
}
EXTRA_PA = [("41a", 41), ("47a", 47), ("59a", 59), ("71a", 71)]


def j_mod_p_signed(j_n, p):
    r = j_n % p
    return r - p if r > p // 2 else r


def rref(A, b):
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


def solve_grade(n: int, gap, j_coeffs, max_search: int = 5):
    ct = gap["character_table"]; names = gap["class_names"]; dims = gap["irrep_dims"]
    j_n = j_coeffs[str(n)]
    N_IRREPS = 1
    while N_IRREPS < len(dims) and dims[N_IRREPS] <= j_n:
        N_IRREPS += 1

    # Load T_g_n for our classes (if data file has it)
    t_n = {"1A": j_n}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data/mckay_thompson" / f"{cls}.json"
        if path.exists():
            data = json.loads(path.read_text())
            v = data["coefficients"].get(str(n))
            if v is not None:
                t_n[cls] = v

    A, b = [], []
    for cls in OUR_CLASSES:
        if cls not in t_n: continue
        gap_idx = names.index(GAP_MAPPING[cls])
        row, ok = [], True
        for i in range(N_IRREPS):
            v = ct[i][gap_idx]
            if not isinstance(v, int): ok = False; break
            row.append(Fraction(v))
        if ok:
            A.append(row); b.append(Fraction(t_n[cls]))
    for gap_name, p in EXTRA_PA:
        gap_idx = names.index(gap_name)
        row = []
        ok = True
        for i in range(N_IRREPS):
            v = ct[i][gap_idx]
            if not isinstance(v, int):
                ok = False
                break
            row.append(Fraction(v))
        if ok:
            A.append(row)
            b.append(Fraction(j_mod_p_signed(j_n, p)))

    reduced, pivots = rref(A, b)
    free_cols = [c for c in range(N_IRREPS) if c not in pivots]
    nullity = len(free_cols)
    rank = len(pivots)
    print(f"n={n}: {len(A)} equations × {N_IRREPS} unknowns, rank={rank}, nullity={nullity}")

    if nullity > 3:
        print(f"  Nullity {nullity} too high for search; need more equations.")
        return None

    # Particular solution (free vars = 0)
    x_part = [Fraction(0)] * N_IRREPS
    for r, pc in enumerate(pivots):
        x_part[pc] = reduced[r][N_IRREPS]

    # Null basis
    null_basis = []
    for free_col in free_cols:
        v = [Fraction(0)] * N_IRREPS
        v[free_col] = Fraction(1)
        for r, pc in enumerate(pivots):
            v[pc] = -reduced[r][free_col]
        null_basis.append(v)

    # Search integer combinations
    solutions = []
    for t_tuple in product(range(-max_search, max_search + 1), repeat=nullity):
        candidate = x_part[:]
        for t, vec in zip(t_tuple, null_basis):
            for i in range(N_IRREPS):
                candidate[i] += Fraction(t) * vec[i]
        if all(v.denominator == 1 for v in candidate):
            m_int = [int(v) for v in candidate]
            if all(m >= 0 for m in m_int):
                total = sum(m_int[i] * dims[i] for i in range(N_IRREPS))
                if total == j_n:
                    solutions.append((t_tuple, m_int))

    if not solutions:
        print(f"  No non-negative integer solution found in search range.")
        return None
    if len(solutions) > 1:
        print(f"  Multiple solutions found: {len(solutions)}. Ambiguous.")
        return None

    t_opt, m = solutions[0]
    nonzero = {i + 1: v for i, v in enumerate(m) if v > 0}
    print(f"  Unique solution at t={t_opt}: {nonzero}")
    return {"dim": j_n, "multiplicities": nonzero}


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())
    existing = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())

    for n in range(10, 21):
        result = solve_grade(n, gap, j_coeffs, max_search=30)
        if result:
            existing["grades"][str(n)] = result

    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(
        json.dumps(existing, indent=2)
    )


if __name__ == "__main__":
    main()
