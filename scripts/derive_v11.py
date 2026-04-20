"""Derive V^flat_11 via null-space analysis (iter 55, after adding T_{10A})."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

OUR_CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "6A", "6B", "7A", "7B", "8B", "9A", "10A", "10B", "12A", "13A", "13B"]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c", "5A": "5a", "5B": "5b",
    "6A": "6a", "6B": "6b", "7A": "7a", "7B": "7b",
    "8B": "8b", "9A": "9a", "10A": "10a", "10B": "10b",
    "12A": "12a",
    "13A": "13a", "13B": "13b",
}
EXTRA_PA = [("41a", 41), ("47a", 47), ("59a", 59), ("71a", 71)]


def j_mod_p_signed(j_n, p):
    r = j_n % p
    return r - p if r > p // 2 else r


def rref(A, b):
    m = [row[:] + [bi] for row, bi in zip(A, b)]
    rows = len(m); cols = len(A[0])
    pivots = []; r = 0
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
        pivots.append(c); r += 1
    return m, pivots


def derive_v_n(n: int):
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]; names = gap["class_names"]; dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())
    j_n = j_coeffs[str(n)]
    N = 1
    while N < len(dims) and dims[N] <= j_n: N += 1

    t_n = {"1A": j_n}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data/mckay_thompson" / f"{cls}.json"
        if path.exists():
            data = json.loads(path.read_text())
            v = data["coefficients"].get(str(n))
            if v is not None: t_n[cls] = v

    A = []; b = []
    for cls in OUR_CLASSES:
        if cls not in t_n: continue
        gap_idx = names.index(GAP_MAPPING[cls])
        row = [Fraction(ct[i][gap_idx]) for i in range(N)]
        if all(isinstance(ct[i][gap_idx], int) for i in range(N)):
            A.append(row); b.append(Fraction(t_n[cls]))
    for gap_name, p in EXTRA_PA:
        gap_idx = names.index(gap_name)
        A.append([Fraction(ct[i][gap_idx]) for i in range(N)])
        b.append(Fraction(j_mod_p_signed(j_n, p)))

    reduced, pivots = rref(A, b)
    free_cols = [c for c in range(N) if c not in pivots]
    print(f"n={n}: {len(A)} equations, {N} unknowns, pivots={len(pivots)}, free={free_cols}")

    if len(free_cols) == 0:
        m_int = [int(reduced[i][N]) for i in range(len(pivots))]
        nonzero = {i + 1: m for i, m in enumerate(m_int) if m > 0}
        if all(m >= 0 for m in m_int):
            print(f"  V^flat_{n} = {nonzero}")
            return nonzero
        print(f"  Non-negative failed: {m_int}")
        return None

    # Particular solution + null space
    if len(free_cols) == 1:
        fc = free_cols[0]
        x_part = [Fraction(0)] * N
        for r, pc in enumerate(pivots):
            x_part[pc] = reduced[r][N]
        x_null = [Fraction(0)] * N
        x_null[fc] = Fraction(1)
        for r, pc in enumerate(pivots):
            x_null[pc] = -reduced[r][fc]

        for t_int in range(-500, 501):
            t = Fraction(t_int)
            cand = [x_part[i] + t * x_null[i] for i in range(N)]
            if all(v.denominator == 1 and v >= 0 for v in cand):
                m_int = [int(v) for v in cand]
                total = sum(m_int[i] * dims[i] for i in range(N))
                if total == j_n:
                    nonzero = {i + 1: m for i, m in enumerate(m_int) if m > 0}
                    print(f"  V^flat_{n} = {nonzero}  (t={t_int})")
                    return nonzero
        print(f"  No non-negative integer solution found in t range")
        return None
    print(f"  {len(free_cols)}-dim null space — need more equations")
    return None


if __name__ == "__main__":
    for n in [10, 11, 12, 13, 14, 15]:
        derive_v_n(n)
