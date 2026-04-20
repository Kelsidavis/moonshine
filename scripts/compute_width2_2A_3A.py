"""Concrete width-2 McKay-Thompson computation for Monster class pair (2A, 3A).

Uses GAP class multiplication coefficients from /tmp/class_mult.txt together with
V^flat_n multiplicities derived through n=11 (iter 55) to compute the class-averaged
width-2 Fourier coefficients T(2, (2A, 3A); tau)_n for n = 1..9.
"""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def load_class_mult_2A_3A():
    """Return {c: k_{2a,3a}^c} from /tmp/class_mult.txt."""
    result = {}
    path = Path("/tmp/class_mult.txt")
    if not path.exists():
        return {}
    for line in path.read_text().splitlines():
        if not line or line.startswith("##"):
            continue
        parts = line.split(",")
        if len(parts) != 4:
            continue
        a, b, c, k = parts[0], parts[1], parts[2], int(parts[3])
        if a == "2a" and b == "3a":
            result[c] = k
    return result


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    cens = gap["centralizer_orders"]
    M_order = cens[0]

    # V^flat_9 and V^flat_10, V^flat_11
    derived = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())["grades"]
    grades = {}
    for n_str, info in derived.items():
        grades[int(n_str)] = {int(k): v for k, v in info["multiplicities"].items()}

    class_mult = load_class_mult_2A_3A()
    print(f"Class multiplication 2A * 3A distributes to {len(class_mult)} classes:")
    for c, k in sorted(class_mult.items(), key=lambda kv: -kv[1])[:10]:
        print(f"  {c}: k = {k}")

    # Compute class-averaged <chi_i(g_1 g_2)>_{2A, 3A} for each irrep i
    # = (1/|2A||3A|) * sum_c k_{2A,3A}^c * |c| * chi_i(c_rep)
    # where |c| = M_order / cens[c_idx]

    idx_2a = names.index("2a")
    idx_3a = names.index("3a")
    size_2A = M_order // cens[idx_2a]
    size_3A = M_order // cens[idx_3a]
    total_pairs = size_2A * size_3A
    print(f"\n|2A| = {size_2A}, |3A| = {size_3A}, |2A|·|3A| = {total_pairs}")

    # Sanity: sum over c of k_{a,b}^c * |c| should equal |a|·|b|.
    total_k_times_size = 0
    for c, k in class_mult.items():
        c_idx = names.index(c)
        total_k_times_size += k * (M_order // cens[c_idx])
    print(f"Sanity check: sum(k * |c|) = {total_k_times_size}, expected {total_pairs}, match = {total_k_times_size == total_pairs}")

    # Compute averaged chi_i(g_1 g_2) for i = 1..15
    def averaged_chi(i):
        total = Fraction(0)
        for c, k in class_mult.items():
            c_idx = names.index(c)
            c_size = M_order // cens[c_idx]
            chi_c = ct[i-1][c_idx]
            if isinstance(chi_c, int):
                total += Fraction(k * c_size * chi_c, total_pairs)
        return total

    # Compute T(2, (2A, 3A); tau)_n (averaged over pairs in classes) for n = 1..9
    print(f"\n{'n':<4} {'T(2, avg; tau)_n':<30}")
    for n in range(1, 12):
        # Get V^flat_n multiplicities (merge Conway-Norton n=1..5 with derived)
        if n <= 5:
            cn = json.loads((ROOT / "data/head_character_decomposition.json").read_text())["decompositions"]
            if str(n) in cn:
                V_n = {int(k): v for k, v in cn[str(n)].items()}
            else:
                continue
        else:
            if n not in grades:
                continue
            V_n = grades[n]

        chi_a_dot_b = Fraction(0)
        chi_product = Fraction(0)
        for i, m in V_n.items():
            chi_i_2a = ct[i-1][idx_2a]
            chi_i_3a = ct[i-1][idx_3a]
            if not isinstance(chi_i_2a, int) or not isinstance(chi_i_3a, int):
                continue
            chi_a_dot_b += m * chi_i_2a * chi_i_3a
            chi_product += m * averaged_chi(i)

        T2_n = chi_a_dot_b - chi_product
        print(f"{n:<4} {T2_n!s:<30}  (type: {'int' if T2_n.denominator == 1 else 'frac'})")


if __name__ == "__main__":
    main()
