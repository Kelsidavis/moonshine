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

from eta_products import compute_T_pA, compute_T_pB, compute_T_4A, compute_T_4B


ROOT = Path(__file__).resolve().parent.parent
MT_DIR = ROOT / "data" / "mckay_thompson"


STRUCTURAL_LABELS_A = {
    2: ("Gamma_0(2)+", "2.B", "Baby Monster"),
    3: ("Gamma_0(3)+", "3.Fi_24'", "Fischer Fi_24' (triple cover has a 783-dim irrep; chi_2(3A)=782 is the integer-trace residual)"),
    5: ("Gamma_0(5)+", "5.HN", "Harada-Norton"),
    7: ("Gamma_0(7)+", "7.He", "Held"),
    13: ("Gamma_0(13)+", "13.(L_3(3))", "PSL_3(3) / Q_13 non-sporadic"),
}

STRUCTURAL_LABELS_B = {
    2: ("Gamma_0(2)", "2^{1+24}.Co_1", "Conway group Co_1"),
    3: ("Gamma_0(3)", "3^{1+12}.2.Suz", "Suzuki sporadic (via 2.Suz)"),
    5: ("Gamma_0(5)", "5^{1+6}.2J_2.4", "Hall-Janko J_2 (via 2.J_2)"),
    7: ("Gamma_0(7)", "7^{1+4}.(3 x 2.S_7)", "non-sporadic (involves A_7/S_7)"),
    13: ("Gamma_0(13)", "13^{1+2}.(3 x 4.S_4)", "non-sporadic (small classical)"),
}

STRUCTURAL_LABELS_COMPOSITE = {
    "4A": ("Gamma_0(4)+", "4.(2^{11}:M_22.2 x S_3)", "Co_1 structure inherited via (4A)^2 = 2B"),
    "4B": ("Gamma_0(4)", "2 x (2^{1+22}.McL.2 x ?)", "related to McL or simpler structure"),
}


def _handle(p: int, suffix: str, computed: dict[int, int], labels: dict) -> None:
    """Write or verify a computed T_{p<suffix>} series against any existing JSON."""
    order = max(computed)
    file_label = f"{p}{suffix}"
    path = MT_DIR / f"{file_label}.json"

    if path.exists():
        existing = json.loads(path.read_text())
        stored = {int(k): v for k, v in existing["coefficients"].items()}
        mismatches = [(m, v, computed[m]) for m, v in stored.items() if m in computed and computed[m] != v]
        if mismatches:
            for m, old, new in mismatches:
                print(f"[{file_label}] MISMATCH at q^{m}: stored {old}, computed {new}")
            raise SystemExit(1)
        print(f"[{file_label}] {len(stored)} coeffs verified against eta-product computation.")
        merged = {**stored, **{m: v for m, v in computed.items() if m not in stored}}
        existing["coefficients"] = {str(m): v for m, v in sorted(merged.items())}
        existing["_computed_through"] = order
        existing.setdefault("_sources", [])
        if "eta-product formula (scripts/eta_products.py)" not in existing["_sources"]:
            existing["_sources"].append("eta-product formula (scripts/eta_products.py)")
        path.write_text(json.dumps(existing, indent=2))
    else:
        normalizer, centralizer, quotient = labels[p]
        formula_note = (
            "T_{pA}(tau) = (eta/eta_p)^k + p^(k/2)(eta_p/eta)^k + k, k = 24/(p-1)"
            if suffix == "A"
            else "T_{pB}(tau) = (eta/eta_p)^k + k, k = 24/(p-1)"
        )
        payload = {
            "_comment": f"Monster McKay-Thompson series T_{{{file_label}}}(tau). Hauptmodul for {normalizer}. Centralizer {centralizer}; quotient {quotient}.",
            "_sources": [
                "eta-product formula (scripts/eta_products.py)",
                f"Conway-Norton 1979: {formula_note}",
            ],
            "class": file_label,
            "normalizer_group": normalizer,
            "normalization": "moonshine (q^{-1} + 0 + sum_{n>=1} a_n q^n)",
            "coefficients": {str(m): v for m, v in sorted(computed.items())},
            "_computed_through": order,
        }
        path.write_text(json.dumps(payload, indent=2))
        print(f"[{file_label}] written fresh (through q^{order}); first coeffs: "
              f"q^1={computed[1]}, q^2={computed[2]}, q^3={computed[3]}")


def _handle_composite(label: str, computed: dict[int, int]) -> None:
    """Write or verify a composite-order class."""
    order = max(computed)
    path = MT_DIR / f"{label}.json"
    if path.exists():
        existing = json.loads(path.read_text())
        stored = {int(k): v for k, v in existing["coefficients"].items()}
        for m, v in stored.items():
            if m in computed and computed[m] != v:
                print(f"[{label}] MISMATCH at q^{m}: stored {v}, computed {computed[m]}")
                raise SystemExit(1)
        print(f"[{label}] {len(stored)} coeffs verified.")
        merged = {**stored, **{m: v for m, v in computed.items() if m not in stored}}
        existing["coefficients"] = {str(m): v for m, v in sorted(merged.items())}
        existing["_computed_through"] = order
        path.write_text(json.dumps(existing, indent=2))
        return

    normalizer, centralizer, quotient = STRUCTURAL_LABELS_COMPOSITE[label]
    if label == "4A":
        formula = "T_{4A}(tau) = (eta/eta_4)^8 + 256*(eta_4/eta)^8 + 8"
    elif label == "4B":
        formula = "T_{4B}(tau) = (eta/eta_4)^8 + 8"
    else:
        formula = "<TBD>"
    payload = {
        "_comment": f"Monster McKay-Thompson series T_{{{label}}}(tau). Hauptmodul for {normalizer}. Centralizer {centralizer}; quotient {quotient}.",
        "_sources": [
            "eta-product formula (scripts/eta_products.py)",
            f"Conway-Norton 1979 / derived form: {formula}",
        ],
        "class": label,
        "normalizer_group": normalizer,
        "normalization": "moonshine (q^{-1} + 0 + sum_{n>=1} a_n q^n)",
        "coefficients": {str(m): v for m, v in sorted(computed.items())},
        "_computed_through": order,
    }
    path.write_text(json.dumps(payload, indent=2))
    print(f"[{label}] written fresh (through q^{order}); first coeffs: "
          f"q^1={computed[1]}, q^2={computed[2]}, q^3={computed[3]}")


def main() -> None:
    order = 10
    for p in (2, 3, 5, 7, 13):
        _handle(p, "A", compute_T_pA(p, order), STRUCTURAL_LABELS_A)
        _handle(p, "B", compute_T_pB(p, order), STRUCTURAL_LABELS_B)

    _handle_composite("4A", compute_T_4A(order))
    _handle_composite("4B", compute_T_4B(order))

    print("\nAll T_{pA}, T_{pB} and T_{4A}, T_{4B} verified and/or written.")


if __name__ == "__main__":
    main()
