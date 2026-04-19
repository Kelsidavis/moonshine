"""Derive Monster irrep character values on class 2A from moonshine self-consistency.

The McKay-Thompson series T_{2A}(tau) = sum_n tr(g_{2A} | V^flat_n) q^n must
satisfy, for each n,

    [coefficient of q^n in T_{2A}]  =  sum_i m_{n,i} * chi_i(2A)

where m_{n,i} are the Conway-Norton multiplicities in V^flat_n = oplus_i m_{n,i} chi_i
and chi_i(2A) is the character value of the i-th Monster irreducible on class 2A.

Given:
  * T_{2A} coefficients (transcribed, data/mckay_thompson/2A.json),
  * m_{n,i} for n = 1..5 (data/head_character_decomposition.json),
  * chi_i(2A) known trivially for the identity irrep: chi_1(2A) = 1,

we recover chi_2, chi_3, chi_4, chi_6 uniquely (each new grade introduces
exactly one new irrep). Grade 5 introduces chi_5 AND chi_7 together — a single
equation in two unknowns — so we record the linear constraint and defer the
disentanglement to a future iteration (e.g. by transcribing T_{2A} at q^6, or
another class's McKay-Thompson series).

This is the kind of bootstrap that moonshine enables: the *structure* fixes
the character values, up to genuine underdetermination.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DIMS_FILE = ROOT / "data" / "monster_irrep_dims_partial.json"
DECOMP_FILE = ROOT / "data" / "head_character_decomposition.json"
TA_FILE = ROOT / "data" / "mckay_thompson" / "2A.json"


def main() -> None:
    dims = json.loads(DIMS_FILE.read_text())["dimensions"]
    decompositions = {
        int(n): {int(i): m for i, m in d.items()}
        for n, d in json.loads(DECOMP_FILE.read_text())["decompositions"].items()
    }
    t2a = {int(n): v for n, v in json.loads(TA_FILE.read_text())["coefficients"].items()}

    chi_2a: dict[int, int] = {1: 1}

    print("Solving for chi_i(2A), i = 1..7, from moonshine self-consistency.\n")
    print(f"  chi_1(2A) = 1  (trivial representation, given)\n")

    for n in sorted(decompositions.keys()):
        mults = decompositions[n]
        lhs = t2a[n]
        known = sum(m * chi_2a[i] for i, m in mults.items() if i in chi_2a)
        unknown_irreps = [i for i in mults if i not in chi_2a]
        residual = lhs - known

        if len(unknown_irreps) == 0:
            status = "CHECK" if residual == 0 else f"INCONSISTENT (residual={residual})"
            print(f"n={n}: no new irreps; residual = {residual}  [{status}]")
            if residual != 0:
                raise SystemExit(1)
        elif len(unknown_irreps) == 1:
            (i,) = unknown_irreps
            mi = mults[i]
            if residual % mi != 0:
                raise SystemExit(f"non-integer chi_{i}(2A): residual {residual} not divisible by {mi}")
            val = residual // mi
            chi_2a[i] = val
            print(
                f"n={n}: T_{{2A}}_{n} = {lhs}"
                f"  →  chi_{i}(2A) = (residual {residual}) / {mi} = {val}"
                f"    [dim chi_{i} = {dims[i-1]}]"
            )
        else:
            terms = " + ".join(f"{mults[i]}·chi_{i}(2A)" for i in unknown_irreps)
            print(f"n={n}: T_{{2A}}_{n} = {lhs}  →  {terms} = {residual}  (underdetermined)")

    print("\nRecovered character values on class 2A:")
    for i in sorted(chi_2a):
        print(f"  chi_{i}(2A) = {chi_2a[i]:>10}    (dim {dims[i-1]})")

    out = ROOT / "data" / "character_values_2A.json"
    payload = {
        "_comment": "Monster irrep character values on conjugacy class 2A, derived by consistency with T_{2A} coefficients and Conway-Norton head multiplicities. See scripts/derive_char_2a.py.",
        "class": "2A",
        "derived": chi_2a,
        "underdetermined": {
            "5": {"constraint": "chi_5(2A) + chi_7(2A) = residual at n=5", "sourced_from": "needs n>=6 data or external character table lookup"}
        },
    }
    out.write_text(json.dumps(payload, indent=2, sort_keys=False))
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
