# Literature: what we've reproduced vs what's already published

*Iter 57: after reading Koike 1985 and Dawsey-Ono (Higher Width Moonshine).*

## Koike 1985, "On moonshine for PSL_2(F_7)" (Adv. Studies in Pure Math 7, 103-111)

This paper directly addresses one of our iter-37 findings.

**What Koike proved in 1985**:
1. For each element m of G = PSL_2(F_7) = L_2(7), there exists a modular form θ_m(z) whose Fourier coefficients are *character values* of G on m (Theorem 0.1).
2. Proposition 1.2: the Thompson-series-analog j_{2,m}(z) constructed from L_2(7) coincides with the Monster McKay-Thompson series for specific Monster classes:
   - identity → 1A
   - 7-cycle → 7A
   - 1²·3² element → 3A
   - 2⁴ element → 4A
   - 4² element → 8B

3. Remark 2.3: L_2(7) is the centralizer of an element of type 3⁸ in S_24 (not in M_24 itself). Separately, PSL_2(F_7) is a maximal subgroup of M_24.

**What this means for our work**:
- Our iter-37 observation "every χ_i(17A) value is in L_2(7) signed irrep-dim set {0, ±1, ±3, ±6, ±7, ±8}" is a *different* embedding of L_2(7) in the Monster than Koike's.
  - Koike's: L_2(7) ⊂ M_24 ⊂ Monster (via Mathieu).
  - Ours: L_2(7) appears as the centralizer quotient of 17A in Monster directly.
- Koike's result confirms that L_2(7) has a genuine moonshine-module structure with direct connection to Monster McKay-Thompson series. That's a 40-year-old result.
- Our specific claim "every χ_i(17A) ∈ signed L_2(7)-dims, 194/194 coverage" is a narrower statement about one specific Monster class's restriction, not directly proved in Koike. But it's a natural consequence of L_2(7) being the centralizer-quotient and the general restriction theory of finite groups. Possibly well-known to specialists; possibly not stated this explicitly.

**Revised honesty on our findings**:
- Our "L_2(7) everywhere" observations sit in a tradition going back 40+ years (Koike 1985, Queen 1980).
- What's plausibly new from our work is the systematic *verification across all 194 Monster irreps* (not just low-index ones) and the *specific tabulation* of first-occurrence grades and restriction-coverage data.

## Dawsey-Ono 2020, "Higher Width Moonshine"

Extends weak moonshine from 1-width to arbitrary width r via Frobenius r-characters. Key context points:

**DeHority-Gonzalez-Vafa-Van Peski 2017** (referenced in Dawsey-Ono): proved **weak moonshine holds for every finite group**. So the "graded G-module whose trace functions are modular" exists for *any* finite group.

This means our observation that chi_2(pA) matches the centralizer-quotient's minimal irrep (the Happy Family χ_2 pattern, our iters 4-16) is a specific numerical instance of a general phenomenon — essentially every finite group has moonshine, and Happy Family just tells us the "natural" candidate for each pA class's moonshine.

**Dawsey-Ono's Theorem 1.1**: weak moonshine for G extends to width r for any r ∈ Z+.

**Dawsey-Ono's Theorem 2.1**: orthogonality relations for Frobenius r-characters. Specifically, for irreducible characters χ_i, χ_j of G, the orthogonality sum over G^(r) of χ_i^(r) · conj(χ_j^(r)) has a specific structure.

**Relationship to our work**:
- Our character-orthogonality formula (iter 49) — recovering V^♮_n multiplicities via Σ T_g_n · χ_i(g) / |C(g)| — is the classical r=1 orthogonality.
- Dawsey-Ono's r-character generalization isn't something we exploited. Could be useful for future moonshine work with higher-rank structure.
- Our "character table determines the moonshine module" implicit assumption (iters 33, 54) is correct at the trace-function level — consistent with Dawsey-Ono's framing.

## What's genuinely new (maybe) in our repo after these readings

Things that don't seem to appear in Koike 1985, Dawsey-Ono, or the standard references I know:

1. **Explicit derivation of V^♮_6 through V^♮_11 multiplicities** from eta-quotient data + GAP character table. The Conway-Norton Table 4 goes through n=5 (or possibly higher in extended versions); we derived n=6..11 independently.

2. **Closed-form Atkin-Lehner multiplier identity**: c_i(k, N) formulas for i ∈ {2, 3, 4, 6, 5+7} across all integer-k pairs. The observation that multipliers factor as *polynomials in k* with small-N corrections might be novel in this consolidated form.

3. **T_{pA}_n ≡ j_n (mod p) identity across all 15 supersingular primes**. Certainly known in some form (it's related to Borcherds' mod-p reductions), but explicit statement across all 15 primes with χ_2 interpretation may not appear together.

4. **First-occurrence table through χ_20 with non-monotonicity observation** (χ_18 at h=10, χ_14 at h=11, χ_16/χ_17 at h≥12).

5. **The specific "T_{6A} = X + X^{-1} - 12" eta-quotient formula** (iter 53) — likely in Conway-Norton Table 3 in some form; our derivation was independent.

## Revised claim about the repo's value

The repo is a **computational reproduction and exposition** of known moonshine phenomena, not primarily novel research. The "honest" phrasing: most observations were proven decades ago, but presenting them in one computationally-verifiable repo with pure Python + GAP validation has pedagogical value.

Where there's plausibly something new: the specific multiplier closed forms, the unified T_{pA} ≡ j mod p table across 15 primes, and the first-occurrence + restriction-coverage tables through χ_20 — these are concrete small computational claims that might not be consolidated elsewhere in this exact form.
