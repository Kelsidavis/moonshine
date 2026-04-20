"""Independent validation: character inner product sum.

For each derived V^♮_n, compute both:
  (A) Σ m_i^2 from our derived multiplicities
  (B) Σ_g T_g(n)^2 / |C(g)| from T_g signatures + GAP centralizer orders

These must be equal iff V^♮_n as Monster module is correct. Any wrong
multiplicity — including the Galois-pair m=0 claim — would cause mismatch.

|C(g)| computed via column orthogonality: |C(g)| = Σ_i |chi_i(g)|^2.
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

    mismatches = 0
    for n_str in sorted(v, key=int):
        n = int(n_str)
        mults = v[n_str]["multiplicities"]
        sum_m_sq = sum(m * m for m in mults.values())
        inner = Fraction(0)
        missing = 0
        for g_idx, g_name in enumerate(names):
            t_g = d_ext[g_name].get(str(n))
            if isinstance(t_g, int):
                inner += Fraction(t_g * t_g, C_orders[g_idx])
            else:
                missing += 1
        ok = (inner == Fraction(sum_m_sq))
        if not ok:
            mismatches += 1
            print(f"n={n}: MISMATCH Σ m^2 = {sum_m_sq}, inner = {inner}, missing = {missing}")

    print(f"n=1..{max(int(x) for x in v)}: {mismatches} mismatches across "
          f"{len(v)} grades (all match iff derivation is correct).")


if __name__ == "__main__":
    main()
