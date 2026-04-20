"""Attempt V^flat_10 derivation via null-space analysis.

The linear system A·m = b is rank-deficient (rank < N_IRREPS). Solutions
form an affine subspace: any particular solution m_0 plus the null space.
Non-negative integer constraints might uniquely pick out the true V^flat_10.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


OUR_CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "6A", "6B", "7A", "7B", "8B", "9A", "10B", "13A", "13B"]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c", "5A": "5a", "5B": "5b",
    "6A": "6a", "6B": "6b", "7A": "7a", "7B": "7b",
    "8B": "8b", "9A": "9a", "10B": "10b",
    "13A": "13a", "13B": "13b",
}
EXTRA_PA = [("41a", 41), ("47a", 47), ("59a", 59), ("71a", 71)]


def j_mod_p_signed(j_n: int, p: int) -> int:
    r = j_n % p
    return r - p if r > p // 2 else r


def load_T_g_n(n: int, j_coeffs: dict) -> dict[str, int]:
    result = {"1A": j_coeffs[str(n)]}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data" / "mckay_thompson" / f"{cls}.json"
        if path.exists():
            data = json.loads(path.read_text())
            v = data["coefficients"].get(str(n))
            if v is not None:
                result[cls] = v
    return result


def row_reduce(mat: list[list[Fraction]]) -> int:
    """Gauss elimination returning rank of mat."""
    m = [row[:] for row in mat]
    rows, cols = len(m), len(m[0])
    rank = 0
    row = 0
    for col in range(cols):
        piv = None
        for r in range(row, rows):
            if m[r][col] != 0:
                piv = r; break
        if piv is None: continue
        m[row], m[piv] = m[piv], m[row]
        pv = m[row][col]
        m[row] = [v / pv for v in m[row]]
        for r in range(rows):
            if r != row and m[r][col] != 0:
                factor = m[r][col]
                m[r] = [v - factor * m[row][i] for i, v in enumerate(m[r])]
        row += 1
        rank += 1
    return rank


def main() -> None:
    n = 10
    gap = json.loads((ROOT / "data" / "monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data" / "j_coefficients.json").read_text())

    j_n = j_coeffs[str(n)]
    N_IRREPS = 1
    while N_IRREPS < len(dims) and dims[N_IRREPS] <= j_n:
        N_IRREPS += 1

    print(f"n={n}, j_n={j_n}, N_IRREPS={N_IRREPS}")

    t_n = load_T_g_n(n, j_coeffs)
    print(f"Classes with known T_n: {list(t_n.keys())}")

    A: list[list[Fraction]] = []
    b: list[Fraction] = []
    for cls in OUR_CLASSES:
        if cls not in t_n: continue
        gap_idx = names.index(GAP_MAPPING[cls])
        row = []
        ok = True
        for i in range(N_IRREPS):
            v = ct[i][gap_idx]
            if not isinstance(v, int): ok = False; break
            row.append(Fraction(v))
        if ok:
            A.append(row); b.append(Fraction(t_n[cls]))

    for gap_name, p in EXTRA_PA:
        gap_idx = names.index(gap_name)
        row = [Fraction(ct[i][gap_idx]) for i in range(N_IRREPS)]
        A.append(row)
        b.append(Fraction(j_mod_p_signed(j_n, p)))

    rank = row_reduce(A)
    print(f"Matrix: {len(A)} equations × {N_IRREPS} unknowns, rank = {rank}")
    print(f"  Nullity = {N_IRREPS - rank}")

    # Now let's find a particular solution + null basis via augmented matrix
    # [A | I] row-reduce to find solution space.
    # This is complex for an arbitrary rank-deficient system. Let me just
    # try to see if Gauss elimination on [A | b] finds a unique integer
    # solution in the non-negative integer cone.

    # Alternative: if rank(A) = N_IRREPS - 1, the null space is 1-dim,
    # parameterized by a single integer. Try small values.

    if rank == N_IRREPS:
        print("Rank is full; should be solvable normally.")
    elif rank == N_IRREPS - 1:
        print("Null space is 1-dim. Solutions form a 1-parameter family.")
        # Would need to find null direction + pick integer parameter
    else:
        print(f"Null space is {N_IRREPS - rank}-dim. More parameters to fix.")


if __name__ == "__main__":
    main()
