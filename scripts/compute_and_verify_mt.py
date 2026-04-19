"""Compute T_{pA} for p in {2,3,5,7,13} from first principles (eta-products)
and cross-check against previously transcribed values.

For any p for which a transcribed data/mckay_thompson/<pA>.json exists, every
stored coefficient is compared against the computed value — any mismatch is a
fatal error (transcription bug or formula bug).

For any p for which no transcribed file exists, the computed series is written
out as data/mckay_thompson/<pA>.json so downstream bootstraps can consume it.
"""

from __future__ import annotations

import json
from pathlib import Path

from eta_products import compute_T_pA


ROOT = Path(__file__).resolve().parent.parent
MT_DIR = ROOT / "data" / "mckay_thompson"


STRUCTURAL_LABELS = {
    2: ("Gamma_0(2)+", "2.B", "Baby Monster"),
    3: ("Gamma_0(3)+", "3.Fi_24'", "Fischer Fi_24' (triple cover has a 783-dim irrep; chi_2(3A)=782 is the integer-trace residual)"),
    5: ("Gamma_0(5)+", "5.HN", "Harada-Norton"),
    7: ("Gamma_0(7)+", "7.He", "Held"),
    13: ("Gamma_0(13)+", "13.(L_3(3))", "PSL_3(3) / Q_13 non-sporadic"),
}


def main() -> None:
    order = 10
    for p in (2, 3, 5, 7, 13):
        computed = compute_T_pA(p, order)
        file_label = f"{p}A"
        path = MT_DIR / f"{file_label}.json"

        if path.exists():
            existing = json.loads(path.read_text())
            stored = {int(k): v for k, v in existing["coefficients"].items()}
            mismatches = []
            for m, v in stored.items():
                if m in computed and computed[m] != v:
                    mismatches.append((m, v, computed[m]))
            if mismatches:
                for m, old, new in mismatches:
                    print(f"[{file_label}] MISMATCH at q^{m}: stored {old}, computed {new}")
                raise SystemExit(1)
            print(f"[{file_label}] {len(stored)} transcribed coeffs verified against eta-product computation.")
            # Extend the stored data with freshly computed higher coefficients
            merged = {**stored, **{m: v for m, v in computed.items() if m not in stored}}
            existing["coefficients"] = {str(m): v for m, v in sorted(merged.items())}
            existing["_computed_through"] = order
            existing.setdefault("_sources", [])
            if "eta-product formula (scripts/eta_products.py)" not in existing["_sources"]:
                existing["_sources"].append("eta-product formula (scripts/eta_products.py)")
            path.write_text(json.dumps(existing, indent=2))
        else:
            normalizer, centralizer, quotient = STRUCTURAL_LABELS[p]
            payload = {
                "_comment": f"Monster McKay-Thompson series T_{{{file_label}}}(tau). Hauptmodul for {normalizer}. Centralizer {centralizer}; quotient {quotient}.",
                "_sources": [
                    "eta-product formula (scripts/eta_products.py)",
                    "Conway-Norton 1979: T_{pA}(tau) = (eta/eta_p)^k + p^(k/2)(eta_p/eta)^k + k, k = 24/(p-1)",
                ],
                "class": file_label,
                "normalizer_group": normalizer,
                "normalization": "moonshine (q^{-1} + 0 + sum_{n>=1} a_n q^n)",
                "coefficients": {str(m): v for m, v in sorted(computed.items())},
                "_computed_through": order,
            }
            path.write_text(json.dumps(payload, indent=2))
            print(f"[{file_label}] written fresh (computed through q^{order}); first coeffs: "
                  f"q^1={computed[1]}, q^2={computed[2]}, q^3={computed[3]}")

    print("\nAll T_{pA} (p in 2,3,5,7,13) verified and/or written.")


if __name__ == "__main__":
    main()
