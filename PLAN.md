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

- **P1.1 done** (iter 1): `scripts/j_invariant.py` reproduces j-invariant from E₄, E₆ via Δ. First 12 coeffs match OEIS A000521 exactly; stored to q⁵⁰ in `data/j_coefficients.json`.
- **P1.2 partial** (iter 2): First 7 Monster irrep dimensions acquired from Wikipedia (r₁=1, r₂=196883, r₃=21296876, r₄=842609326, r₅=18538750076, r₆=19360062527, r₇=293553734298). Stored in `data/monster_irrep_dims_partial.json`. Full 194-dim list blocked: OEIS returns 403 to WebFetch, ATLAS online has only modular reps, Wikipedia only lists the head. **Next acquisition path**: user runs GAP locally with `CharacterTable("M")` and commits output, or find a raw mirror.
- **P1.3 partial** (iter 2): `scripts/mckay_check.py` reproduces McKay's 196884 = 196883 + 1 *from first principles* (j-coeffs computed in iter 1 + irrep dims from iter 2). Extended to grade 2: 21493760 = 21296876 + 196883 + 1. Grades 3+ require more irreps and the published head-character multiplicities.

## Next action

Two parallel tracks:

1. **Unblock P1.2 fully**: write `scripts/parse_gap_monster.py` that can ingest GAP's output format for `CharacterTable("M")`. Ask the user to run GAP (it's likely on their system or easily installable via homebrew: `brew install gap`). Even if GAP is missing, the parser is reusable for any character table later.

2. **Extend P1.3 with head-character table**: Conway-Norton published the multiplicities m_{i,n} in V^♮_n = ⊕ m_{i,n} · V_i for small n. Manually transcribe the published tables for n=3,4,5,6,7 and verify each dim V^♮_n against j_n. This is feasible from the Conway-Norton paper or Gannon's *Moonshine Beyond the Monster* (chapter 7).
