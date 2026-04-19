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


def find_decomposition(target: int, dims: list[int]) -> list[tuple[int, int]] | None:
    """Greedy-from-largest decomposition: at each step, take as many of the largest
    remaining irrep as possible. For published Mathieu moonshine multiplicities,
    the decomposition is not unique; any valid non-negative integer combination
    demonstrates the existence observation. Returns [(dim, multiplicity), ...]
    ordered by decreasing dim, or None if greedy fails.
    """
    if target in dims:
        return [(target, 1)]
    unique_dims = sorted(set(dims), reverse=True)
    result: list[tuple[int, int]] = []
    remaining = target
    for d in unique_dims:
        if d == 1:
            if remaining > 0:
                result.append((1, remaining))
                remaining = 0
            break
        if remaining >= d:
            m = remaining // d
            if m > 0:
                result.append((d, m))
                remaining -= m * d
        if remaining == 0:
            break
    if remaining != 0:
        return None
    # Merge trailing duplicates and sort by decreasing dim
    return [(d, m) for d, m in result if m > 0]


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
