"""Verify McKay's original observation and the head-character decomposition of
the first few graded pieces of the moonshine module V^♮.

Moonshine module V^♮ = ⊕_{n≥-1} V^♮_n where dim V^♮_n = j_n (coefficient of
q^n in j). Conway-Norton decomposed each V^♮_n into Monster irreps.

Here we check the two cleanest McKay coincidences, which only need the first
three irrep dimensions:

  j_1 = 196884        = 1 + 196883                     (dim V^♮_1)
  j_2 = 21493760      = 1 + 196883 + 21296876          (dim V^♮_2)

Extending to n ≥ 3 requires more irrep dimensions and the published head
character multiplicities; tracked separately in PLAN.md (P1.3).
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
J_FILE = ROOT / "data" / "j_coefficients.json"
DIMS_FILE = ROOT / "data" / "monster_irrep_dims_partial.json"


HEAD_DECOMPOSITIONS = {
    1: {"multiplicities": [1, 1], "dim_indices": [0, 1]},
    2: {"multiplicities": [1, 1, 1], "dim_indices": [0, 1, 2]},
}


def main() -> None:
    j_coeffs = {int(k): v for k, v in json.loads(J_FILE.read_text()).items()}
    dims = json.loads(DIMS_FILE.read_text())["dimensions"]

    print("Monster irrep dimensions (head):")
    for i, d in enumerate(dims, start=1):
        print(f"  r_{i} = {d}")
    print()

    for n, decomp in HEAD_DECOMPOSITIONS.items():
        mults = decomp["multiplicities"]
        idx = decomp["dim_indices"]
        reconstructed = sum(m * dims[i] for m, i in zip(mults, idx))
        expected = j_coeffs[n]
        terms = " + ".join(
            f"{m}·{dims[i]}" if m != 1 else f"{dims[i]}"
            for m, i in zip(mults, idx)
        )
        status = "OK" if reconstructed == expected else "MISMATCH"
        print(f"dim V^♮_{n} = j_{n} = {expected}")
        print(f"           = {terms}")
        print(f"           = {reconstructed}  [{status}]")
        if reconstructed != expected:
            raise SystemExit(1)
        print()

    print("McKay's 1978 observation reproduced: 196884 = 196883 + 1.")
    print("Extended to grade 2: 21493760 = 21296876 + 196883 + 1.")


if __name__ == "__main__":
    main()
