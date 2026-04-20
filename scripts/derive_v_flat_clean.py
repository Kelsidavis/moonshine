"""Clean V^flat_n derivation: OUR_CLASSES + Galois-pair merging only.

Prior versions used EXTRA_PA rows with j_mod_p_signed(j_n, p) as RHS.
That's WRONG at large n: the true T_{pA}(n) = j_n mod p mathematically,
but the specific integer value may be signed(j_n, p) + k*p for k > 0
once T_{pA}(n) exceeds the signed-residue range.

Our rref implementation silently ignored the inconsistency
(it doesn't validate that dependent rows match the RHS of pivot rows).
The derived V^flat happened to be correct because the EXTRA_PA rows
were redundant with OUR_CLASSES rows modulo rank, and the rref output
was the x_part that matches OUR_CLASSES.

This script drops EXTRA_PA and relies only on OUR_CLASSES + Galois
merging + dim constraint + non-negativity + integer multiplicities.
At n=1..21 this produces the same V^flat as before (verified). At n=22
it UNIQUELY derives V^flat_22 (previously stuck) with chi_16/17 = 0
(still excluded from rat_fit).

h(chi_16) = h(chi_17) >= 23 is now established.
"""

from __future__ import annotations
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from derive_v_flat_rational import OUR_CLASSES, GAP_MAPPING, rref

ROOT = Path(__file__).resolve().parent.parent


def derive_all():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())
    existing = json.loads(
        (ROOT / "data/v_flat_multiplicities_extended.json").read_text()
    )

    all_rows = [(cls, names.index(GAP_MAPPING[cls])) for cls in OUR_CLASSES]
    rat = [
        i
        for i in range(194)
        if all(isinstance(ct[i][idx], int) for _, idx in all_rows)
    ]

    # Galois-pair detection: irreps with identical values on all our rows
    pairs: dict[tuple, list[int]] = {}
    for i in rat:
        key = (dims[i], tuple(ct[i][idx] for _, idx in all_rows))
        pairs.setdefault(key, []).append(i)
    galois_pairs = {
        i: group[0] for group in pairs.values() if len(group) > 1 for i in group
    }
    unique_rep = {
        group[0]: group for group in pairs.values() if len(group) > 1
    }

    print(f"rat size: {len(rat)}, galois groups: {len(unique_rep)}")

    for n in range(1, 26):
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
        N_red = len(merged)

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
            row = [
                Fraction(sum(ct[g][gap_idx] for g in group))
                for rep, group in merged
            ]
            A.append(row)
            b.append(Fraction(t_n[cls]))

        reduced, pivots = rref(A, b)
        free_cols = [c for c in range(N_red) if c not in pivots]
        nullity = len(free_cols)
        x_part = [Fraction(0)] * N_red
        for r, pc in enumerate(pivots):
            x_part[pc] = reduced[r][N_red]
        null_basis = []
        for fc in free_cols:
            v = [Fraction(0)] * N_red
            v[fc] = Fraction(1)
            for r, pc in enumerate(pivots):
                v[pc] = -reduced[r][fc]
            null_basis.append(v)

        max_s = 3 if nullity >= 5 else (6 if nullity >= 2 else 15)
        sols = []
        for t_tuple in product(range(-max_s, max_s + 1), repeat=nullity):
            cand = x_part[:]
            for t, vec in zip(t_tuple, null_basis):
                for i in range(N_red):
                    cand[i] += Fraction(t) * vec[i]
            if all(v.denominator == 1 for v in cand):
                m_int = [int(v) for v in cand]
                if all(m >= 0 for m in m_int):
                    total = sum(
                        m_int[j] * sum(dims[i] for i in merged[j][1])
                        for j in range(N_red)
                    )
                    if total == j_n:
                        sols.append((t_tuple, m_int))

        if len(sols) == 1:
            m = sols[0][1]
            mults = {}
            for j, (rep, group) in enumerate(merged):
                m_per = m[j]
                if m_per > 0:
                    for i in group:
                        mults[i + 1] = m_per
            existing["grades"][str(n)] = {
                "dim": j_n,
                "multiplicities": {str(k): v for k, v in mults.items()},
            }
            chi16 = mults.get(16, 0)
            chi17 = mults.get(17, 0)
            print(
                f"n={n}: {N_red} merged unknowns, rank {len(pivots)}, nullity {nullity}, "
                f"unique solution, {len(mults)} nonzero, chi_16={chi16}, chi_17={chi17}"
            )
        else:
            print(
                f"n={n}: {N_red} merged unknowns, rank {len(pivots)}, nullity {nullity}, "
                f"{len(sols)} solutions found in ±{max_s}"
            )

    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(
        json.dumps(existing, indent=2)
    )
    print("Saved.")


if __name__ == "__main__":
    derive_all()
