# Plan

Goal: build from first principles a working computational understanding of monstrous moonshine, ending with reference datasets and notes that are useful to actual researchers in the area.

Tooling constraint: pure Python 3 (no sympy/sage on this machine yet). Exact arithmetic via `fractions.Fraction` and `int`. Defer installing Sage until the pure-Python path gets expensive.

## Current status (iter 113+)

**Major results achieved** — see `REPORT.md` and `README.md` for current deliverables. Summary:
- **V^♮_n uniquely derived for n = 1..24** (all 6 validation scripts pass)
- **h(χ_16) = h(χ_17) ≥ 25** rigorous
- **22 Galois-conjugate pairs absent** through n=24 (structural observation)
- **95 validated T_g eta-quotient formulas**
- **~6300+ mathematical identities verified** across 6 independent scripts

**Phase 1 done** — all P1.x goals achieved or exceeded. GAP was installed at iter 31. Full 194×194 character table loaded. 95 of 194 class T_g formulas discovered (eta-quotient ceiling for our approach).

**Current barrier**: n = 25 requires Smith Normal Form / Hermite Normal Form over integer null space, or theta-function-based T_g formulas for remaining classes (11A, 17A, 23A/B, ...). See `notes/next_steps.md`.

The rest of this document reflects the original phase-1 planning from iter 0; retained for historical context.

---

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
- **P1.4 — prime classes 2A, 3A, 5A, 7A, 13A** (iters 4-7): Bootstrapped χᵢ(g) for i ∈ {1,2,3,4,6} on each. Each grade-5 equation is underdetermined (χ₅ + χ₇).
  - **T_{pA} Hauptmoduln now computed from first principles** (iter 7): `scripts/eta_products.py` computes (η(τ)/η(pτ))^k + p^(k/2)·(η(pτ)/η(τ))^k + k with k = 24/(p-1). Works for p ∈ {2,3,5,7,13}, i.e. all primes where 24/(p-1) is an integer. This closed out transcription risk — in fact, it caught an iter-5 transcription typo in T_{3A}_5 (1761934 → correct 1741655).
  - **Happy Family table**, all values derived from our Monster data alone:
    | p  | χ₂(pA) | Centralizer | Quotient | Pattern |
    |----|--------|-------------|----------|---------|
    | 2  | 4371   | 2·B         | Baby Monster | = d(B) = 4371 (direct) |
    | 3  | 782    | 3·Fi₂₄'     | Fischer (triple cover has 783-irrep) | = 783 − 1 |
    | 5  | 133    | 5·HN        | Harada-Norton | = d(HN) = 133 (direct) |
    | 7  | 50     | 7·He        | Held | = 51 − 1 |
    | 13 | 11     | 13·L₃(3)    | L₃(3) (classical, *not* sporadic) | = 12 − 1 |
  - **Off-by-one sub-pattern**: direct match at p ∈ {2,5}, off-by-one at p ∈ {3,7,13}. The −1 for odd primes is likely an eigenvalue-decomposition artefact: central p acts by primitive p-th roots on part of the irrep, and the "fixed" + "twisted-and-paired" decomposition gives (minimal irrep dim) − 1.
  - **Extension to non-sporadic territory (13A)**: the Happy Family is inside the sporadics for p ∈ {2,3,5,7,11,…}, but for p=13 the centralizer quotient is L₃(3), a classical finite group. So moonshine-induced character value prediction extends *beyond* the Happy Family proper, into other minimal-faithful irreps of simple groups. Worth flagging as a direction.

## Next action

- **(c) done** (iter 8): `notes/happy_family.md` consolidates the pattern, the derivation chain, and the open questions. First real synthesis document.

- **(d) done** (iter 9): `scripts/pattern_check.py` runs the centralizer-quotient irrep-dim comparison. 13A is fully clean (3/3 direct matches), chi_4(2A) = 1139374 is a direct Baby Monster irrep, several other chi_3 values follow a "dim − chi_2" offset. Synthesis now in `notes/happy_family.md`.

- **(a) — 11A and other supersingular primes**: for p ∈ {11, 17, 19, 23, 29, 31, 41, 47, 59, 71}, k = 24/(p-1) isn't an integer so the simple closed-form fails. Need Conway-Norton's explicit Hauptmoduln — these are expressible as eta quotients of different shape (e.g. T_{11A}(τ) = η(τ)²η(11τ)² · (Dedekind ratio) + …). Transcribe or derive one at a time.

- **(b) — push to grade 6-7** for existing classes: needs V^♮_6 multiplicities. Gets us to χ_8, disentangles χ_5/χ_7. Probably worth doing after (d).

Going with (d) next iteration — it's cheap, builds on what we have, and answers open question #2 of the happy_family note directly.

## Open questions for future iterations

1. **Can we predict χ_i(pA) for i > 2 from sporadic-group irrep data?** For i=2 the pattern is clear (smallest non-trivial irrep dim); for i=3,4,6 the derived values must also encode Baby-Monster/Fi₂₄'/HN representation theory, but in a more complex way (restrictions, induced reps, twists). Worth investigating.
2. **Why only the "A" classes?** Each prime p has classes pA, pB (sometimes more). The A class typically has the "nicer" centralizer. Structural reason?
3. **Where does umbral moonshine enter?** Mathieu moonshine connects M₂₄ to a specific mock modular form. Our current framework handles monstrous moonshine; a parallel structure should exist for M₂₄ → K3 → umbral.

## Longer-term

P1.5 (not yet broken out): once we have 6-10 Monster classes bootstrapped, try to find χ_i values that match via different centralizers (cross-class structure), which is where group-theoretic "fusion" information becomes visible.
