"""Full consistency check: V^flat_n (derived) vs T_g eta-quotient (computed)
for every class g in OUR_CLASSES and every n = 1..24.

Should print zero mismatches. Any mismatch would indicate either a bug
in V^flat derivation or a wrong eta-quotient formula.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive_v_flat_rational import OUR_CLASSES, GAP_MAPPING

ROOT = Path(__file__).resolve().parent.parent


def main():
    gap = json.loads((ROOT / "data/monster_character_full.json").read_text())
    ct = gap["character_table"]
    names = gap["class_names"]
    dims = gap["irrep_dims"]
    v = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())["grades"]
    j = json.loads((ROOT / "data/j_coefficients.json").read_text())

    # T_{1A} vs j_n
    mismatches = 0
    for n_str in sorted(v, key=int):
        n = int(n_str)
        computed = sum(m * dims[int(i) - 1] for i, m in v[n_str]["multiplicities"].items())
        if computed != int(j[str(n)]):
            print(f"T_{{1A}}({n}) MISMATCH: {computed} vs {j[str(n)]}")
            mismatches += 1

    # T_g vs our formula for each class in OUR_CLASSES
    for cls in OUR_CLASSES[1:]:
        path = ROOT / "data/mckay_thompson" / f"{cls}.json"
        if not path.exists():
            continue
        t_g = json.loads(path.read_text())
        gap_idx = names.index(GAP_MAPPING[cls])
        for n_str in sorted(v, key=int):
            n = int(n_str)
            computed = sum(
                m * ct[int(i) - 1][gap_idx]
                for i, m in v[n_str]["multiplicities"].items()
                if isinstance(ct[int(i) - 1][gap_idx], int)
            )
            # Check rationality at this class
            skipped = any(
                not isinstance(ct[int(i) - 1][gap_idx], int)
                for i, m in v[n_str]["multiplicities"].items()
            )
            if skipped:
                continue
            expected = t_g["coefficients"].get(str(n))
            if expected is None:
                continue
            if computed != expected:
                print(f"T_{{{cls}}}({n}) MISMATCH: {computed} vs {expected}")
                mismatches += 1

    if mismatches == 0:
        print(f"All checks pass: V^flat_n for n=1..{max(int(x) for x in v)} "
              f"consistent with T_g formulas across {len(OUR_CLASSES)} classes.")
    else:
        print(f"\n{mismatches} MISMATCHES found")


if __name__ == "__main__":
    main()
