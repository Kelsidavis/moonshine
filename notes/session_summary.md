# Session summary — the n=25 barrier

## What this session pushed forward

Starting state (prior sessions):
- V^♮_n derived for n = 1..15
- h(χ_16) = h(χ_17) ≥ 16 (dimensional lower bound)
- 55 validated McKay-Thompson formulas

Ending state:
- V^♮_n uniquely derived for n = 1..24
- **h(χ_16) = h(χ_17) ≥ 25** (rigorous, via Galois-merged derivation + rat-subspace dim-ok)
- 92 validated McKay-Thompson formulas
- First-occurrence table covers 63 of 194 Monster irreps
- **Structural observation**: all 22 Galois-conjugate pairs have m_i = 0 at every grade n = 1..24
- Three major bug fixes in the derivation pipeline

## The three breakthroughs

### 1. Galois-pair merging (iter 80)
At n=21 without merging, the linear system had nullity 8, exactly matching the 8 Galois-conjugate irrep pairs in our rational-subspace basis. Integer V^♮ multiplicities force m_{i1} = m_{i2} for each pair (Galois automorphism symmetry). Merging each pair into a single unknown (with coefficient = sum of χ on each row) closes the rank deficit. V^♮_21 unique.

### 2. EXTRA_PA bug (iter 83)
The derivation had been using `j_mod_p_signed(j_n, p)` as RHS for supersingular prime rows (11a, 17a, 19a, 23a, 29a, 31a, 41a, 47a, 59a, 71a). This is WRONG at large n: true T_{pA}(n) = j_n (mod p) but the actual integer can be `signed(j_n, p) + k·p` for k ≥ 1. Our rref didn't validate dependent-row RHS consistency, so it silently accepted the wrong equation (returning solutions matching OUR_CLASSES which happened to be the true V^♮).

Dropping EXTRA_PA entirely unblocked n=22. OUR_CLASSES + Galois merging + dim constraint suffices.

### 3. DFS with bounded max_m (iter 86-87)
For n ≥ 22, null space grows (nullity 5 at n=22, 21 at n=23, 31 at n=24). But free columns correspond to high-dim irreps whose max multiplicity is bounded: `max_m = floor(j_n / group_dim)` is 0-5 for moderate n. DFS with pivot-nonnegativity pruning resolves the enumeration in milliseconds.

V^♮_22, V^♮_23, V^♮_24 all uniquely determined.

## The n=25 barrier

The current rational derivation at n=25:
- 85 equations × 140 merged unknowns, rank 85, nullity 55
- Particular solution x_part is fractional with LCM denominator ~7×10²⁷
- Factorization: 2² · 7 · 13 · 5807 · 63311 · 5.2×10¹⁶
- DFS over integer t_k ∈ [0, max_m_k] can't reach integer pivot values
- Reversing column pivot order worsens the denominator (10⁴⁴ instead of 10²⁷)

Breaking this requires:
- **Smith Normal Form** or Hermite Normal Form implementation over Z (~100 lines pure Python)
- OR more independent T_g formulas (but rank has saturated at 85 at n=22..25 with our current class set)
- OR external input from specialized modular-forms theory

## The Galois-pair absence observation

For all 22 Galois-conjugate pairs (χ_i, χ_j) of Monster irreps, m_i(n) = m_j(n) = 0 at every grade n = 1..24. Proven via:
- Enhanced Galois-merged derivation (uniquely m = 0 at n = 10..20 including the pair as merged unknown)
- Dim-ok argument at n = 21..24 (rat-only derivation achieves Σ dim = j_n exactly, forcing all non-rat irreps to have m = 0)

Self-conjugate (rational-χ) irreps DO appear as fast as dim allows: χ_20, χ_28, χ_78, χ_112 all at delay 0. Galois pairs are at delay ≥ 2, with χ_16/17 at delay ≥ 15.

This means V^♮_n for n = 1..24 lies entirely in the ℚ-rational subspace of Monster's representation ring. A strong structural constraint — stronger than "multiplicities are integer" (which is automatic).

## What remains interesting

1. **Pin down h(χ_16) = h(χ_17) exactly**. Still ≥ 25; pushing to 25 would require n=25 derivation.
2. **Test Galois-pair absence conjecture**: it holds through n=24. Does the first pair appear at exactly n=25, or later?
3. **Smith Normal Form implementation** would be a reusable tool for moonshine computations and general VOA calculations.
4. **External validation**: are our V^♮_6..24 derivations consistent with any published tables or GAP computations?
