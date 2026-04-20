# moonshine

A computational walk through monstrous moonshine, built up over 27 iterations. Pure-Python, no Sage/GAP/Magma required.

## What's in the repo

- **`PLAN.md`** — phased roadmap and current status
- **`LOG.md`** — append-only per-iteration record of what advanced
- **`notes/`** — synthesis documents:
  - `happy_family.md` — the Happy Family pattern + Atkin-Lehner multiplier identity + 4A/2B sign-twist
  - `supersingular_primes.md` — why our eta-quotient machinery works for exactly 5 primes {2, 3, 5, 7, 13}
- **`scripts/`** — pure-Python implementations:
  - `j_invariant.py` — j(τ) from Eisenstein series E₄, E₆
  - `eta_products.py` — q-series arithmetic for eta quotients; `compute_T_pA`, `compute_T_pB`, `compute_T_4A`, `compute_T_4B`
  - `compute_and_verify_mt.py` — assembles/verifies McKay-Thompson series data for 12 Monster classes
  - `mckay_check.py` — verifies Conway-Norton V^♮_n decomposition through grade 5
  - `derive_char_values.py` — bootstraps χᵢ(g) from moonshine self-consistency for each class
  - `build_partial_character_table.py` — assembles the derived partial character table; Atkin-Lehner multiplier analysis
  - `pattern_check.py` — tests whether derived χᵢ(g) match centralizer-quotient irrep dims
  - `verify_sign_twist.py` — asserts T_{4A}(τ) = −T_{2B}(τ + 1/2)
- **`data/`** — all computed and transcribed data artifacts:
  - `j_coefficients.json` — j-invariant coefficients to q⁵⁰
  - `monster_irrep_dims_partial.json` — first 7 Monster irrep dimensions
  - `head_character_decomposition.json` — Conway-Norton multiplicities for V^♮_n, n=1..5
  - `mckay_thompson/{1..13}{A,B}.json` — McKay-Thompson series for 12 Monster classes
  - `character_values_bootstrap.json` — derived χᵢ(g) for i ∈ {1,2,3,4,6} and each class
  - `monster_character_partial.csv` — 5 × 13 explicit partial character table
  - `centralizer_quotient_irreps.json` — irrep dim lists for B, Co_1, Fi_24', HN, He, L_3(3)

## Headline results

**13-class partial Monster character table** derived from first principles. Covers classes 1A, 2A, 2B, 3A, 3B, 4A, 4B, 5A, 5B, 7A, 7B, 13A, 13B — all bootstrapped via moonshine self-consistency + eta-quotient Hauptmoduln.

**Happy Family pattern observed across 5 prime classes**: for p ∈ {2, 3, 5, 7, 13}, χ₂(pA) matches (up to ±1) the smallest faithful complex irrep dim of the centralizer-quotient group (Baby Monster, Fi_24', HN, He, L_3(3)). Extends to 2B → Co_1 (275 = 276−1), 4A → Co_1 via (4A)² = 2B.

**Atkin-Lehner multiplier identity**: for every integer-k Fricke pair (NA, NB):

    χᵢ(NA) − χᵢ(NB) = N^(k/2) · cᵢ(k),       k = 24/gcd(N−1, 24)

with closed-form polynomials in k (dependent only on the irrep index i, not on N). Observed multipliers for i ∈ {2, 3, 4, 6} across N ∈ {2, 3, 4, 5, 7, 13} all match predicted forms cᵢ(k) = 1, k−1, (k+2)(k−1)/2, k(k+1)(k+8)/6 − (2k+1) − (k+2)(k−1)/2 (with small-N corrections for k ≥ 12).

**Power-map identity**: `T_{4A}(τ) = −T_{2B}(τ + 1/2)`. Verified through q²⁰ by `scripts/verify_sign_twist.py`. McKay-Thompson form of the power-map relation (4A)² = 2B. Companion identity: `T_{4B}(τ + 1/2) = −T_{4B}(τ)` (self-twist, `scripts/verify_4B_self_twist.py`).

**Combinatorial interpretation of multipliers** (iter 26-27): the "base multiplier" coefficients (B/A)_n that determine every c_i(k, N) are exactly the number of k-colored partitions of n, for n < N. Deviation at n = N is exactly −k, reflecting B_N = −k. Verified across all 6 (N, k) pairs. Connects monstrous moonshine to classical partition theory and suggests a 24-boson Fock-space description. See `notes/colored_partitions.md`.

## Boundary of the machinery

Our eta-quotient Hauptmodul formulas require k = 24/gcd(N−1, 24) to be a positive integer. That holds for N ∈ {2, 3, 4, 5, 7, 13, 25}, of which the primes/prime-powers dividing |Monster| are {2, 3, 4, 5, 7, 13}. All covered.

The 10 other supersingular primes {11, 17, 19, 23, 29, 31, 41, 47, 59, 71} have genus-zero Γ₀(p)+ but need more complex Hauptmodul formulas (Borcherds products, Hecke-operator traces, or Ford-McKay-Norton genus-zero reconstruction). Documented in `notes/supersingular_primes.md`.

## Mathieu / umbral moonshine (iters 20-21)

Separate track opened. The mock modular form H^{(2)}(τ) of Eguchi-Ooguri-Tachikawa has coefficients

    A_1..A_10 = 45, 231, 770, 2277, 5796, 13915, 30843, 65550, 132825, 258336

and `scripts/verify_mathieu_moonshine.py` decomposes each into a non-negative integer combination of M₂₄ irreducible representation dimensions. The first 5 are direct single-irrep matches. Notes in `notes/umbral_moonshine_intro.md`.

## What's still open

- V^♮_6, V^♮_7 Conway-Norton multiplicities (to disentangle χ₅ and χ₇)
- Full 194-irrep Monster character table (blocked on GAP installation)
- Composite-order classes 6A, 8A, 9A, 10A, 12A (need correct Hauptmodul formulas; candidate 6B formula attempted iter 19 but unverified)
- Rigorous proofs of the multiplier closed forms for small N
- Generalization of the 4A/2B sign-twist to other power-map pairs (only 4A and 4B show clean half-shift identities)
- Umbral moonshine beyond Mathieu: the other 22 Niemeier lattice cases (Cheng-Duncan-Harvey)
- McKay-Thompson-style twisted traces for M_24 classes (Eguchi-Hikami; proven 2015)

## Running everything

```
python3 scripts/run_all_checks.py
```

Runs 8 verification scripts in sequence; all pass end-to-end. Pure Python stdlib, no external deps.
