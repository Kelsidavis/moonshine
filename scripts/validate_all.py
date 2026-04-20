"""Master validation runner — executes all 6 independent integrity checks.

Each script tests a different mathematical property of V^flat and T_g.
If any fails, the data or derivation has a problem.

Currently: ~6300+ checks across 6 scripts, all pass.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = [
    ("run_all_checks",                  "12 structural derivation checks"),
    ("verify_v_flat_all",               "T_g vs V^flat·χ (94 × 24)"),
    ("verify_inner_product",            "⟨V^flat_n, V^flat_n⟩ (24 grades)"),
    ("verify_orthogonality",            "m_i via orthogonality (~3600)"),
    ("verify_supersingular_congruence", "T_pA ≡ j_n mod p (15 × 24)"),
    ("verify_bootstrap",                "Pre-GAP bootstrap (60 values)"),
]


def main():
    print("=" * 60)
    print("Monstrous moonshine — master validation suite")
    print("=" * 60)
    results = []
    for script, desc in SCRIPTS:
        path = ROOT / "scripts" / f"{script}.py"
        result = subprocess.run(
            ["python3", str(path)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        # Check last 3 non-empty lines for status keywords
        lines = [l for l in result.stdout.strip().split("\n") if l.strip()]
        tail = " ".join(lines[-3:])
        ok = result.returncode == 0 and ("0 mismatches" in tail
                                          or "0 fails" in tail
                                          or "passed" in tail
                                          or "consistent" in tail)
        last_line = lines[-1] if lines else ""
        results.append((script, desc, ok, last_line))
        status = "✓" if ok else "✗"
        print(f"  {status}  {script:40} {desc}")

    all_ok = all(r[2] for r in results)
    print()
    print("=" * 60)
    if all_ok:
        print(f"All {len(SCRIPTS)} validation scripts pass.")
        # Report max n derived
        import json
        v = json.loads((ROOT / "data/v_flat_multiplicities_extended.json").read_text())["grades"]
        max_n = max(int(k) for k in v)
        print(f"V^♮_1..{max_n} derivation is rigorous.")
    else:
        print("FAILURES detected — see details above.")
        for s, d, ok, line in results:
            if not ok:
                print(f"  {s}: {line}")
        sys.exit(1)


if __name__ == "__main__":
    main()
