"""For each of the 15 supersingular primes p, compute:
  - V(pA) = set of integer chi-values on pA class
  - Expected dim residues mod p: {v mod p : v in V(pA)}
  - Actual distribution of 194 Monster irrep dims mod p
  - Verify that actual residues are subset of expected (up to Galois-irrational exceptions)
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    orders = gap["orders"]
    dims = gap["irrep_dims"]

    supers = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71]

    print(f"{'p':<4} {'|V(pA)|':<10} {'|expected residues|':<22} {'|observed residues|':<22} {'coverage'}")
    print("-" * 80)

    for p in supers:
        # Find pA class
        idx = None
        for i, (nm, o) in enumerate(zip(names, orders)):
            if o == p:
                idx = i
                break

        # V(pA)
        V_pA = {ct[i][idx] for i in range(194) if isinstance(ct[i][idx], int)}
        n_non_int = sum(1 for i in range(194) if not isinstance(ct[i][idx], int))

        # Expected residues mod p: {v mod p : v in V(pA)}
        expected_residues = {v % p for v in V_pA}

        # Observed residues: {d mod p : d in irrep_dims}
        observed_residues = {d % p for d in dims}

        # Coverage: fraction of 194 dims whose mod-p residue is in expected set
        in_expected = sum(1 for d in dims if (d % p) in expected_residues)

        status = f"{in_expected}/194"
        if in_expected == 194:
            status += " (perfect)"
        elif 194 - in_expected == n_non_int:
            status += f" (exceptions = irrational chi count {n_non_int})"

        print(f"{p:<4} {len(V_pA):<10} {len(expected_residues):<22} {len(observed_residues):<22} {status}")


if __name__ == "__main__":
    main()
