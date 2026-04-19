"""Derive Monster irrep character values on a given conjugacy class from
moonshine self-consistency.

Generalizes scripts/derive_char_2a.py to any class whose McKay-Thompson series
coefficients have been transcribed into data/mckay_thompson/<class>.json.

For each graded piece V^flat_n = oplus_i m_{n,i} chi_i, the McKay-Thompson
series satisfies

    T_g(q)_n  =  sum_i m_{n,i} * chi_i(g).

chi_1(g) = 1 for every class g (trivial representation). Each new grade n
introduces some set of irreps that first appear at grade n; for small n this
is often exactly one, so the equation solves uniquely. If two (or more) new
irreps appear at the same grade, the equation is a linear constraint; we
record the residual and keep solving later grades.

Structurally interesting cross-checks:
  * chi_2(2A) should equal 4371 (= dim of smallest non-trivial irrep of the
    Baby Monster, the quotient of the 2A centralizer 2.B).
  * chi_2(3A) should equal 782 (= dim of smallest non-trivial irrep of Fi_24',
    the quotient of the 3A centralizer 3.Fi_24').
These are not inputs to the computation — they are predictions that fall out
of moonshine if the transcribed inputs are correct.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DIMS_FILE = ROOT / "data" / "monster_irrep_dims_partial.json"
DECOMP_FILE = ROOT / "data" / "head_character_decomposition.json"
MT_DIR = ROOT / "data" / "mckay_thompson"


STRUCTURAL_EXPECTATIONS: dict[str, dict[int, tuple[int, str]]] = {
    # "Happy Family" column pattern: chi_2(pA) relates to the smallest non-trivial
    # complex irrep d(p) of the centralizer-quotient sporadic group, with a
    # parity-dependent off-by-one:
    #   p=2: chi_2(2A) = d(B) = 4371      (direct)
    #   p=3: chi_2(3A) = d(3.Fi_24') - 1 = 783 - 1 = 782
    #   p=5: chi_2(5A) = d(HN) = 133      (direct)
    #   p=7: chi_2(7A) = d(He) - 1 = 51 - 1 = 50
    #   p=13: chi_2(13A) = d(L_3(3)) - 1 = 12 - 1 = 11
    # Pattern is stable but the "-1" for 3,7,13 reflects eigenvalue structure
    # of order-p elements on the centralizer's minimal faithful rep. Note
    # L_3(3) is classical, not sporadic; moonshine reaches beyond the sporadics.
    "2A": {2: (4371, "Baby Monster smallest non-trivial irrep (centralizer 2.B)")},
    "2B": {2: (275, "= 276 - 1; Conway group Co_1 smallest non-trivial complex irrep is 276 (centralizer 2^{1+24}.Co_1)")},
    "3A": {2: (782, "= 783 - 1; 3.Fi_24' has a 783-dim irrep (Fischer group triple cover)")},
    "5A": {2: (133, "Harada-Norton smallest non-trivial irrep (centralizer 5.HN)")},
    "7A": {2: (50, "= 51 - 1; Held group smallest non-trivial complex irrep is 51 (centralizer 7.He)")},
    "13A": {2: (11, "= 12 - 1; L_3(3) smallest non-trivial complex irrep is 12 (centralizer 13.L_3(3); L_3(3) is classical, not sporadic)")},
    "4A": {2: (275, "= chi_2(2B); (4A)^2 = 2B so chi_2 inherits from 2B's Co_1 connection (276 - 1)")},
}


@dataclass
class BootstrapResult:
    class_label: str
    derived: dict[int, int]
    constraints: list[tuple[int, dict[int, int], int]]  # (grade, {irrep: mult}, residual)


def bootstrap(class_label: str, dims: list[int], decompositions: dict[int, dict[int, int]]) -> BootstrapResult:
    mt_file = MT_DIR / f"{class_label}.json"
    coeffs = {int(k): v for k, v in json.loads(mt_file.read_text())["coefficients"].items()}

    chi: dict[int, int] = {1: 1}  # trivial rep
    constraints: list[tuple[int, dict[int, int], int]] = []

    print(f"== Class {class_label} ==")
    print(f"  chi_1({class_label}) = 1  (trivial)\n")

    for n in sorted(decompositions):
        mults = decompositions[n]
        if n not in coeffs:
            print(f"  n={n}: T_{{{class_label}}}_{n} not transcribed; stopping.")
            break
        lhs = coeffs[n]
        known = sum(m * chi[i] for i, m in mults.items() if i in chi)
        unknowns = {i: mults[i] for i in mults if i not in chi}
        residual = lhs - known

        if not unknowns:
            status = "CHECK" if residual == 0 else f"INCONSISTENT ({residual})"
            print(f"  n={n}: no new irreps; residual {residual} [{status}]")
            if residual != 0:
                raise SystemExit(1)
        elif len(unknowns) == 1:
            (i, mi), = unknowns.items()
            if residual % mi != 0:
                raise SystemExit(f"non-integer chi_{i}({class_label}): {residual} / {mi}")
            chi[i] = residual // mi
            print(
                f"  n={n}: T_{{{class_label}}}_{n} = {lhs}  →  chi_{i}({class_label}) = {chi[i]}"
                f"   (dim {dims[i-1]})"
            )
        else:
            terms = " + ".join(f"{mi}·chi_{i}" for i, mi in sorted(unknowns.items()))
            print(f"  n={n}: T_{{{class_label}}}_{n} = {lhs}  →  {terms} = {residual}  (underdetermined)")
            constraints.append((n, dict(unknowns), residual))

    print()
    print(f"  Recovered chi_i({class_label}):")
    for i in sorted(chi):
        print(f"    chi_{i}({class_label}) = {chi[i]:>12}   (dim {dims[i-1]})")

    expectations = STRUCTURAL_EXPECTATIONS.get(class_label, {})
    for i, (expected, why) in expectations.items():
        if i in chi:
            got = chi[i]
            status = "MATCH" if got == expected else "MISMATCH"
            print(f"  [check] chi_{i}({class_label}) = {got}, expected {expected} — {why} — {status}")
            if got != expected:
                raise SystemExit(1)

    print()
    return BootstrapResult(class_label, chi, constraints)


def main() -> None:
    dims = json.loads(DIMS_FILE.read_text())["dimensions"]
    decompositions = {
        int(n): {int(i): m for i, m in d.items()}
        for n, d in json.loads(DECOMP_FILE.read_text())["decompositions"].items()
    }

    results: dict[str, BootstrapResult] = {}
    for cls in ("2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "7A", "7B", "13A", "13B"):
        results[cls] = bootstrap(cls, dims, decompositions)

    out_file = ROOT / "data" / "character_values_bootstrap.json"
    payload: dict[str, Any] = {
        "_comment": "Monster irrep character values chi_i(class) derived by moonshine self-consistency, for each conjugacy class whose McKay-Thompson series is stored in data/mckay_thompson/.",
        "classes": {},
    }
    for cls, r in results.items():
        payload["classes"][cls] = {
            "derived": r.derived,
            "linear_constraints": [
                {"grade": n, "coefficients": ums, "equals": residual}
                for n, ums, residual in r.constraints
            ],
        }
    out_file.write_text(json.dumps(payload, indent=2))
    print(f"Wrote {out_file}")


if __name__ == "__main__":
    main()
