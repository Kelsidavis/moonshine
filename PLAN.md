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
- **P1.4 in progress — 2A, 3A classes** (iters 4-5): Transcribed first 5 coefficients each of T_{2A} (Hauptmodul for Γ₀(2)⁺) and T_{3A} (Hauptmodul for Γ₀(3)⁺). Bootstrapped Monster character values on both classes from moonshine consistency:
    - 2A: χ₁=1, χ₂=4371, χ₃=91884, χ₄=1139374, χ₆=9362495; constraint χ₅+χ₇=62489366
    - 3A: χ₁=1, χ₂=7**82**, χ₃=7889, χ₄=55912, χ₆=297482; constraint χ₅+χ₇=1325047
  χ₂(2A)=4371 and χ₂(3A)=782 hit the expected values from the *centralizer* structure (2·B → Baby Monster, 3·Fi₂₄' → Fischer group). These are non-trivial cross-checks that moonshine self-consistency is working correctly on our data.

## Next action

**Immediate**: disentangle χ₅(2A) and χ₇(2A).

Need one more independent equation in those two unknowns. Two candidate paths:

- (a) Transcribe Conway-Norton V^♮_6 multiplicities and T_{2A}_6. V^♮_6 almost certainly involves χ₅, χ₇, and introduces χ₈; so the n=6 equation has three unknowns (χ₅, χ₇, χ₈). Combined with n=5 that's 2 equations in 3 unknowns — still underdetermined, but it pushes the boundary forward.
- (b) Do the same bootstrap for a second conjugacy class (e.g. 3A, T_{3A} Hauptmodul for Γ₀(3)+). At n=5 we'd recover χ₅(3A) + χ₇(3A) = (something). That doesn't directly help disentangle χ₅(2A) vs χ₇(2A), but sets up orthogonality relations from the character table that constrain all of it globally.
- (c) Accept one transcribed external value and call it done. e.g. Conway-Norton Table A lists χ_i values; record χ_5(2A) externally and derive χ_7(2A) algebraically.

Going with (a) next iteration: cleaner, stays inside the moonshine framework, and generates more data anyway.

**Parallel track**: if user agrees, `brew install gap` and use CharacterTable("M"). Unblocks everything including direct verification of derived χᵢ(2A) values.
