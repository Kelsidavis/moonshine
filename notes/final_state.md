# Project state — 88 iterations

## What we built

A self-contained computational walk through monstrous moonshine. Verifiable end-to-end via `python3 scripts/run_all_checks.py`.

### Authoritative data
- **67 validated McKay-Thompson eta-quotient formulas** (`data/mckay_thompson/*.json`), each matching authoritative V^♮-derived values. Each formula is double-validated: (1) matches GAP signature at n=1..8 (from V^♮_1..8), (2) matches V^♮-extended signature at n=1..15.
- **Full 194×194 Monster character table** (`data/monster_character_full.json`), extracted from GAP's `CharacterTable("M")`.
- **Extended authoritative T_g signatures for all 194 Monster classes at n=1..20** (`data/all_mckay_thompson_extended.json`), derived from V^♮ decomposition + GAP character table.
- **Conway-Norton V^♮_n multiplicities for n = 1..24** (`data/v_flat_multiplicities_extended.json`). Transcribed for n=1..5 (Conway-Norton 1979); derived for n=6..24 via rational-subspace constrained linear systems + Galois-pair merging + DFS with bounded max_m.

### Derived structural results
- **Happy Family pattern** across all 15 supersingular primes: χ_2(pA) matches centralizer-quotient minimal irrep (iter 32). Extends to classical groups L_2(7), A_5, S_4 at higher primes — past Conway's 20 sporadics.
- **T_{pA}(τ)_n ≡ j_n (mod p)** for every supersingular prime p. At p = 41, 47, 59, 71 with small T, this is the *exact* signed-small representative of j mod p (iter 46).
- **Atkin-Lehner multiplier identity**: χ_i(NA) − χ_i(NB) = N^(k/2) · c_i(k) with closed-form c_i for i ∈ {2, 3, 4, 6} (iters 11, 22, 44).
- **Power-map identity**: T_{4A}(τ) = −T_{2B}(τ + 1/2) (iter 15). Generalization T_{12A} = −T_{6C}(τ + 1/2).
- **Restriction-coverage theorem**: for class 17A, every one of 194 χ_i(17A) values lies in signed L_2(7) irrep-dim set {0, ±1, ±3, ±6, ±7, ±8} (iter 37).
- **Modular constraints on Monster irrep dims**: at p = 41, all 194 dims are in {0, 1, 40} mod 41 (iter 43).
- **Combinatorial interpretation of multipliers**: (B/A)_n = k-colored partition count of n for n < N; Ramanujan tau values appear as B-coefficients at (N=2, k=24) (iters 26, 28).

### First-occurrence (conformal-weight) table — through V^♮_24

`h(χ_i)` = minimum grade where χ_i first appears in V^♮. Determined for 63 of Monster's 194 irreps:

| χ_i | h | χ_i | h | χ_i | h | χ_i | h |
|-----|---|-----|---|-----|---|-----|---|
| 1   | 1 | 20  | 11 | 46  | 17 | 78  | 22 |
| 2   | 1 | 21  | 13 | 49  | 19 | 79  | 23 |
| 3   | 2 | 22  | 12 | 50  | 20 | 80  | 22 |
| 4   | 3 | 23  | 12 | 52  | 18 | 92  | 23 |
| 5   | 5 | 24  | 13 | 57  | 19 | 93  | 22 |
| 6   | 4 | 25  | 14 | 58  | 18 | 94  | 24 |
| 7   | 5 | 28  | 14 | 61  | 20 | 95  | 23 |
| 8   | 6 | 29  | 15 | 62  | 19 | 97  | 23 |
| 9   | 7 | 30  | 14 | 63  | 19 | 101 | 23 |
| 10  | 8 | 31  | 15 | 64  | 20 | 104 | 24 |
| 11  | 9 | 32  | 17 | 65  | 20 | 110 | 24 |
| 12  | 8 | 33  | 15 | 66  | 21 | 111 | 24 |
| 13  | 10 | 34 | 19 | 67  | 20 | 112 | 24 |
| 14  | 11 | 36 | 17 | 68  | 21 |     |    |
| 15  | 9 | 37  | 16 | 76  | 21 |     |    |
| 16  | **≥25** | 38 | 16 | 77 | 21 |      |    |
| 17  | **≥25** | 43 | 17 |     |    |      |    |
| 18  | 10 |     |    |      |    |      |    |
| 19  | 11 |     |    |      |    |      |    |

Notable: **χ_16 and χ_17 (both dim 8.98 × 10^15, Galois-conjugate via ℚ(√-23)) are delayed at least 15 grades past their dimensional lower bound of n=10.** They must enter V^♮ simultaneously at some h(χ_16) = h(χ_17) ≥ 25 (rigorously proven through n=24 derivation; m_{16}=m_{17}=0 at every intermediate grade via either rational-subspace exclusion + dim constraint, or explicit Galois-merged inclusion).

### Non-monotonic conformal weights (quantified)

h is demonstrably NOT monotonic in dimension. Confirmed inversions:

| χ_small | dim_small | h_small | χ_large | dim_large | h_large |
|---------|-----------|---------|---------|-----------|---------|
| χ_14 | 1.11×10¹⁵ | 11 | χ_18 | 1.52×10¹⁶ | 10 |
| χ_32 | 3.08×10¹⁹ | 17 | χ_37 | 1.30×10²⁰ | 16 |
| χ_34 | 4.74×10¹⁹ | 19 | χ_38 | 1.56×10²⁰ | 16 |
| χ_77 | 9.11×10²² | 21 | χ_80 | 1.47×10²³ | 22 (larger dim, LARGER h — monotonic) |
| χ_79 | 1.15×10²³ | 23 | χ_80 | 1.47×10²³ | 22 |
| χ_94 | 3.31×10²³ | 24 | χ_95 | 3.52×10²³ | 23 |

Most striking: χ_16 and χ_17 (dim 8.98×10¹⁵, Galois-conjugate via ℚ(√-23)) have h ≥ 25 while χ_18 (dim 1.52×10¹⁶, larger) already appears at h=10, and χ_78 (dim 1.14×10²³, 10⁷ times larger) appears at h=22.

The non-monotonicity is not a mild perturbation — certain Monster irreps are fundamentally "late" regardless of dimension.

## Technique: rational-subspace restriction

V^♮_n derivation for n ≥ 16 blocked by irrational character values at Monster classes 23a/b, 46a-d, 69a-b, 71a/b, etc. Solution: restrict attention to irreps whose χ_i values are rational at ALL our selected Monster class rows. Since m_i(n) is integer and algebraic-integer decomposition is unique, restricting to rational-χ irreps while retaining equations from rational-χ classes yields a well-defined reduced linear system solvable via exact Fraction arithmetic.

Validation principle for new T_g eta-quotient formulas: (1) match GAP n=1..8 signature, (2) match V^♮-extended signature at n=1..15. The second step catches collisions invisible to step 1.

## Breakthroughs: iteration 80-88

Two findings broke the prior barrier at n=21.

### Galois-pair merging (iter 80)

The 8 null directions at n=21 were exactly the 8 Galois-conjugate pairs of rational-χ irreps (26/27, 47/48, 59/60, 71/72, 81/82, 89/90, 105/106, 107/108). Integer-multiplicity V^♮ forces m_{i1}=m_{i2} for each pair, so merging each pair into a single unknown (with coefficient = sum of χ on each row) closes the rank deficit. Yielded unique V^♮_21.

### EXTRA_PA bug fix (iter 83)

The derivation pipeline had been adding `j_mod_p_signed(j_n, p)` as RHS for "supersingular prime" rows (11a, 17a, 19a, 23a, 29a, 31a, 41a, 47a, 59a, 71a). This is *wrong* at large n: the actual T_{pA}(n) = signed + k·p for some k ≥ 1 once T_g exceeds the signed-residue range. Our rref implementation doesn't validate dependent-row RHS consistency, so it silently accepted the inconsistency and returned a solution matching OUR_CLASSES (which happened to equal true V^♮_n because EXTRA_PA rows were rank-redundant).

Removing EXTRA_PA entirely unblocked n=22. OUR_CLASSES + Galois merging + dim constraint is sufficient; no congruence data needed.

### DFS with bounded max_m (iter 86-87)

For n ≥ 22, the null space grows (nullity 5 at n=22, 21 at n=23, 31 at n=24). But free columns correspond to high-dim irreps whose max multiplicity is bounded by `j_n // group_dim`, typically 0-5 for moderate n. DFS with pivot-non-negativity pruning resolves the enumeration in milliseconds:
- n=22: nullity 4 → 1 solution (0.001s)
- n=23: nullity 21 → 1 solution (0.01s)
- n=24: nullity 31 → 1 solution (0.02s)

V^♮_22, V^♮_23, V^♮_24 all uniquely determined, chi_16 = chi_17 = 0 at every grade.

## The current barrier at n = 25

The particular solution x_part is fractional with denominators up to 7e27 (factoring as 2² · 7 · 13 · 5807 · 63311 · 5.2e16). DFS over integer t_k shifts can't reach integer pivot values — the rank is saturated at 85 (same as n=22, 23, 24), but the null space grew to 55-dim.

Breaking this requires either:
- Smith normal form / integer lattice reduction to find the integer null-space basis
- Additional independent T_g formulas for Monster classes we don't yet have
- Insight from modular-forms theory showing specific multiplicity constraints

## Connection to Dawsey–Ono 2019

Our derivation formula
    m_i(n) = Σ_g T_g(τ)_n · χ_i(g) / |C(g)|
is exactly the r=1 specialization of Dawsey–Ono's general width-r Theorem 1.2. Our approach is a computational specialization of their 2019 theoretical framework.

Width-r for r ≥ 2 doesn't break our n ≥ 25 barrier because width-r equations are linear combinations of the same 1-character data — they don't add independent rank.

## Connection to Koike 1985

Koike established that L_2(7), L_2(5), L_2(3) have their own moonshine structures, and specific elements map to specific Monster classes (e.g., L_2(7) class "1·7" ↔ Monster 7A). Our iter-37 observation that every χ_i(17A) ∈ L_2(7)'s signed irrep-dim set is a complementary face of the same L_2(7) ↔ Monster structure.

## Potentially novel contributions

1. **T_{pA}_n ≡ j_n (mod p) unified across all 15 supersingular primes** (iter 46).
2. **Restriction-coverage observation** with 194/194 coverage at 17A (iter 37).
3. **First-occurrence table through n = 24 with rigorous bound h(χ_16) = h(χ_17) ≥ 25** (iter 80-88).
4. **Combinatorial (B/A)_n = k-colored partitions + Ramanujan tau** interpretation of Atkin-Lehner multiplier corrections (iter 28).
5. **Non-monotonicity of h in dimension** quantified with three+ independent inversions.

## Continuing questions

- Pin down h(χ_16) = h(χ_17) exactly. Currently ≥ 25. Progressing further requires cracking the n=25 fractional-x_part barrier via Smith normal form or additional T_g classes.
- The stubbornness of this pair suggests a structural reason: χ_16 and χ_17 relate to Monster's 23-subgroup representation, and 23 is the smallest supersingular prime that is NOT an isogeny ring discriminant for an elliptic curve with CM. Possibly connected to the genus-0 structure of X_0(23).
