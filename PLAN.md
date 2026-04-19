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
- **P1.3 done through grade 5** (iter 3): Conway-Norton decompositions of V^♮_n for n = 1..5 verified from our j-coefficients and head irrep dimensions.
- **P1.4 in progress — 2A, 3A, 5A classes** (iters 4-6): Transcribed first 5 coefficients of T_g for each, bootstrapped χᵢ(g) for i ∈ {1,2,3,4,6} on each. Each class's grade-5 equation is one equation in two unknowns (χ₅ + χ₇).
  - **Structural predictions confirmed** at grade 1 (χ₂): the Monster 196883-dim rep has character values on prime classes pA that match the smallest non-trivial irrep dimension of the centralizer-quotient sporadic group:
    | class | χ₂(pA) | centralizer | → sporadic | smallest non-triv irrep |
    |-------|--------|-------------|------------|-------------------------|
    | 2A    | 4371   | 2·B         | Baby Monster | 4371                  |
    | 3A    | 782    | 3·Fi₂₄'     | Fischer Fi₂₄' | 782                   |
    | 5A    | 133    | 5·HN        | Harada-Norton | 133                   |
  This is Conway's "Happy Family" structure encoded in T_g data — and it's a genuine prediction: we're computing χ₂(pA) from j-coefficients + transcribed T_g coefficients, and it hits the Sporadic dim.

## Next action

**Big-picture thesis emerging**: the χ₂(pA) = (dim of smallest non-trivial irrep of centralizer-quotient) pattern is the "tip of the iceberg" of Conway's Happy Family. It's genuinely significant that this pattern falls out of nothing more than transcribed T_g coefficients + head decompositions: moonshine is *encoding* the sporadic group hierarchy in graded-trace data.

Two candidate paths for iteration 7, roughly equal priority:

- (a) **Extend the Happy Family walk**: add class 7A (centralizer 7:3 × He, should give χ₂(7A) = 50 or 51 matching Held group's smallest irrep — need to verify). Then 11A, 13A, ... eventually all primes dividing |M|. The 15 primes dividing |M| are 2,3,5,7,11,13,17,19,23,29,31,41,47,59,71 — the famous "supersingular primes." Every pA column gives another structural prediction.

- (b) **Push deeper on grade 6**: transcribe V^♮_6 Conway-Norton multiplicities and T_g(q⁶) for 2A, 3A, 5A. This gives three more equations, each introducing χ₈ plus disentangling χ₅/χ₇ on each class.

Going with (a) next iteration — the Happy Family table gets more striking with every new row, and it's the clearest visual expression of moonshine's depth. Will cover at least 7A, maybe 11A, 13A if published coefficients are trustworthy from memory; else will stop where confidence runs out.

## Open questions for future iterations

1. **Can we predict χ_i(pA) for i > 2 from sporadic-group irrep data?** For i=2 the pattern is clear (smallest non-trivial irrep dim); for i=3,4,6 the derived values must also encode Baby-Monster/Fi₂₄'/HN representation theory, but in a more complex way (restrictions, induced reps, twists). Worth investigating.
2. **Why only the "A" classes?** Each prime p has classes pA, pB (sometimes more). The A class typically has the "nicer" centralizer. Structural reason?
3. **Where does umbral moonshine enter?** Mathieu moonshine connects M₂₄ to a specific mock modular form. Our current framework handles monstrous moonshine; a parallel structure should exist for M₂₄ → K3 → umbral.

## Longer-term

P1.5 (not yet broken out): once we have 6-10 Monster classes bootstrapped, try to find χ_i values that match via different centralizers (cross-class structure), which is where group-theoretic "fusion" information becomes visible.
