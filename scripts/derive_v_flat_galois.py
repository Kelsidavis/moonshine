"""Enhanced V^flat_n derivation using Galois-pair merging.

Key insight: integer-multiplicity V^flat forces m_{i1} = m_{i2} for
Galois-conjugate irrep pairs. Merging them into single unknown
(coefficient = sum of chi_i on each row) closes rank deficits from
Galois-pair null directions AND brings irrational-chi pairs into the
rational-subspace system.

Uses Python complex arithmetic to parse GAP's E(n)^k cyclotomic
expressions and verify which same-dim subsets have integer row sums.
"""

from __future__ import annotations
import json, re, cmath, math
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from derive_v_flat_rational import OUR_CLASSES, GAP_MAPPING, EXTRA_PA, rref, j_mod_p_signed

ROOT = Path(__file__).resolve().parent.parent


def eval_gap_cyc(s):
    """Evaluate a GAP cyclotomic expression string to a complex number."""
    if isinstance(s, int):
        return complex(s, 0)
    s = s.replace(" ", "")
    s = re.sub(r"^(\+)", "", s)
    toks = re.findall(
        r"([+-]?)(\d*)\*?E\((\d+)\)(?:\^(\d+))?|([+-]?)(\d+)(?=[+-]|$)", s
    )
    total = complex(0, 0)
    for t in toks:
        sign_e, coef_e, n_e, exp_e, sign_c, const = t
        if n_e:
            n = int(n_e)
            k = int(exp_e) if exp_e else 1
            coef = int(coef_e) if coef_e else 1
            sign = -1 if sign_e == "-" else 1
            total += sign * coef * cmath.exp(2j * math.pi * k / n)
        elif const:
            sign = -1 if sign_c == "-" else 1
            total += sign * int(const)
    return total


def build_merges(ct, dims, all_rows, tol=1e-6):
    """Group same-dim irreps into merged sets where row sums are integer."""

    def row_value(i, idx):
        v = ct[i][idx]
        return complex(v, 0) if isinstance(v, int) else eval_gap_cyc(v)

    def row_sum_int(subset):
        result = {}
        for _, idx in all_rows:
            total = sum(row_value(i, idx) for i in subset)
            if abs(total.imag) > tol or abs(total.real - round(total.real)) > tol:
                return None
            result[idx] = round(total.real)
        return result

    dim_groups: dict[int, list[int]] = {}
    for i in range(len(dims)):
        dim_groups.setdefault(dims[i], []).append(i)

    # An irrep is FULLY RATIONAL if chi_i has integer value on all 194 classes
    # (not just our rows). Fully-rational irreps belong in their own singleton group.
    n_classes = len(ct[0])
    fully_rational = set(
        i for i in range(len(dims))
        if all(isinstance(ct[i][g], int) for g in range(n_classes))
    )

    merges = []  # (subset, row_sum_dict | None)
    for dim, group in sorted(dim_groups.items()):
        # Separate fully-rational from Galois-action irreps within this dim-group
        fr = [i for i in group if i in fully_rational]
        non_fr = [i for i in group if i not in fully_rational]

        # Fully-rational irreps are individual unknowns
        for i in fr:
            merges.append(([i], None))

        if not non_fr:
            continue
        if len(non_fr) == 1:
            merges.append((non_fr, None))
            continue
        rs = row_sum_int(non_fr)
        if rs is not None:
            merges.append((non_fr, rs))
            continue
        # Try size-2 subgroups
        placed = set()
        for pair in combinations(non_fr, 2):
            if pair[0] in placed or pair[1] in placed:
                continue
            rs_pair = row_sum_int(list(pair))
            if rs_pair is not None:
                merges.append((list(pair), rs_pair))
                placed.update(pair)
        # Remaining singletons
        for i in non_fr:
            if i not in placed:
                merges.append(([i], None))
    return merges


def derive_one(n, ct, names, dims, j_coeffs, merges):
    """Derive V^flat_n using merged system. Returns (multiplicities dict, nullity, status)."""
    j_n = j_coeffs[str(n)]
    merged_use = [(subset, rs) for subset, rs in merges if dims[subset[0]] <= j_n]
    N_red = len(merged_use)

    def get_row_val(idx, subset, rs):
        if rs is not None:
            return Fraction(rs[idx])
        v = ct[subset[0]][idx]
        return Fraction(v) if isinstance(v, int) else None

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
        row = []
        ok = True
        for subset, rs in merged_use:
            v = get_row_val(gap_idx, subset, rs)
            if v is None:
                ok = False
                break
            row.append(v)
        if ok:
            A.append(row)
            b.append(Fraction(t_n[cls]))
    for gap_name, p in EXTRA_PA:
        gap_idx = names.index(gap_name)
        row = []
        ok = True
        for subset, rs in merged_use:
            v = get_row_val(gap_idx, subset, rs)
            if v is None:
                ok = False
                break
            row.append(v)
        if ok:
            A.append(row)
            b.append(Fraction(j_mod_p_signed(j_n, p)))

    reduced, pivots = rref(A, b)
    free_cols = [c for c in range(N_red) if c not in pivots]
    nullity = len(free_cols)
    x_part = [Fraction(0)] * N_red
    for r, pc in enumerate(pivots):
        x_part[pc] = reduced[r][N_red]

    int_t0 = all(v.denominator == 1 for v in x_part)
    nneg = int_t0 and all(v >= 0 for v in x_part)
    total = (
        sum(x_part[j] * sum(dims[i] for i in merged_use[j][0]) for j in range(N_red))
        if int_t0
        else None
    )
    dim_ok = total == j_n if int_t0 else False

    if nullity == 0 and int_t0 and nneg and dim_ok:
        mults = {}
        for j, (subset, rs) in enumerate(merged_use):
            m_per = int(x_part[j])
            if m_per > 0:
                for i in subset:
                    mults[i + 1] = m_per
        return mults, nullity, "unique"
    elif nullity > 0:
        return None, nullity, "rank-deficient"
    elif not int_t0:
        return None, nullity, "fractional"
    elif not nneg:
        return None, nullity, "negative"
    else:
        return None, nullity, "dim-mismatch"


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data/j_coefficients.json").read_text())
    existing = json.loads(
        (ROOT / "data/v_flat_multiplicities_extended.json").read_text()
    )

    all_rows = []
    for cls in OUR_CLASSES:
        all_rows.append((cls, names.index(GAP_MAPPING[cls])))
    for name, _ in EXTRA_PA:
        all_rows.append((name, names.index(name)))

    merges = build_merges(ct, dims, all_rows)
    print(f"Total merges: {len(merges)}")
    nontrivial = [m for m in merges if len(m[0]) > 1]
    print(f"  Non-singleton groups: {len(nontrivial)}")

    for n in range(1, 24):
        mults, nullity, status = derive_one(n, ct, names, dims, j_coeffs, merges)
        marker = "OK" if status == "unique" else status
        chi_1617 = None
        if mults is not None:
            chi_1617 = mults.get(16, 0)
        print(f"n={n}: {marker}, nullity={nullity}, chi_16/17 = {chi_1617}")
        if mults is not None:
            existing["grades"][str(n)] = {
                "dim": j_coeffs[str(n)],
                "multiplicities": {str(k): v for k, v in mults.items()},
            }

    (ROOT / "data/v_flat_multiplicities_extended.json").write_text(
        json.dumps(existing, indent=2)
    )
    print("Saved.")


if __name__ == "__main__":
    main()
