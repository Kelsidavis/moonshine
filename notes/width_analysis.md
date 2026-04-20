# Width-2 moonshine analysis for our V^♮_12 blocker

*Iteration 58: after reading Dawsey–Ono 2019 and Koike 1985.*

## Takeaways from the papers

**Koike 1985** establishes direct moonshine for PSL_2(𝔽_p) at p = 3, 5, 7. For L_2(7) in particular, each group element m has a theta function θ_m(z) whose Fourier coefficients are L_2(7) characters. These L_2(7) theta functions coincide with specific Monster Thompson series (with constant-term shifts):

| L_2(7) element | Monster class |
|----------------|---------------|
| 1^8 (identity) | 1A            |
| 1·7 (7-cycle)  | 7A            |
| 1²·3² (3-part) | 3A            |
| 2^4 (4 swaps)  | 4A            |
| 4² (two 4-cyc) | 8B            |

This is direct historical context for our iter-37 observation that every χ_i(17A) is a signed L_2(7) irrep dim. Koike shows L_2(7) IS moonshine; our observation shows Monster characters ON 17A reflect L_2(7) structure. Two sides of the same coin — the 17A centralizer is 17·L_2(7).

**Dawsey–Ono 2019** extends weak moonshine (which every finite group has, per DeHority–Gonzalez–Vafa–Van Peski 2017) using Frobenius r-characters:

  χ_i^(r)(g_1, ..., g_r) = (inclusion-exclusion over partitions of {1,...,r})

For r=2: χ_i^(2)(g_1, g_2) = χ_i(g_1)χ_i(g_2) − χ_i(g_1 g_2).

Their Theorem 1.2 gives a multiplicity-reconstruction formula:

  M_i(τ) = [(dim χ_i)^{r-1} / (r! |G|^r (dim χ_i − 1)·...·(dim χ_i − r+1))] · Σ_{g ∈ G^(r)} χ_i^(r)(g) T(r, g; τ)

For r=1, this collapses to m_i(n) = Σ_g χ_i(g) T_g(τ)_n / |C(g)|.

## We independently discovered and used the r=1 formula

In iter 33 we derived V^♮_n multiplicities via exactly this formula, without knowing it was Dawsey–Ono's r=1 special case. Our method is validated: it IS the correct general approach, now published.

## Does width-2 crack our V^♮_12 rank deficiency?

**Short answer: No, for a specific mathematical reason.**

Our V^♮_12 system is rank 22 in a 23-dimensional unknown space. That's an information-theoretic gap of one more independent linear constraint.

Width-r McKay-Thompson series T(r, g; τ) are derived quantities: their Fourier coefficients at grade n are

  T(r, g; τ)_n = Σ_i m_i(n) χ_i^(r)(g).

The χ_i^(r) are all computable from the 1-character table via the Frobenius recursion. So T(2, g; τ)_n is a LINEAR COMBINATION of the same m_i(n) with COEFFICIENTS derived from χ_i(g), χ_i(g_1 g_2), etc. — quantities available in the 194×194 Monster character table.

The information-theoretic point: our 25 equations (21 class T-values + 4 mod-p) already carry all the "1-character information" available without an external source. Deriving width-2 relations doesn't add new independent rank because they're linear combinations of the 1-character rows.

**What WOULD crack V^♮_12**: an independent T_g value for a Monster class we haven't yet gotten a validated eta-quotient formula for. Candidates remaining: 3C, 4C, 6C, 6D, 6E, 6F, 8C, 8D, 8E, 8F, 9B, 10A, 10C, 10D, 10E, 11A, 12A, 12C-J, and many higher-order classes.

Or: an entirely different *kind* of constraint — e.g., the Atkin–Lehner relation T_{4A}(τ) = −T_{2B}(τ + 1/2) from iter 15 is an example of a width-1 identity that came from eta-quotient arithmetic, not character theory. Finding more such "power-map / Atkin–Lehner" identities would provide new independent equations.

## Concrete next step these papers suggest

**Koike-style moonshine for L_2(7) as an auxiliary "subcomputation"**: Koike explicitly tabulated θ_m(z) for each L_2(7) element m, and these reproduce specific Monster Thompson series. If we implemented Koike's formulas for L_2(7), we'd get INDEPENDENT computations of T_{1A}, T_{7A}, T_{3A}, T_{4A}, T_{8B}. All already in our arsenal (eta-quotient). But Koike's paper shows L_2(5) and L_2(3) give other corresponding Monster classes, which might open to additional structural identities.

**Width-2 as a test for moonshine-ness of our V^♮_n data**: Dawsey–Ono's Theorem 1.1 says T(2, g; τ) is a weakly holomorphic modular function for every finite group G and every pair g = (g_1, g_2). Pick a specific (Monster) pair, compute T(2, ...)_n from our V^♮_n through n = 11, check whether the resulting q-series has the modular-form structure expected. This would be a NEW consistency verification of V^♮_n itself.

## A proof-of-concept width-2 computation

For Monster classes (2A, 3A): their product 2A · 3A — 2A generators and 3A generators together generate the Monster (Griess). The 2-character is

  χ_i^(2)(2A, 3A) = χ_i(2A) · χ_i(3A) − χ_i(2A · 3A)

The first term is explicitly computable. The second requires class-multiplication-coefficient data from GAP (ClassMultiplicationCoefficient function) to know how 2A · 3A distributes over Monster classes.

Would take another iteration or two to fully implement and verify. Straightforward but somewhat involved.
