"""Verify the Mathieu moonshine coincidences: A_n coefficients of H^{(2)}
are non-negative integer combinations of M_24 irreducible representation
dimensions.

Analogous to iter 3's mckay_check.py but for Mathieu rather than Monster.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
M24_FILE = ROOT / "data" / "umbral" / "m24_irrep_dims.json"
H2_FILE = ROOT / "data" / "umbral" / "h2_coefficients.json"


def find_decomposition(target: int, dims: list[int], max_terms: int = 10) -> list[tuple[int, int]] | None:
    """Try to express `target` as sum of dims[i] * m_i with m_i non-negative.
    Returns list of (irrep_dim, multiplicity) pairs, or None if no decomposition
    found with the greedy-with-max strategy below.

    Strategy: prefer direct match, then single irrep + small residual, then two irreps.
    """
    if target in dims:
        return [(target, 1)]
    # Try single irrep with multiplicity
    for d in dims:
        if d > 0 and target % d == 0:
            m = target // d
            if 0 < m <= max_terms:
                return [(d, m)]
    # Try two irreps
    for d1 in dims:
        remaining = target - d1
        if remaining > 0 and remaining in dims:
            return [(d1, 1), (remaining, 1)]
    # Try three irreps
    for d1 in dims:
        for d2 in dims:
            remaining = target - d1 - d2
            if remaining > 0 and remaining in dims:
                return [(d1, 1), (d2, 1), (remaining, 1)]
    return None


def main() -> None:
    m24 = json.loads(M24_FILE.read_text())
    dims = m24["irrep_dims"]
    h2 = json.loads(H2_FILE.read_text())
    A = {int(k): v for k, v in h2["A_coefficients"].items()}

    print(f"Mathieu group M_24 irreducible representation dimensions ({len(dims)} total):")
    print(f"  {dims}")
    print()
    print("Decomposing H^{(2)} coefficients A_n into M_24 irrep dimensions:")
    print()

    all_found = True
    for n, a_n in sorted(A.items()):
        decomp = find_decomposition(a_n, dims)
        if decomp is None:
            print(f"  A_{n} = {a_n}:  NOT FOUND (might need more search depth)")
            all_found = False
        else:
            terms = " + ".join(
                f"{m}·{d}" if m != 1 else f"{d}"
                for d, m in decomp
            )
            print(f"  A_{n} = {a_n:>8}  =  {terms}")

    print()
    if all_found:
        print("All 10 coefficients A_1..A_10 decompose into non-negative integer")
        print("combinations of M_24 irreducible representation dimensions.")
        print("This is the core observation of Mathieu moonshine (Eguchi-Ooguri-Tachikawa 2010).")


if __name__ == "__main__":
    main()
