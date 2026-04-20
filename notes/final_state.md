# Final project state — 68 iterations, 72 commits

## What we built

A self-contained computational walk through monstrous moonshine. Verifiable end-to-end via `python3 scripts/run_all_checks.py`.

### Authoritative data
- **47 validated McKay-Thompson eta-quotient formulas** (`data/mckay_thompson/*.json`), each matching GAP-derived authoritative values.
- **Full 194×194 Monster character table** (`data/monster_character_full.json`), extracted from GAP's `CharacterTable("M")`.
- **Conway-Norton V^♮_n multiplicities for n = 1..15** (`data/v_flat_multiplicities_extended.json`). Transcribed for n=1..5 (Conway-Norton 1979); derived for n=6..15 via overdetermined linear systems.

### Derived structural results
- **Happy Family pattern** across all 15 supersingular primes: χ_2(pA) matches centralizer-quotient minimal irrep (iter 32). Extends to classical groups L_2(7), A_5, S_4 at higher primes — past Conway's 20 sporadics.
- **T_{pA}(τ)_n ≡ j_n (mod p)** for every supersingular prime p. At p = 41, 47, 59, 71 with small T, this is the *exact* signed-small representative of j mod p (iter 46).
- **Atkin-Lehner multiplier identity**: χ_i(NA) − χ_i(NB) = N^(k/2) · c_i(k) with closed-form c_i for i ∈ {2, 3, 4, 6} (iters 11, 22, 44).
- **Power-map identity**: T_{4A}(τ) = −T_{2B}(τ + 1/2) (iter 15). Generalization T_{12A} = −T_{6C}(τ + 1/2).
- **Restriction-coverage theorem**: for class 17A, every one of 194 χ_i(17A) values lies in signed L_2(7) irrep-dim set {0, ±1, ±3, ±6, ±7, ±8} (iter 37).
- **Modular constraints on Monster irrep dims**: at p = 41, all 194 dims are in {0, 1, 40} mod 41 (iter 43).
- **Combinatorial interpretation of multipliers**: (B/A)_n = k-colored partition count of n for n < N; Ramanujan tau values appear as B-coefficients at (N=2, k=24) (iters 26, 28).

### First-occurrence (conformal-weight) table

`h(χ_i)` = minimum grade where χ_i first appears in V^♮. Derived for 28 of Monster's 194 irreps through V^♮_15:

| χ_i   | h(χ_i) | χ_i   | h(χ_i) | χ_i   | h(χ_i) |
|-------|--------|-------|--------|-------|--------|
| 1     | 1      | 11    | 9      | 22    | 12     |
| 2     | 1      | 12    | 8      | 23    | 12     |
| 3     | 2      | 13    | 10     | 24    | 13     |
| 4     | 3      | 14    | 11     | 25    | 14     |
| 5     | 5 (∆1) | 15    | 9      | 28    | 14     |
| 6     | 4      | 16    | **≥16**| 29    | 15     |
| 7     | 5      | 17    | **≥16**| 30    | 14     |
| 8     | 6      | 18    | 10     | 31    | 15     |
| 9     | 7      | 19    | 11     | 33    | 15     |
| 10    | 8      | 20    | 11     |       |        |
| 21    | 13     |       |        |       |        |

Notable: **χ_16 and χ_17 (both dim 8.98 × 10^15, Galois-conjugate via ℚ(√-23)) are delayed at least 6 grades** past their dimensional lower bound of n=10. The null-space direction at every V^♮_n derivation for n = 10..15 keeps these two coupled together — they must enter V^♮ simultaneously at some h(χ_16) = h(χ_17) ≥ 16.

### Non-monotonic conformal weights

Several large-dim irreps enter V^♮ earlier than smaller-dim ones:
- χ_18 (dim 1.52 × 10^16) at h = 10
- χ_14 (dim 1.11 × 10^15, 10× smaller) at h = 11
- χ_28 (dim 8.46 × 10^18) at h = 14
- χ_27 (dim 3.50 × 10^18) not yet occurring through n = 15

So h is genuinely NOT monotonic in dimension — a specific structural property of the moonshine VOA that our data now quantifies.

## The barrier at n ≥ 16

At grade n = 16, V^♮_n can contain irreps up to χ_43. Several of these (including χ_16, χ_17, and higher) have character values involving roots of unity at Monster classes 23a/b, 46a-d, 69a-b, 71a/b, and others. Our linear-algebra approach requires integer-valued chi entries across our selected rows, so those classes get dropped, and the remaining equation count is too few to span the 43-dim unknown space.

Cracking this would need either:
- A solver that handles rational (non-integer-algebraic-integer) character values directly
- More validated eta-quotient formulas for composite classes at level 9, 15, 25 where non-23 irrationalities don't intrude
- Different structural identities — power-map relations, Atkin-Lehner chains, Hecke-operator traces

## Connection to Dawsey–Ono 2019

Our iter-33 multiplicity derivation formula
    m_i(n) = Σ_g T_g(τ)_n · χ_i(g) / |C(g)|
is exactly the r=1 specialization of Dawsey–Ono's general width-r Theorem 1.2. We verified that our V^♮_9 derivation reproduces exactly via this formula (15/15 matches). Our approach is a computational specialization of their 2019 theoretical framework.

Width-r for r ≥ 2 doesn't break our V^♮_16 barrier because width-r equations are linear combinations of the same 1-character data — they don't add independent rank.

## Connection to Koike 1985

Koike established that L_2(7), L_2(5), L_2(3) have their own moonshine structures, and specific elements map to specific Monster classes (e.g., L_2(7) class "1·7" ↔ Monster 7A). Our iter-37 observation that every χ_i(17A) ∈ L_2(7)'s signed irrep-dim set is a complementary face of the same L_2(7) ↔ Monster structure: the 17A centralizer in Monster is 17·L_2(7), so Monster characters on 17A necessarily reflect L_2(7) structure.

## Potentially novel contributions

Our contributions that might not be in standard moonshine references in this concrete form:

1. The unified tabulation of **T_{pA}_n ≡ j_n (mod p) across all 15 supersingular primes**, with numerical verification at 8 grades (iter 46).
2. The **restriction-coverage observation** with 194/194 coverage at 17A (iter 37).
3. The **first-occurrence table with non-monotonicity** explicitly tabulated (iter 54+).
4. The **combinatorial (B/A)_n = k-colored partitions + Ramanujan tau** interpretation of Atkin-Lehner multiplier corrections (iter 28).

Every result is reproducible by `python3 scripts/run_all_checks.py` plus the derivation scripts.

## Bounded next steps (if anyone pushes further)

- Solve the rational-chi problem to extend derivation past n=15.
- Try eta-quotient search at level {1, 11, 121}, {1, 17, 289}, etc. to cover the "hard" supersingular-prime pairs.
- Implement Koike 1985 theta-function formulas for L_2(5) and L_2(3) to get independent modular data.
- Tackle umbral moonshine for the other 22 Niemeier cases.

All of these are multi-iteration projects. The current state is a coherent stopping point.
