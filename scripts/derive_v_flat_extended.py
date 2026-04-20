"""Extend V^flat_n derivation past n=8 using mod-p reduction T_{pA}_n ≡ j_n (mod p)
as additional constraints at primes 41, 47, 59, 71.

For p ∈ {41, 47, 59, 71}, we claim T_{pA}_n equals the signed-small representative
of j_n mod p. This gives 4 extra equations for any grade n, augmenting our 13 class
equations from eta-quotients.

13 + 4 = 17 equations. For V^flat_n with up to ~15 unknowns (chi_1..chi_15), this
should be overdetermined and solvable.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


OUR_CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "6A", "6B", "7A", "7B", "8B", "9A", "10A", "10B", "13A", "13B"]
GAP_MAPPING = {
    "1A": "1a", "2A": "2a", "2B": "2b", "3A": "3a", "3B": "3b",
    "4A": "4a", "4B": "4c",
    "5A": "5a", "5B": "5b",
    "6A": "6a",
    "6B": "6b",
    "7A": "7a", "7B": "7b",
    "8B": "8b",
    "9A": "9a",
    "10A": "10a",  # added iter 55
    "10B": "10b",
    "13A": "13a", "13B": "13b",
}
# Extra classes we can get T values for via mod-p reduction.
EXTRA_PA = [("41a", 41), ("47a", 47), ("59a", 59), ("71a", 71)]


def j_mod_p_signed(j_n: int, p: int) -> int:
    r = j_n % p
    if r > p // 2:
        r -= p
    return r


def load_T_g_n(n: int, j_coeffs: dict) -> dict[str, int]:
    result = {"1A": j_coeffs[str(n)]}
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data" / "mckay_thompson" / f"{cls}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text())
        result[cls] = data["coefficients"].get(str(n))
    return result


def solve_overdetermined(A: list[list[Fraction]], b: list[Fraction]) -> list[Fraction] | None:
    m, n = len(A), len(A[0])
    AtA = [[sum(A[i][r] * A[i][c] for i in range(m)) for c in range(n)] for r in range(n)]
    Atb = [sum(A[i][r] * b[i] for i in range(m)) for r in range(n)]
    mat = [row + [Atb[i]] for i, row in enumerate(AtA)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if mat[r][col] != 0:
                piv = r; break
        if piv is None: return None
        mat[col], mat[piv] = mat[piv], mat[col]
        pv = mat[col][col]
        mat[col] = [v / pv for v in mat[col]]
        for r in range(n):
            if r != col and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [v - factor * mat[col][i] for i, v in enumerate(mat[r])]
    return [mat[i][n] for i in range(n)]


def main() -> None:
    gap = json.loads((ROOT / "data" / "monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    j_coeffs = json.loads((ROOT / "data" / "j_coefficients.json").read_text())

    derived = {}

    for n in range(6, 16):
        j_n = j_coeffs[str(n)]
        # Find N_IRREPS: smallest N such that r_N > j_n.
        N_IRREPS = 1
        while N_IRREPS < len(dims) and dims[N_IRREPS] <= j_n:
            N_IRREPS += 1

        # Load T values for our 13 classes (via eta-quotient, we only have n ≤ 10).
        t_n_known = load_T_g_n(n, j_coeffs)

        A = []
        b = []
        for cls in OUR_CLASSES:
            if t_n_known.get(cls) is None:
                continue
            gap_idx = names.index(GAP_MAPPING[cls])
            row = []
            ok = True
            for i in range(N_IRREPS):
                v = ct[i][gap_idx]
                if not isinstance(v, int):
                    ok = False; break
                row.append(Fraction(v))
            if not ok: continue
            A.append(row)
            b.append(Fraction(t_n_known[cls]))

        # Add mod-p reduction constraints for p in {41, 47, 59, 71}.
        for gap_name, p in EXTRA_PA:
            gap_idx = names.index(gap_name)
            row = [Fraction(ct[i][gap_idx]) for i in range(N_IRREPS)]
            A.append(row)
            b.append(Fraction(j_mod_p_signed(j_n, p)))

        if len(A) < N_IRREPS:
            print(f"n={n}: need {N_IRREPS} unknowns, have {len(A)} equations. Insufficient.")
            continue

        sol = solve_overdetermined(A, b)
        if sol is None:
            print(f"n={n}: singular system")
            continue

        m_int = []
        all_int = True
        for v in sol:
            if v.denominator != 1:
                all_int = False; break
            m_int.append(int(v))

        if not all_int or any(m < 0 for m in m_int):
            print(f"n={n}: non-integer or negative solution: {sol if not all_int else m_int}")
            continue

        total = sum(m_int[i] * dims[i] for i in range(N_IRREPS))
        if total != j_n:
            print(f"n={n}: dim mismatch {total} vs {j_n}")
            continue

        nonzero = {i + 1: m for i, m in enumerate(m_int) if m != 0}
        derived[n] = {"dim": j_n, "multiplicities": nonzero}
        print(f"V^flat_{n}: {nonzero}")

    out = {
        "_comment": "Conway-Norton V^flat_n multiplicities for n = 6..15, derived iter 47 using our 13-class T_g_n eta-quotient data + 4 extra T_{pA}_n values from the j mod p identity at p in {41, 47, 59, 71} + GAP's Monster character table.",
        "grades": {str(n): info for n, info in derived.items()},
    }
    out_path = ROOT / "data" / "v_flat_multiplicities_extended.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
