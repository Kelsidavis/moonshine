# Plan

Goal: build from first principles a working computational understanding of monstrous moonshine, ending with reference datasets and notes that are useful to actual researchers in the area.

Tooling constraint: pure Python 3 (no sympy/sage on this machine yet). Exact arithmetic via `fractions.Fraction` and `int`. Defer installing Sage until the pure-Python path gets expensive.

## Phase 1 — Foundational computations

**P1.1** j-invariant q-expansion to order 200
  - Implement E₄, E₆ as power series over ℚ
  - Compute Δ = (E₄³ − E₆²)/1728, j = E₄³/Δ
  - Verify leading terms against OEIS A000521: 1, 196884, 21493760, 864299970, 20245856256, …
  - Artifact: `data/j_coefficients.json`

**P1.2** Monster character table ingestion
  - Source: ATLAS of Finite Groups (194 conjugacy classes, 194 irreps)
  - Machine-readable form (CSV) with class names, orders, centralizer orders, irrep dimensions
  - Artifact: `data/monster_character_table.csv`, `data/monster_irrep_dims.json`

**P1.3** McKay decomposition check
  - Verify c₁ = 196884 = 196883 + 1
  - Verify c₂ = 21493760 = 21296876 + 196883 + 1
  - Verify c₃ = 864299970 = 842609326 + 21296876 + 2·196883 + 2·1
  - Extend: decompose c_n for n ≤ 10 into non-negative integer combinations of irrep dimensions
  - Artifact: `data/head_character_decomposition.json`

**P1.4** All 194 McKay-Thompson series to order 50
  - Source: Conway-Norton original tables + modern references (Gannon's book)
  - Store coefficients, genus-zero group Γ_g, Hauptmodul normalization
  - Artifact: `data/mckay_thompson/<class>.json`

## Phase 2 — Verification

**P2.1** Hauptmodul check — verify each T_g is invariant under its conjectural Γ_g on a fundamental domain
**P2.2** Norton replication formulae — check numerically at several (m,n)
**P2.3** Borcherds denominator identity — reproduce the finite check at small weights

## Phase 3 — Exploration

**P3.1** Umbral moonshine — collect all 23 cases' published coefficients, normalize format
**P3.2** Sporadic scan — for each sporadic group, check character-table coefficient sums against known mock modular form databases for unnoticed coincidences
**P3.3** Extend umbral coefficient tables beyond published ranges

## Phase 4 — Synthesis

**P4.1** Structured notes: moonshine → VOAs → Borcherds algebras → string theory — one coherent exposition
**P4.2** Catalog of open conjectures accessible to computation
**P4.3** Publish datasets with documentation

## Current state

- **P1.1 done** (iteration 1, 2026-04-19): `scripts/j_invariant.py` reproduces j-invariant coefficients from E₄, E₆ via Δ. Verified against first 12 published coefficients (OEIS A000521). Computed through q⁵⁰; stored in `data/j_coefficients.json`.
- **P1.2 next**: Monster character table ingestion.

## Next action

Obtain the Monster irreducible representation dimensions (all 194) as structured data. Minimum viable: the 194 dimensions as a sorted JSON list, sourced from ATLAS. Stretch: full 194×194 character table.

After that, P1.3: decompose j-coefficients into non-negative integer combinations of those dimensions (ILP or greedy against the Conway-Norton head-character table).
