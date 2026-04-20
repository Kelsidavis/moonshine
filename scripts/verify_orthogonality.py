"""Verify character orthogonality: m_i(n) = Σ_g T_g(n) · chi_i(g) / |C(g)|.

Classical result: multiplicity of irrep chi_i in a module M is
    <chi_M, chi_i> = (1/|G|) Σ_g chi_M(g) conj(chi_i(g))
                   = Σ_classes g |class|/|G| · chi_M(g) conj(chi_i(g))
                   = Σ_classes g chi_M(g) conj(chi_i(g)) / |C(g)|

For V^♮_n, chi_M(g) = T_g(n). For each rational-everywhere irrep chi_i,
compute the orthogonality sum and compare to our derived m_i(n).

Any mismatch would indicate either (a) wrong V^♮_n multiplicity,
(b) wrong T_g signature, or (c) GAP character table error.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive_v_flat_galois import eval_gap_cyc

ROOT = Path(__file__).resolve().parent.parent


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    v = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())["grades"]
    d_ext = json.loads((ROOT / "data/all_mckay_thompson_extended.json").read_text())

    def centralizer_order(idx):
        total = 0
        for i in range(len(ct)):
            val = ct[i][idx]
            if isinstance(val, int):
                total += val * val
            else:
                c = eval_gap_cyc(val)
                total += int(round((c.conjugate() * c).real))
        return total

    C_orders = [centralizer_order(g) for g in range(len(names))]

    total_mismatches = 0
    for n_str in sorted(v, key=int):
        n = int(n_str)
        mults_derived = v[n_str]["multiplicities"]
        mismatches = 0
        for i in range(len(ct)):
            # Only test rational-everywhere irreps (need chi_i(g) integer for all g)
            if not all(isinstance(ct[i][g], int) for g in range(len(names))):
                continue
            mi = Fraction(0)
            skip = False
            for g in range(len(names)):
                t_g = d_ext[names[g]].get(str(n))
                if not isinstance(t_g, int):
                    skip = True
                    break
                mi += Fraction(t_g * ct[i][g], C_orders[g])
            if skip:
                continue
            if mi.denominator != 1 or int(mi) != mults_derived.get(str(i + 1), 0):
                mismatches += 1
        if mismatches > 0:
            print(f"n={n}: {mismatches} orthogonality mismatches")
        total_mismatches += mismatches

    print(f"Total across n=1..{max(int(x) for x in v)}: {total_mismatches} mismatches")


if __name__ == "__main__":
    main()
