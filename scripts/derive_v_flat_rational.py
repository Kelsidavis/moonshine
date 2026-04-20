"""Derive V^flat_n for n > 15 by restricting to irreps with rational chi
values on ALL our known rows.

Strategy: find the max N_IRREPS_rational such that chi_1..chi_N have integer
values across all 55+4 of our classes. Solve the restricted linear system
with only those irreps as unknowns. Check: does the result satisfy the dim
equation automatically?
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
    "16A", "16B", "16C",
    "18A", "18B", "18C", "18D", "18E",
    "20A", "20C", "20D", "20E", "20F",
    "21B", "21D",
    "22B",
    "24A", "24B", "24C", "24D", "24F", "24G", "24H", "24I", "24J",
    "26B", "28B", "28C",
    "30A", "30C", "30D", "30E", "30F", "30G",
    "32A", "32B",
    "33A", "35B", "36A", "36B", "36C", "36D", "39C", "39D",
    "40B",
    "42B",
    "44A",
    "45A", "46B",
    "66B",
]
GAP_MAPPING = {
    "1A":"1a","2A":"2a","2B":"2b","3A":"3a","3B":"3b","4A":"4a","4B":"4c","4D":"4d",
    "5A":"5a","5B":"5b","6A":"6a","6B":"6b","6C":"6c","6D":"6d","6E":"6e","6F":"6f",
    "7A":"7a","7B":"7b","8A":"8a","8B":"8b","8D":"8d","8E":"8e","8F":"8f",
    "9A":"9a","9B":"9b","10B":"10b","10C":"10c","10D":"10d","10E":"10e",
    "12A":"12a","12B":"12b","12E":"12e","12F":"12f","12G":"12g","12H":"12h","12I":"12i","12J":"12j",
    "13A":"13a","13B":"13b","14B":"14b","14C":"14c",
    "15B":"15b","15C":"15c","15D":"15d",
    "16A":"16a","16B":"16b","16C":"16c",
    "18A":"18a","18B":"18b","18C":"18c","18D":"18d","18E":"18e",
    "20A":"20a","20C":"20c","20D":"20d","20E":"20e","20F":"20f",
    "21B":"21b","21D":"21d","22B":"22b",
    "24A":"24a","24B":"24b","24C":"24c","24D":"24d","24F":"24f","24G":"24g","24H":"24h","24I":"24i","24J":"24j",
    "26B":"26b","28B":"28b","28C":"28c",
    "30A":"30a","30C":"30c","30D":"30d","30E":"30e","30F":"30f","30G":"30g",
    "32A":"32a","32B":"32b",
    "33A":"33a","35B":"35b","36A":"36a","36B":"36b","36C":"36c","36D":"36d","39C":"39c","39D":"39d",
    "40B":"40b",
    "42B":"42b",
    "44A":"44a",
    "45A":"45a","46B":"46b",
    "66B":"66b",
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


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]; names = gap["class_names"]; dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())
    existing = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())

    # All our class rows (with GAP index)
    all_rows = []
    for cls in OUR_CLASSES:
        all_rows.append((cls, names.index(GAP_MAPPING[cls])))
    for name, _ in EXTRA_PA:
        all_rows.append((name, names.index(name)))

    # For each irrep i, check if chi_i is rational on all rows
    n_irreps_total = 194
    i_rational_everywhere = []
    for i in range(n_irreps_total):
        if all(isinstance(ct[i][idx], int) for _, idx in all_rows):
            i_rational_everywhere.append(i)

    print(f"Irreps with rational chi on all our {len(all_rows)} rows: "
          f"{len(i_rational_everywhere)} of 194")
    print(f"Indices: {i_rational_everywhere[:30]}{'...' if len(i_rational_everywhere) > 30 else ''}")

    for n in range(16, 25):
        j_n = j_coeffs[str(n)]
        # Full N_IRREPS needed
        N_full = 1
        while N_full < len(dims) and dims[N_full] <= j_n:
            N_full += 1
        # Reduced: irreps in our rational-everywhere list that fit
        rational_unknowns = [i for i in i_rational_everywhere if dims[i] <= j_n]
        N_reduced = len(rational_unknowns)

        # Load T_g_n
        t_n = {"1A": j_n}
        for cls in OUR_CLASSES[1:]:
            path = ROOT / "data/mckay_thompson" / f"{cls}.json"
            if path.exists():
                v = json.loads(path.read_text())["coefficients"].get(str(n))
                if v is not None:
                    t_n[cls] = v

        # Build constrained system
        A, b = [], []
        for cls in OUR_CLASSES:
            if cls not in t_n: continue
            gap_idx = names.index(GAP_MAPPING[cls])
            row = [Fraction(ct[i][gap_idx]) for i in rational_unknowns]
            A.append(row); b.append(Fraction(t_n[cls]))
        for gap_name, p in EXTRA_PA:
            gap_idx = names.index(gap_name)
            row = [Fraction(ct[i][gap_idx]) for i in rational_unknowns]
            A.append(row); b.append(Fraction(j_mod_p_signed(j_n, p)))

        reduced, pivots = rref(A, b)
        free_cols = [c for c in range(N_reduced) if c not in pivots]
        rank = len(pivots)
        nullity = len(free_cols)
        print(f"n={n}: N_full={N_full}, N_reduced={N_reduced}, rank={rank}, nullity={nullity}")

        if nullity > 6:
            print(f"  Nullity {nullity} too high; skipping.")
            continue

        # Particular solution
        x_part = [Fraction(0)] * N_reduced
        for r, pc in enumerate(pivots):
            x_part[pc] = reduced[r][N_reduced]

        null_basis = []
        for free_col in free_cols:
            v = [Fraction(0)] * N_reduced
            v[free_col] = Fraction(1)
            for r, pc in enumerate(pivots):
                v[pc] = -reduced[r][free_col]
            null_basis.append(v)

        max_search = 30 if nullity <= 2 else (10 if nullity <= 4 else 5)
        solutions = []
        for t_tuple in product(range(-max_search, max_search + 1), repeat=nullity):
            cand = x_part[:]
            for t, vec in zip(t_tuple, null_basis):
                for i in range(N_reduced):
                    cand[i] += Fraction(t) * vec[i]
            if all(v.denominator == 1 for v in cand):
                m_int = [int(v) for v in cand]
                if all(m >= 0 for m in m_int):
                    # Check dim equation
                    total = sum(m_int[j] * dims[rational_unknowns[j]] for j in range(N_reduced))
                    if total == j_n:
                        solutions.append((t_tuple, m_int))
                    # Also allow: some m_i for irrational-chi irreps are nonzero,
                    # filling in the dim gap. We'd need another constraint to pin down
                    # those. For now, only accept exact-dim solutions in rational subspace.

        if len(solutions) == 1:
            t_opt, m = solutions[0]
            nonzero = {rational_unknowns[j] + 1: v for j, v in enumerate(m) if v > 0}
            print(f"  Unique rational-subspace solution at t={t_opt}: {nonzero}")
            existing["grades"][str(n)] = {
                "dim": j_n,
                "multiplicities": {str(k): v for k, v in nonzero.items()},
            }
        elif len(solutions) > 1:
            print(f"  {len(solutions)} solutions found — need more constraints.")
        else:
            print(f"  No valid rational-subspace solution.")

    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(
        json.dumps(existing, indent=2)
    )


if __name__ == "__main__":
    main()
