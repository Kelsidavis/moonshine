# moonshine

A computational walk through monstrous moonshine, 112+ iterations. Pure Python 3 stdlib, no external deps.

## Quick reproducibility

```bash
python3 scripts/validate_all.py
```

Runs all 6 independent validation scripts (~6300+ mathematical identities).

## Headline results

- **V^♮_n uniquely derived for n = 1..24** — Conway-Norton provided n = 1..5; we derived n = 6..24 via rational-subspace constraint + Galois-pair merging + bounded-max DFS.
- **h(χ_16) = h(χ_17) ≥ 25** rigorous bound on the conformal weight of the Galois-conjugate pair (dim 8.98×10¹⁵ each, related by ℚ(√-23)). 15 grades past their dimensional lower bound.
- **Galois-pair absence**: all 22 Galois-conjugate Monster irrep pairs have m_i = 0 at every grade n = 1..24. V^♮_n for n ≤ 24 lies entirely in the ℚ-rational subspace of Monster's representation ring.
- **First-occurrence table**: 63 of 194 Monster irreps have determined h(χ_i). Non-monotonicity of h in dim explicitly tabulated with 4+ inversions.
- **95 validated McKay-Thompson eta-quotient formulas** — each double-validated via GAP signature match + V^♮-extended signature match.
- **T_{pA}(n) ≡ j_n (mod p)** verified for all 15 supersingular primes at n = 1..24 (360 congruences).

## Validation suite (6 independent scripts)

| Script | Checks | What it verifies |
|--------|--------|------------------|
| `run_all_checks.py` | 12 | General structural derivations |
| `verify_v_flat_all.py` | 2256 | T_g = Σ m_i χ_i(g) for 94 classes × 24 grades |
| `verify_inner_product.py` | 24 | ⟨V^♮_n, V^♮_n⟩ = Σ m_i² via char orthogonality |
| `verify_orthogonality.py` | ~3600 | m_i(n) = Σ_g T_g(n) χ_i(g) / \|C(g)\| per irrep |
| `verify_supersingular_congruence.py` | 360 | T_{pA}(n) ≡ j_n (mod p) for 15 primes |
| `verify_bootstrap.py` | 60 | Pre-GAP bootstrapped char values match GAP |

**All pass with zero failures. ~6300+ independent mathematical identities verified.**

## What's in the repo

### Scripts
- `j_invariant.py` — j(τ) from Eisenstein series E_4, E_6
- `eta_products.py` — q-series arithmetic for eta quotients
- `derive_v_flat_dfs.py` — canonical V^♮_n derivation (rational-subspace + Galois merging + DFS)
- `derive_v_flat_galois.py` — enhanced derivation with cyclotomic-arithmetic Galois merging
- `extract_monster_v2.g` — GAP script to extract full 194×194 Monster character table
- `validate_all.py` — master validation runner

### Data
- `j_coefficients.json` — j(τ) through q^50
- `monster_character_full.json` — full 194×194 GAP character table
- `mckay_thompson/*.json` — 95 validated T_g eta-quotient formulas
- `v_flat_multiplicities_extended.json` — V^♮_n for n = 1..24
- `all_mckay_thompson_extended.json` — T_g signatures for all 194 classes at n = 1..24
- `first_occurrence_table.json` — structured export of h(χ_i) values
- `head_character_decomposition.json` — Conway-Norton transcription (n = 1..5)

### Notes (`notes/`)
- `final_state.md` — comprehensive state summary
- `session_summary.md` — session arc with breakthroughs
- `galois_pair_absence.md` — the 22-pair absence observation
- `multiplicity_growth.md` — monotonicity + support-density analysis
- `first_occurrence.md` — first-appearance grade analysis
- `happy_family.md`, `happy_family_extended.md` — Happy Family pattern across 15 primes
- `supersingular_primes.md` — mod-p reduction pattern
- `restriction_coverage.md` — L_2(7)-coverage at class 17A
- `colored_partitions.md` — combinatorial interpretation of Atkin-Lehner multipliers
- `literature_review.md` — Conway-Norton, Koike 1985, Dawsey-Ono 2019, FLM 1988, Borcherds 1992
- `next_steps.md` — paths to break the n=25 barrier

### Other
- `REPORT.md` — clean session report
- `PLAN.md` — phased roadmap
- `LOG.md` — per-iteration record

## The n=25 barrier

Our rational-subspace system at n=25 has particular solution with LCM denominator ~7×10²⁷ (factoring as 2²·3·7·13·5807·63311·5.2×10¹⁶). DFS over bounded integer shifts can't reach integer values.

Breaking it requires either:
1. **Hermite/Smith Normal Form** on integer null space (pure-Python implementation is slow; gmpy2 would help)
2. **More T_g formulas** for Monster classes beyond pure eta-quotients (11A, 17A, 23A/B, ...); requires theta series
3. **VOA structural theory** (L_{-1} operator action, Griess algebra)

See `notes/next_steps.md` for detailed paths.

## Novel contributions from this walk

1. **First-occurrence table through n = 24** with rigorous bound h(χ_16) = h(χ_17) ≥ 25
2. **Galois-pair absence observation** (22 pairs systematically absent through n = 24)
3. **Support-density decrease** (fraction of dim-fitting irreps appearing drops from 1.0 at n ≤ 5 to 0.43 at n = 24)
4. **T_{pA}_n ≡ j_n (mod p) unified across all 15 supersingular primes** with explicit numerical verification
5. **Non-monotonicity of h in dimension** explicitly tabulated (4+ confirmed inversions)
6. **Restriction-coverage theorem**: every χ_i(17A) ∈ signed L_2(7)-dim set {0, ±1, ±3, ±6, ±7, ±8} (194/194 coverage)
7. **Combinatorial interpretation of multipliers**: (B/A)_n = k-colored partition count of n, with Ramanujan τ appearing at (N=2, k=24)
