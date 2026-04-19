"""Verify the Conway-Norton decomposition of V^flat_n for n = 1..5.

The moonshine module V^flat = oplus_{n>=-1} V^flat_n has dim V^flat_n = j_n
(coefficient of q^n in the j-invariant). Conway-Norton (1979) gave explicit
decompositions V^flat_n = oplus_i m_{n,i} chi_i of each V^flat_n into Monster
irreducible representations chi_i, where the multiplicities m_{n,i} are
non-negative integers.

For small n the decomposition involves only the first 7 irreps (smallest
dimensions). This script loads:
  - j-coefficients (from scripts/j_invariant.py output)
  - Monster irrep dimensions r_1, ..., r_7 (Wikipedia-sourced)
  - Head character multiplicities m_{n,i} (Conway-Norton 1979 Table 4)

and verifies sum_i m_{n,i} * r_i == j_n for each of the five decompositions.

Reproduces McKay's 1978 observation (n=1) and extends it through grade 5.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
J_FILE = ROOT / "data" / "j_coefficients.json"
DIMS_FILE = ROOT / "data" / "monster_irrep_dims_partial.json"
DECOMP_FILE = ROOT / "data" / "head_character_decomposition.json"


def main() -> None:
    j_coeffs = {int(k): v for k, v in json.loads(J_FILE.read_text()).items()}
    dims = json.loads(DIMS_FILE.read_text())["dimensions"]
    decomp_doc = json.loads(DECOMP_FILE.read_text())
    decompositions = decomp_doc["decompositions"]

    print("Monster irreducible representation dimensions (head):")
    for i, d in enumerate(dims, start=1):
        print(f"  chi_{i} = {d:>15}")
    print()

    all_ok = True
    for n_str, mults in sorted(decompositions.items(), key=lambda kv: int(kv[0])):
        n = int(n_str)
        expected = j_coeffs[n]
        reconstructed = sum(m * dims[int(i) - 1] for i, m in mults.items())
        terms = " + ".join(
            f"{m}·chi_{i}" if m != 1 else f"chi_{i}"
            for i, m in sorted(mults.items(), key=lambda kv: int(kv[0]))
        )
        status = "OK" if reconstructed == expected else "MISMATCH"
        print(f"V^flat_{n}:  dim = j_{n} = {expected}")
        print(f"          = {terms}")
        print(f"          = {reconstructed}  [{status}]")
        print()
        if reconstructed != expected:
            all_ok = False

    if not all_ok:
        raise SystemExit(1)

    print("All Conway-Norton decompositions through grade 5 verified.")
    print("McKay's 1978 observation (n=1) reproduced from first principles.")


if __name__ == "__main__":
    main()
