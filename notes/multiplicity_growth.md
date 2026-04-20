# Multiplicity growth patterns in V^♮_n

## Monotonicity verified

For all 194 Monster irreps χ_i and all grades n = 1..24 in our derivation:
    m_i(n+1) ≥ m_i(n)

This is rigorous (VOA L_{-1} injection embedded in the data) but worth noting as an invariant our independent derivations preserve.

## Irreps still silent

131 of 194 irreps have m_i(n) = 0 for all n ≤ 24. They haven't "entered" V^♮ yet in our window.

Most striking: **χ_16 and χ_17** (dim 8.98 × 10^15, Galois-conjugate via ℚ(√-23)). Dimensional lower bound is n = 10, but h(χ_16) = h(χ_17) ≥ 25 rigorously. That's 15 grades of delay — larger than any other irrep's delay in our data.

For comparison, here's delay vs dim for non-trivial irreps that have entered:

| χ_i | dim | h | minimal n with j_n > dim | delay |
|-----|-----|---|--------------------------|-------|
| 2   | 2.0×10⁵  | 1 | 1 | 0 |
| 7   | 2.9×10¹¹ | 5 | 4 | 1 |
| 14  | 1.1×10¹⁵ | 11 | 8 | 3 |
| 20  | 6.0×10¹⁶ | 11 | 11 | 0 |
| 32  | 3.1×10¹⁹ | 17 | 14 | 3 |
| 34  | 4.7×10¹⁹ | 19 | 15 | 4 |
| 52  | 1.4×10²¹ | 18 | 17 | 1 |
| 112 | 1.7×10²⁴ | 24 | 24 | 0 |
| 16  | 9.0×10¹⁵ | **≥25** | 10 | **≥15** |

## Growth ratio at n=24

For each irrep that's entered V^♮, the ratio m_i(24)/m_i(23) approaches but stays below the asymptotic j_{24}/j_{23} ≈ 3.54. Larger-index irreps (larger dim) grow FASTER in ratio, reflecting that they haven't reached their asymptotic share yet:
    m_1: ratio 1.23
    m_10: ratio 1.46
    m_24: ratio 1.64

This pattern should stabilize at higher n as the "head" of each irrep gets filled out.

## Open: what fixes χ_16/χ_17's delay?

Heuristics so far:
1. Both are Galois-conjugate over ℚ(√-23). The prime 23 is the smallest supersingular prime that is *not* a CM discriminant for elliptic curves in certain sense.
2. The 23-Sylow of Monster has specific structure that may constrain V^♮ decomposition.
3. Among Monster irreps, the complex-conjugate pairs at primes p = 23, 47, 59, 71 all have some form of delay. But χ_16/17 stand out dramatically.

This asymmetry between rational and irrational-χ irreps, quantified through 15 grades of absence, is the most specific numerical anomaly our data surfaces about V^♮'s structure.

## Support density decreases

The fraction of dim-fitting irreps that actually appear in V^♮_n decreases with n:

| n | dim-fit count | in V^♮_n | fraction |
|---|---------------|----------|----------|
| 1 | 2 | 2 | 1.00 |
| 5 | 7 | 7 | 1.00 |
| 10 | 18 | 15 | 0.83 |
| 15 | 36 | 28 | 0.78 |
| 20 | 84 | 46 | 0.55 |
| 24 | 147 | 63 | 0.43 |

Early V^♮_n grades fill up nearly every dim-allowed irrep. By n = 24, less than half of dim-fitting irreps are present.

## Breaking down the "absent" irreps at n=24

At n = 24, 147 irreps dim-fit. 63 appear. 84 absent. Among absent:
- 44 are Galois-conjugate pair members (22 pairs) — structural pattern
- 40 are fully rational irreps delayed beyond their dim bound

The rational-but-delayed 40 irreps (e.g., χ_35, χ_51, χ_69, χ_70, χ_73, χ_87, χ_88, χ_91, χ_96, χ_98, χ_109, χ_113, χ_114, χ_115...) are a distinct phenomenon from the Galois-pair absence. Their eventual appearance depends on Monster's internal subgroup structure — some irreps relate to small-centralizer subgroups that V^♮ picks up later.
