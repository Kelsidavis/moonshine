"""Run every verification we've built. A single-command "does everything still work?"
check. Exits with non-zero status if any verification fails.

Covers:
  1. j-invariant: first 12 coefficients match OEIS A000521 (scripts/j_invariant.py)
  2. Conway-Norton V^flat_n decomposition for n = 1..5 (scripts/mckay_check.py)
  3. McKay-Thompson series transcription cross-check vs eta-product computation (scripts/compute_and_verify_mt.py)
  4. Structural expectations for chi_2 (scripts/derive_char_values.py STRUCTURAL_EXPECTATIONS)
  5. Atkin-Lehner multiplier closed forms (scripts/prove_multiplier_formulas.py)
  6. Sign-twist identities T_{4A}(tau) = -T_{2B}(tau+1/2) and T_{4B}(tau+1/2) = -T_{4B}(tau)
  7. Mathieu moonshine: A_n decompose into M_24 irrep dims (scripts/verify_mathieu_moonshine.py)
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


CHECKS = [
    ("j-invariant coefficients", "j_invariant.py"),
    ("Conway-Norton V^flat_n decomposition", "mckay_check.py"),
    ("McKay-Thompson series eta-product verification", "compute_and_verify_mt.py"),
    ("Character value bootstrap + structural expectations", "derive_char_values.py"),
    ("Atkin-Lehner multiplier closed forms", "prove_multiplier_formulas.py"),
    ("Sign twist: T_{4A} = -T_{2B}(tau+1/2)", "verify_sign_twist.py"),
    ("Self-twist: T_{4B}(tau+1/2) = -T_{4B}(tau)", "verify_4B_self_twist.py"),
    ("k-colored partition identity for multipliers", "verify_colored_partitions.py"),
    ("Mathieu moonshine A_n into M_24 irreps", "verify_mathieu_moonshine.py"),
    ("Bootstrap values match GAP char table", "verify_against_gap.py"),
    ("Derive V^flat_n multiplicities for n=6,7,8", "derive_v_flat_n.py"),
    ("Compute T_g for all 194 classes at grades 1..8", "all_mckay_thompson_1_to_8.py"),
]


def main() -> None:
    env = {"PYTHONPATH": str(SCRIPTS)}

    print("=" * 70)
    print("Moonshine project: running all verifications")
    print("=" * 70)
    print()

    failures = []
    for label, script in CHECKS:
        path = SCRIPTS / script
        print(f"  [{label}]")
        result = subprocess.run(
            [sys.executable, str(path)],
            cwd=ROOT,
            env={**__import__("os").environ, **env},
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            failures.append(label)
            print(f"    FAIL (exit {result.returncode})")
            if result.stderr:
                print(f"    stderr: {result.stderr[:400]}")
        else:
            # Just print a one-line summary of each script's last meaningful output
            lines = result.stdout.strip().split("\n")
            summary = lines[-1] if lines else "(no output)"
            print(f"    OK — {summary[:100]}")
    print()
    print("=" * 70)
    if failures:
        print(f"FAILURES: {len(failures)}")
        for f in failures:
            print(f"  - {f}")
        raise SystemExit(1)
    print(f"All {len(CHECKS)} verifications passed.")
    print("=" * 70)


if __name__ == "__main__":
    main()
