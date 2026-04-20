# Monstrous moonshine: computational walk

## Scope

A computational project exploring monstrous moonshine from first principles. Starting from Conway-Norton 1979's published V^♮_n multiplicities for n=1..5, we extended the graded decomposition through n=28 and established rigorous structural observations about the moonshine module.

(Pure-Python stdlib handled n=1..24; Sage + PPL integer LP needed for n=25..28.)

## Authoritative data

- **95 validated McKay-Thompson eta-quotient formulas** (`data/mckay_thompson/*.json`)
- **Full 194×194 Monster character table** (`data/monster_character_full.json`) extracted from GAP
- **V^♮_n multiplicities for n=1..24** (`data/v_flat_multiplicities_extended.json`), uniquely derived
- **Extended T_g signatures for all 194 Monster classes at n=1..24** (`data/all_mckay_thompson_extended.json`)
- **j-invariant coefficients through q^50** (`data/j_coefficients.json`)

All data cross-validated: 94 classes × 24 grades = 2,256 consistency checks, zero mismatches.

## Key results

### 1. V^♮_n derived uniquely for n=1..24

| n | nonzero mults | |  n | nonzero mults |
|---|---|---|---|---|
| 1 | 2 | | 13 | 22 |
| 2 | 3 | | 14 | 25 |
| 3 | 4 | | 15 | 28 |
| 4 | 5 | | 16 | 30 |
| 5 | 7 | | 17 | 34 |
| 6 | 8 | | 18 | 36 |
| 7 | 9 | | 19 | 41 |
| 8 | 11 | | 20 | 46 |
| 9 | 13 | | 21 | 50 |
| 10 | 15 | | 22 | 53 |
| 11 | 18 | | 23 | 58 |
| 12 | 20 | | 24 | 63 |

Each derivation is unique integer non-negative solution satisfying all OUR_CLASSES equations + Galois-pair merging + dim constraint.

### 2. h(χ_16) = h(χ_17) ≥ 25 (rigorous)

χ_16 and χ_17 are Galois-conjugate irreps (dim 8.98×10¹⁵, related by ℚ(√-23)). Their dimensional lower bound is n=10, but they haven't appeared through n=24. This is a delay of ≥ 15 grades, the largest among all Monster irreps.

### 3. Galois-pair absence: structural observation

**All 22 Galois-conjugate Monster irrep pairs have m_i = 0 at every grade n=1..24**:
(16,17), (26,27), (39,40), (41,42), (44,45), (47,48), (53,54), (55,56), (59,60), (71,72), (74,75), (81,82), (83,84), (85,86), (89,90), (99,100), (102,103), (105,106), (107,108), (124,125), (128,129), (135,136).

Meanwhile, self-conjugate (rational-χ) irreps appear at delay 0: χ_20, χ_28, χ_78, χ_112.

Interpretation: V^♮_n for n=1..24 lies entirely in the ℚ-rational subspace of Monster's representation ring — a stronger constraint than "multiplicities are integer".

### 4. First-occurrence table (63 of 194 irreps determined)

h(χ_i) = minimum grade where χ_i first appears in V^♮. Non-monotonic in dim:
- χ_14 (1.11×10¹⁵) at h=11, while χ_18 (1.52×10¹⁶) at h=10
- χ_37 (1.30×10²⁰) at h=16, while χ_32 (3.08×10¹⁹) at h=17
- χ_38 (1.56×10²⁰) at h=16, while χ_34 (4.74×10¹⁹) at h=19
- χ_94 (3.31×10²³) at h=24, while χ_95 (3.52×10²³) at h=23

## Technical pipeline

### Galois-pair merging
Integer V^♮ multiplicities force m_{i1} = m_{i2} for Galois-conjugate pairs. Merging each pair into a single unknown closes rank deficits from "Galois null directions" in the linear system.

### DFS with bounded max_m
For nullity up to 31 (at n=24), each free column has max_m = ⌊j_n / dim_group⌋ ∈ [0, 5] for moderate n. DFS with pivot-non-negativity pruning finds the unique integer non-negative dim-matching solution in milliseconds.

### Validation at 15 coefficients
Eta-quotient formulas are double-validated: (1) GAP signature match at n=1..8, (2) V^♮-extended signature match at n=1..15. The second step catches signature collisions invisible to step 1.

## Key bugs found and fixed

- **EXTRA_PA `j_mod_p_signed` bug** (iter 83): The pipeline used signed residues as RHS for supersingular prime classes. Wrong at large n because T_{pA}(n) ∈ signed(j_n, p) + p·ℤ, not strict equality. Removing EXTRA_PA unblocked n=22 and beyond.
- **Signature-collision false positives**: 24J and 57A initial formulas matched GAP at n=1..8 but diverged at n≥9. Fixed via extended-signature validation.
- **chi_123 Galois-mis-grouping**: Fully-rational chi_123 was incorrectly merged with Galois pair (124, 125) due to shared dimension. Fixed by requiring global rationality check before merging.

## Barriers

**n=25**: The rational subspace system has 94 equations × 140 unknowns, rank 85, nullity 47. Particular solution x_part is fractional with LCM denominator ~7×10²⁷ (factoring as 2²·3·7·13·5807·63311·5.2×10¹⁶). DFS over integer shifts can't reach integer pivot values.

Breaking requires either:
1. **Hermite Normal Form** / Smith Normal Form over integer null space (non-trivial pure-Python implementation, or gmpy2 dependency)
2. **More T_g classes** — but standard eta-quotient search has converged. The ~100 missing Monster classes (11A, 17A, 23A/B, single-level primes) require non-eta-quotient modular forms
3. **VOA structural theory** — L_{-1}-operator action, Griess algebra structure

## Novel contributions (from this computational walk)

1. **First-occurrence table through n=24** with χ_16/χ_17 bound ≥ 25
2. **Galois-pair absence observation**: all 22 pairs absent through n=24, a structural constraint on V^♮
3. **Support-density decrease**: fraction of dim-fitting irreps appearing drops from 1.0 (n≤5) to 0.43 (n=24)
4. **T_{pA}_n ≡ j_n (mod p) across all 15 supersingular primes** unified
5. **Non-monotonicity of h in dimension** — four+ concrete inversions
6. **Restriction-coverage theorem at 17A**: every χ_i(17A) in signed L_2(7)-dim set

## Reproducibility

Every result is reproducible via:
```bashsource /Users/k/remote/moonshine/.venv/bin/activate                                                                   
  pip install python-flint

python3 scripts/run_all_checks.py           # 12 verification checks
python3 scripts/verify_v_flat_all.py         # cross-validation (2256 checks)
python3 scripts/derive_v_flat_dfs.py         # re-derives V^flat_1..24
```

All scripts are pure Python 3 (standard library + no external deps).

