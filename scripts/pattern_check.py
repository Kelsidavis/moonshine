"""Check whether derived chi_i(pA) values match irrep dimensions of the
centralizer-quotient group, per the happy_family.md open question #2.

For each Monster pA class g and each derived chi_i(g) (i in {3,4,6}), compare
against the list of centralizer-quotient G's irrep dimensions:

  * Direct match: chi_i(g) equals some dim d in G's list.
  * Offset match: chi_i(g) equals d - chi_2(g) or d - T_{pA}_1 for some d.
  * No obvious relation.

Reports each case and summarizes the pattern across classes.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CHAR_FILE = ROOT / "data" / "character_values_bootstrap.json"
IRREP_FILE = ROOT / "data" / "centralizer_quotient_irreps.json"
MT_DIR = ROOT / "data" / "mckay_thompson"


CLASS_TO_QUOTIENT = {
    "2A": "B",
    "2B": "Co_1",
    "3A": "Fi_24'",
    "4A": "Co_1",  # inherits via (4A)^2 = 2B
    "5A": "HN",
    "7A": "He",
    "13A": "L_3(3)",
}


def classify(chi_val: int, chi_2: int, t_1: int, dims: list[int]) -> str:
    """Return a short tag describing how chi_val relates to the irrep-dim list."""
    if chi_val in dims:
        return f"direct: {chi_val} in quotient-irrep list"
    for d in dims:
        if chi_val == d - 1:
            return f"offset-by-1: {chi_val} = {d} - 1"
        if chi_val == d + 1:
            return f"offset+1: {chi_val} = {d} + 1"
        if chi_val == d - chi_2:
            return f"minus-chi2: {chi_val} = {d} - {chi_2}"
        if chi_val == d - t_1:
            return f"minus-T_1: {chi_val} = {d} - {t_1}"
        if chi_val == d + chi_2:
            return f"plus-chi2: {chi_val} = {d} + {chi_2}"
    for d in dims:
        for e in dims:
            if chi_val == d + e:
                return f"sum: {chi_val} = {d} + {e}"
            if chi_val == d - e and e > 0 and d > e:
                return f"diff: {chi_val} = {d} - {e}"
            if chi_val == d * e and d > 1 and e > 1:
                return f"product: {chi_val} = {d} * {e}"
    return "no-match"


def main() -> None:
    chars = json.loads(CHAR_FILE.read_text())["classes"]
    irreps = json.loads(IRREP_FILE.read_text())["groups"]

    print(f"{'class':<6} {'chi_i':<8} {'value':<12} {'quotient':<10} {'classification'}")
    print("-" * 80)

    summary: dict[str, dict[str, int]] = {}
    for cls, quotient_name in CLASS_TO_QUOTIENT.items():
        if cls not in chars:
            continue
        derived = {int(i): v for i, v in chars[cls]["derived"].items()}
        chi_2 = derived.get(2)
        mt_coeffs = {
            int(k): v
            for k, v in json.loads((MT_DIR / f"{cls}.json").read_text())["coefficients"].items()
        }
        t_1 = mt_coeffs[1]
        dims = irreps[quotient_name]["irrep_dims"]

        summary[cls] = {"direct": 0, "offset-by-1": 0, "other-relation": 0, "no-match": 0}
        for i in (3, 4, 6):
            val = derived.get(i)
            if val is None:
                continue
            tag = classify(val, chi_2, t_1, dims)
            print(f"{cls:<6} chi_{i}   {val:<12} {quotient_name:<10} {tag}")
            if tag.startswith("direct"):
                summary[cls]["direct"] += 1
            elif tag.startswith("offset-by-1"):
                summary[cls]["offset-by-1"] += 1
            elif tag == "no-match":
                summary[cls]["no-match"] += 1
            else:
                summary[cls]["other-relation"] += 1

    print()
    print("Summary (of chi_3, chi_4, chi_6 relationship to quotient irrep-dim list):")
    header_row = f"{'class':<6} {'direct':<8} {'offset-1':<10} {'other-rel':<10} {'no-match':<10}"
    print(header_row)
    print("-" * len(header_row))
    for cls, counts in summary.items():
        print(f"{cls:<6} {counts['direct']:<8} {counts['offset-by-1']:<10} {counts['other-relation']:<10} {counts['no-match']:<10}")


if __name__ == "__main__":
    main()
