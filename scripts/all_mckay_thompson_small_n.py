"""Compute T_g(tau)_n for ALL 194 Monster classes at small n, using
  (a) Conway-Norton V^flat_n multiplicities (n = 1..5) from our transcribed data
  (b) full Monster character table from GAP.

T_g(q)_n = sum_i m_{n,i} * chi_i(g).

This gives us authoritative T_g series for EVERY Monster class at n = 1..5 —
including the 10 supersingular primes whose Hauptmoduln our eta-quotient
machinery couldn't compute directly.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
GAP_FILE = ROOT / "data" / "monster_character_full.json"
DECOMP_FILE = ROOT / "data" / "head_character_decomposition.json"
OUT_FILE = ROOT / "data" / "all_mckay_thompson_small_n.json"


def main() -> None:
    gap = json.loads(GAP_FILE.read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]

    decomp = {
        int(n): {int(i): m for i, m in d.items()}
        for n, d in json.loads(DECOMP_FILE.read_text())["decompositions"].items()
    }

    # Precompute T_g_n for every class g, for n in {1, 2, 3, 4, 5}.
    # T_g_n = sum_i m_{n,i} * chi_i(g).
    result: dict[str, dict[str, object]] = {}
    for g_idx, g_name in enumerate(names):
        series: dict[str, int] = {"-1": 1, "0": 0}
        for n in sorted(decomp):
            mults = decomp[n]
            total = 0
            ok = True
            for i_str, m in mults.items():
                chi = ct[int(i_str) - 1][g_idx]
                if not isinstance(chi, int):
                    ok = False
                    break
                total += m * chi
            if ok:
                series[str(n)] = total
            else:
                series[str(n)] = f"non-int (involves roots of unity)"
        result[g_name] = series

    OUT_FILE.write_text(json.dumps(result, indent=2))
    print(f"Wrote {OUT_FILE}")
    print()

    # Highlight supersingular-prime T_{pA}_1 values
    supers = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71]
    orders = gap["orders"]
    print("T_{pA}(q)_1..5 for supersingular primes (1 + chi_2 + ... higher graded traces):")
    print(f"{'p':<4} {'class':<6} {'T_1':<10} {'T_2':<12} {'T_3':<14} {'T_4':<16} {'T_5':<18}")
    print("-" * 80)
    for p in supers:
        for idx, (nm, o) in enumerate(zip(names, orders)):
            if o == p:
                series = result[nm]
                vals = [series[str(n)] for n in (1, 2, 3, 4, 5)]
                print(f"{p:<4} {nm:<6} " + " ".join(f"{v!s:<12}" for v in vals))
                break

    # Cross-check: T_{1A}_n should equal j_n exactly.
    print()
    print("Cross-check: T_{1A}_n should match j_n from our iter-1 computation:")
    j_file = ROOT / "data" / "j_coefficients.json"
    j_coeffs = json.loads(j_file.read_text())
    j_coeffs = {int(k): v for k, v in j_coeffs.items()}
    for n in range(1, 6):
        lhs = result["1a"][str(n)]
        rhs = j_coeffs[n]
        status = "OK" if lhs == rhs else "MISMATCH"
        print(f"  T_{{1A}}_{n} = {lhs} ; j_{n} = {rhs} ; {status}")


if __name__ == "__main__":
    main()
