"""V^flat_n derivation via DFS with max-mult bounds.

For n >= 22, the merged linear system has a non-trivial null space
(nullity up to 30+). But the free columns correspond to HIGH-DIMENSION
irreps whose max possible multiplicity is bounded by
    max_m = floor(j_n / group_dim)
which is 0-5 for most free columns at n in [22, 24].

With bounded max_m AND early pruning (any pivot column going negative
kills the branch), DFS cleanly finds the unique integer non-negative
dim-matching solution in milliseconds even for nullity 31 at n=24.

Limitation at n=25: particular solution x_part is fractional with
denominators ~3.5e27. DFS over integer shifts can't reach integer
pivot values without finding a specific null-space lattice via Smith
normal form. For now, n=25 is the first unresolved grade.
"""

from __future__ import annotations
import json, time
from fractions import Fraction
from pathlib import Path

from derive_v_flat_rational import OUR_CLASSES, GAP_MAPPING, rref

ROOT = Path(__file__).resolve().parent.parent


def derive_one(n, ct, names, dims, j_coeffs, galois_pairs, unique_rep, rat, timeout_s=120):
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

    max_ms = []
    for fc in free_cols:
        rep, group = merged[fc]
        gdim = sum(dims[i] for i in group)
        max_ms.append(j_n // gdim)

    t0 = time.time()
    solutions = []

    def dfs(idx, current_cand):
        if time.time() - t0 > timeout_s:
            return True
        if len(solutions) > 10:
            return True
        if idx == len(free_cols):
            if all(v.denominator == 1 for v in current_cand) and all(
                v >= 0 for v in current_cand
            ):
                total = sum(
                    current_cand[j] * sum(dims[i] for i in merged[j][1])
                    for j in range(N_red)
                )
                if total == j_n:
                    solutions.append([int(v) for v in current_cand])
            return False
        for t in range(0, max_ms[idx] + 1):
            new_cand = current_cand[:]
            if t != 0:
                for i in range(N_red):
                    new_cand[i] += Fraction(t) * null_basis[idx][i]
            if any(v < 0 for v in new_cand):
                continue
            if dfs(idx + 1, new_cand):
                return True
        return False

    dfs(0, x_part)
    elapsed = time.time() - t0

    if len(solutions) == 1:
        m = solutions[0]
        mults = {}
        for j, (rep, group) in enumerate(merged):
            if m[j] > 0:
                for i in group:
                    mults[i + 1] = m[j]
        return mults, nullity, elapsed, "unique"
    elif len(solutions) > 1:
        return None, nullity, elapsed, f"{len(solutions)} solutions"
    else:
        return None, nullity, elapsed, "no solution (x_part likely fractional)"


def main():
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
    pairs = {}
    for i in rat:
        key = (dims[i], tuple(ct[i][idx] for _, idx in all_rows))
        pairs.setdefault(key, []).append(i)
    galois_pairs = {
        i: group[0] for group in pairs.values() if len(group) > 1 for i in group
    }
    unique_rep = {
        group[0]: group for group in pairs.values() if len(group) > 1
    }

    for n in range(1, 27):
        result = derive_one(n, ct, names, dims, j_coeffs, galois_pairs, unique_rep, rat)
        mults, nullity, elapsed, status = result
        if mults is not None:
            chi16 = mults.get(16, 0)
            chi17 = mults.get(17, 0)
            print(
                f"n={n}: nullity={nullity}, {len(mults)} nonzero, "
                f"chi_16={chi16}, chi_17={chi17} ({elapsed:.2f}s)"
            )
            existing["grades"][str(n)] = {
                "dim": j_coeffs[str(n)],
                "multiplicities": {str(k): v for k, v in mults.items()},
            }
        else:
            print(f"n={n}: nullity={nullity}, {status} ({elapsed:.2f}s)")

    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(
        json.dumps(existing, indent=2)
    )


if __name__ == "__main__":
    main()
