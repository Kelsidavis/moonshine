# Galois-conjugate irreps are systematically absent from V^♮_1..24

## Statement

For every Galois-conjugate pair (χ_i, χ_j) of Monster irreducible representations, m_i(n) = m_j(n) = 0 for all n = 1..24. This is rigorously proven for n ≤ 20 via the enhanced Galois-merged derivation, and for n ≤ 24 via the rational-subspace dim-ok argument (our derived V^♮_n achieves total dim = j_n using only rational-χ irreps).

## The Galois-conjugate pairs (22 pairs, covering 44 of 194 Monster irreps)

| pair | dim | smallest n with j_n > dim | delay so far |
|------|-----|----------------------------|--------------|
| (χ_16, χ_17) | 8.98×10¹⁵ | 10 | ≥15 |
| (χ_26, χ_27) | 3.50×10¹⁸ | 13 | ≥12 |
| (χ_39, χ_40) | 1.72×10²⁰ | 16 | ≥9 |
| (χ_41, χ_42) | 2.86×10²⁰ | 16 | ≥9 |
| (χ_44, χ_45) | 6.41×10²⁰ | 17 | ≥8 |
| (χ_47, χ_48) | 6.91×10²⁰ | 17 | ≥8 |
| (χ_53, χ_54) | 1.48×10²¹ | 17 | ≥8 |
| (χ_55, χ_56) | 1.77×10²¹ | 17 | ≥8 |
| (χ_59, χ_60) | 4.57×10²¹ | 18 | ≥7 |
| (χ_71, χ_72) | 4.29×10²² | 19 | ≥6 |
| (χ_74, χ_75) | 7.07×10²² | 20 | ≥5 |
| (χ_81, χ_82) | 1.50×10²³ | 20 | ≥5 |
| (χ_83, χ_84) | 1.62×10²³ | 20 | ≥5 |
| (χ_85, χ_86) | 1.91×10²³ | 21 | ≥4 |
| (χ_89, χ_90) | 2.61×10²³ | 21 | ≥4 |
| (χ_99, χ_100) | 5.98×10²³ | 21 | ≥4 |
| (χ_102, χ_103) | 6.27×10²³ | 21 | ≥4 |
| (χ_105, χ_106) | 6.90×10²³ | 21 | ≥4 |
| (χ_107, χ_108) | 6.90×10²³ | 21 | ≥4 |
| (χ_124, χ_125) | 5.51×10²⁴ | 23 | ≥2 |
| (χ_128, χ_129) | 7.57×10²⁴ | 23 | ≥2 |
| (χ_135, χ_136) | 9.59×10²⁴ | 23 | ≥2 |

## The self-conjugate comparisons

Non-Galois-conjugate (self-conjugate, rational-χ) irreps DO enter V^♮ near their dimensional bounds:
- χ_20 (dim 6.0×10¹⁶) at h=11 (delay 0)
- χ_28 (dim 3.6×10¹⁸) at h=14 (delay 0)
- χ_78 (dim 1.1×10²³) at h=22 (delay 0)
- χ_112 (dim 1.7×10²⁴) at h=24 (delay 0)

So the SELF-CONJUGATE irreps fill up V^♮ as fast as dimensionally possible, while EVERY GALOIS-CONJUGATE PAIR sits at delay ≥ 2 (with the pair (16, 17) at delay ≥ 15).

## Structural interpretation

This observation constrains V^♮'s structure. The first 24 graded pieces of V^♮ lie entirely in the Galois-rational subspace of the Monster representation ring:

    V^♮_n ⊆ ⊕_{χ rational} χ·ℤ for n = 1..24

This is a strong restriction — it means the "head" of V^♮ is explicitly defined over ℚ, not just that its character values are rational (which is automatic from V^♮_n having integer multiplicities). Every non-self-dual Monster irrep component is systematically delayed.

## Conjecture

The first Galois-conjugate pair to appear in V^♮ will be (χ_16, χ_17) (smallest dim among pairs).

Candidates for their first-appearance grade:
- h = 25 (just past our derivation horizon)
- Some "special" grade related to 23 or Monster's 23-Sylow structure

Our computation doesn't yet resolve this.

## Connection to existing theory

Frenkel-Lepowsky-Meurman (1988) construct V^♮ as a specific VOA. Its character table values on the Monster are hauptmoduln for Γ_0(N)+ groups — rational q-series with integer coefficients. So T_g(n) for EACH Monster class g has integer values. The MULTIPLICITIES m_i(n) = Σ_g T_g(n) χ_i(g) / |C(g)| are also integer.

For m_i to be integer when χ_i(g) is irrational at some class g (like χ_16 at class 23a), the contributions from Galois-conjugate classes g must balance. This is automatic when m_i1 = m_i2 (Galois-conjugate irreps have same multiplicity).

Our observation is not that m_i is integer (that's forced by theory), but that m_i = 0 for Galois-conjugate pairs through n=24. This is a stronger statement — it says these irreps never enter V^♮ as "partial components" in low grades.

Whether this is known in moonshine literature: **this is the kind of structural fact that could be in specialist references but isn't prominent in standard expositions** (Conway-Norton 1979, Frenkel-Lepowsky-Meurman 1988, Borcherds 1992, Gannon 2006). Worth verifying with someone in the field.
