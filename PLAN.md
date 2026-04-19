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

- **P1.1 done** (iter 1): j-invariant from E₄, E₆, Δ; first 12 coeffs match OEIS A000521; stored to q⁵⁰.
- **P1.2 partial** (iter 2): 7 of 194 irrep dims acquired. Full table blocked — no web source exposes beyond r₇, GAP/Sage not installed locally. Deferred until user installs GAP or a fuller source is found.
- **P1.3 done through grade 5** (iter 3): Conway-Norton decompositions of V^♮_n for n = 1, 2, 3, 4, 5 all verified from our own computed j-coefficients and the head irrep dimensions. Multiplicity table stored in `data/head_character_decomposition.json`. This is McKay's observation, extended four grades further — all from first principles within this repo.

## Next action

Three candidate directions, roughly ordered by ROI given the current blocker:

1. **P1.4 start — McKay-Thompson series for class 2A** (recommended). The T_g series for non-identity classes are the whole point of Conway-Norton: each is conjectured to be the Hauptmodul of a specific genus-zero subgroup of SL₂(ℝ). The 2A series T_{2A}(τ) has published q-expansion starting q⁻¹ + 4372 q + 96256 q² + 1240002 q³ + ... and corresponds to the genus-zero group Γ_0(2)+. Transcribe the first ~20 coefficients from a published source (Conway-Norton Table 3, or Ford-McKay-Norton 1994), store as `data/mckay_thompson/2A.json`, and verify structural properties we *can* check without needing to compute T_g from scratch: integer coefficients, correct leading behavior, match against character-twist 1+4371 = 4372 (head character on 2A-class).

2. **Head irreps characters on class 2A** — use the fact that Monster chi_1..chi_7 restricted to class 2A take specific integer values (1, 4371, -28, 275, -53008, 87038, 250810 or similar — need to verify against a source). If we have these, we can compute the 2A-twist of V^♮_n for n ≤ 5 using the multiplicities already stored, and compare to the 2A McKay-Thompson coefficients. This is another first-principles consistency check for moonshine.

3. **Unblock P1.2** — ask the user whether to `brew install gap` (~200MB, a few minutes). Worth doing once; unlocks everything downstream. Frame the ask next time and let the user decide.

Going with track 1 next iteration — it's reproducible from transcribed published data and doesn't require any new infrastructure.
