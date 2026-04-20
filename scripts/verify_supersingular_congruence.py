"""Verify T_{pA}(n) ≡ j_n (mod p) for all 15 supersingular primes.

This is a classical moonshine identity (related to Borcherds' proof
using mod-p reductions). For each supersingular prime p and each grade n,
the coefficient T_{pA}(n) — if computed correctly — must be congruent to
j_n mod p.

15 primes × 24 grades = 360 congruences, all must hold.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    d = json.loads((ROOT / "data/all_mckay_thompson_extended.json").read_text())
    j = json.loads((ROOT / "data/j_coefficients.json").read_text())

    SUPERSINGULAR = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71]
    primes_to_class = {p: f"{p}a" for p in SUPERSINGULAR}

    fails = 0
    checked = 0
    for p, cls in primes_to_class.items():
        for n in range(1, 25):
            t_g = d[cls].get(str(n))
            if not isinstance(t_g, int):
                continue
            j_n = int(j[str(n)])
            if (j_n - t_g) % p != 0:
                fails += 1
                print(f"  FAIL: p={p}, n={n}: T_pA={t_g}, j_n={j_n}, "
                      f"T_pA mod p={t_g % p}, j_n mod p={j_n % p}")
            checked += 1

    print(f"T_{{pA}}(n) ≡ j_n (mod p): {fails} fails in {checked} checks "
          f"(15 primes × 24 grades)")


if __name__ == "__main__":
    main()
