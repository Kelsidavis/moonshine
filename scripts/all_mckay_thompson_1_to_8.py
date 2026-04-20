"""Compute T_g(q)_n for all 194 Monster classes at grades n = -1, 0, 1, ..., 8.

Uses:
  - Conway-Norton V^flat_n for n = 1..5 (iter 3, transcribed)
  - Derived V^flat_n for n = 6, 7, 8 (iter 33, from our data + GAP)
  - GAP's full Monster character table (iter 31)

Produces a 194 x 10 matrix (classes x grades from n=-1 to n=8).
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    gap = json.loads((ROOT / "data" / "monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]

    # Load V^flat_n multiplicities for n = 1..5 (Conway-Norton) and n = 6..8 (derived).
    cn = json.loads((ROOT / "data" / "head_character_decomposition.json").read_text())["decompositions"]
    derived = json.loads((ROOT / "data" / "v_flat_multiplicities_6_to_10.json").read_text())["grades"]

    v_flat = {}
    for n_str, d in cn.items():
        v_flat[int(n_str)] = {int(k): v for k, v in d.items()}
    for n_str, info in derived.items():
        n = int(n_str)
        v_flat[n] = {int(k): v for k, v in info["multiplicities"].items()}

    grades = sorted(v_flat.keys())
    assert grades == [1, 2, 3, 4, 5, 6, 7, 8], grades

    result = {}
    for g_idx, g_name in enumerate(names):
        series = {"-1": 1, "0": 0}
        for n in grades:
            total = 0
            ok = True
            for i_str, m in v_flat[n].items():
                v = ct[i_str - 1][g_idx]
                if not isinstance(v, int):
                    ok = False
                    break
                total += m * v
            series[str(n)] = total if ok else "non-int"
        result[g_name] = series

    out_path = ROOT / "data" / "all_mckay_thompson_1_to_8.json"
    out_path.write_text(json.dumps(result, indent=2))
    print(f"Wrote {out_path}")

    # Cross-check T_{1A}_n = j_n.
    j_coeffs = json.loads((ROOT / "data" / "j_coefficients.json").read_text())
    all_ok = True
    for n in grades:
        lhs = result["1a"][str(n)]
        rhs = j_coeffs[str(n)]
        if lhs != rhs:
            all_ok = False
            print(f"  T_{{1A}}_{n} = {lhs} != j_{n} = {rhs}")
    if all_ok:
        print(f"Cross-check T_{{1A}}_n = j_n passes for n = 1..8.")

    # Highlight supersingular primes
    supers = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71]
    orders = gap["orders"]
    print()
    print("T_{pA} for all 15 supersingular primes at grades 1..8:")
    print(f"{'p':<4} {'T_1':<8} {'T_2':<10} {'T_3':<12} {'T_4':<14} {'T_5':<16} {'T_6':<18} {'T_7':<20} {'T_8':<22}")
    print("-" * 120)
    for p in supers:
        for idx, (nm, o) in enumerate(zip(names, orders)):
            if o == p:
                vals = [result[nm][str(n)] for n in range(1, 9)]
                print(f"{p:<4} " + " ".join(f"{v!s:<20}" for v in vals))
                break


if __name__ == "__main__":
    main()
