"""Assemble the partial Monster character table we've derived, and verify the
generalized Atkin-Lehner identity chi_i(pA) - chi_i(pB) = p^(k/2) * c_i(k).

Outputs:
  * data/monster_character_partial.csv  — tidy 7 x 11 table
  * Prints a summary of chi_i(pA) - chi_i(pB) / p^(k/2) for i in {2,3,4,6},
    showing the "multiplier" pattern.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CHAR_FILE = ROOT / "data" / "character_values_bootstrap.json"
DIMS_FILE = ROOT / "data" / "monster_irrep_dims_partial.json"
OUT_CSV = ROOT / "data" / "monster_character_partial.csv"


CLASSES = ["1A", "2A", "2B", "3A", "3B", "4A", "4B", "5A", "5B", "7A", "7B", "13A", "13B"]
IRREPS = [1, 2, 3, 4, 6]  # chi_5, chi_7 currently underdetermined


def build_table() -> dict[int, dict[str, int]]:
    dims = json.loads(DIMS_FILE.read_text())["dimensions"]
    chars = json.loads(CHAR_FILE.read_text())["classes"]

    table: dict[int, dict[str, int]] = {}
    for i in IRREPS:
        row: dict[str, int] = {}
        row["1A"] = dims[i - 1]  # chi_i(1A) = r_i (trivial class = dimension)
        for cls in CLASSES:
            if cls == "1A":
                continue
            derived = {int(j): v for j, v in chars[cls]["derived"].items()}
            row[cls] = derived[i]
        table[i] = row
    return table


def write_csv(table: dict[int, dict[str, int]]) -> None:
    with OUT_CSV.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["irrep", "dim"] + CLASSES)
        dims = json.loads(DIMS_FILE.read_text())["dimensions"]
        for i in IRREPS:
            w.writerow([f"chi_{i}", dims[i - 1]] + [table[i][c] for c in CLASSES])


def check_ak_lehner(table: dict[int, dict[str, int]]) -> None:
    """For each (N, i), compute chi_i(NA) - chi_i(NB), divide by N^(k/2), and
    print the multiplier. Expected to depend only on (k, i), not on N.

    k = 24/gcd(N-1, 24) for integer-k cases: N in {2,3,4,5,7,13} give
    k in {24,12,8,6,4,2}.
    """
    print("\nGeneralized Atkin-Lehner differences (across Fricke pairs (NA, NB)):")
    print(f"{'N':<4} {'k':<4} {'N^(k/2)':<12} {'chi_2 mult':<12} {'chi_3 mult':<12} {'chi_4 mult':<12} {'chi_6 mult':<12}")
    print("-" * 80)
    for N, k in [(2, 24), (3, 12), (4, 8), (5, 6), (7, 4), (13, 2)]:
        Nk2 = N ** (k // 2)
        line = [N, k, Nk2]
        for i in (2, 3, 4, 6):
            diff = table[i][f"{N}A"] - table[i][f"{N}B"]
            if diff % Nk2 != 0:
                line.append(f"NON-INT: {diff}/{Nk2}")
            else:
                line.append(diff // Nk2)
        print(f"{line[0]:<4} {line[1]:<4} {line[2]:<12} {line[3]!s:<12} {line[4]!s:<12} {line[5]!s:<12} {line[6]!s:<12}")

    print()
    print("Predicted closed forms (valid where p >= 3 for chi_4, p >= 4 for chi_6):")
    print(f"{'k':<4} {'chi_2 mult = 1':<18} {'chi_3 mult = k-1':<20} {'chi_4 mult = (k+2)(k-1)/2':<28} {'chi_6 mult':<20}")
    print("-" * 80)
    for k in (24, 12, 8, 6, 4, 2):
        c2 = 1
        c3 = k - 1
        c4 = (k + 2) * (k - 1) // 2
        c6 = k * (k + 1) * (k + 8) // 6 - (2 * k + 1) - (k + 2) * (k - 1) // 2
        print(f"{k:<4} {c2:<18} {c3:<20} {c4:<28} {c6:<20}")

    print(
        "\n"
        "Expected identities (derivable from the eta-product formulas):\n"
        "  chi_2 multiplier = 1                 (grade-1 coefficient of (eta_p/eta)^k · p^{-k/2})\n"
        "  chi_3 multiplier = k - 1             (via V^flat_2 = chi_1 + chi_2 + chi_3)\n"
        "  chi_4, chi_6 multipliers are polynomials in k from the q-expansion of\n"
        "  (eta_p/eta)^k at grades 2 and 4 respectively, combined with V^flat_n multiplicities.\n"
    )


def main() -> None:
    table = build_table()
    write_csv(table)
    print(f"Wrote {OUT_CSV}")

    # Pretty-print the full table
    dims = json.loads(DIMS_FILE.read_text())["dimensions"]
    print(f"\nPartial Monster character table (chi_i(class), rows = irreps, cols = classes):\n")
    header = f"{'irrep':<8} {'dim':<16} " + "".join(f"{c:>12} " for c in CLASSES)
    print(header)
    print("-" * len(header))
    for i in IRREPS:
        print(f"chi_{i:<5} {dims[i-1]:<16} " + "".join(f"{table[i][c]:>12} " for c in CLASSES))

    check_ak_lehner(table)


if __name__ == "__main__":
    main()
