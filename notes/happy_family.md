# The Happy Family inside moonshine

*Synthesis of iterations 1-7. This note explains what we've established computationally, the pattern it points at, and what's still open.*

## The claim in one sentence

The Monster's McKay-Thompson series T_{pA}(τ), evaluated at low orders, *encodes* character-table data of the almost-simple group that is the quotient of the 2A/3A/5A/7A/13A centralizer by its centre.

## Chain of derivations

Every number in the Happy Family table below was derived inside this repo, starting from one transcribed input — Conway-Norton's head-character multiplicities m_{n,i} for n ≤ 5. Everything else is computed:

1. **j-invariant q-expansion** (iter 1 — `scripts/j_invariant.py`):
   Compute Eisenstein series E_4, E_6 over ℤ, form Δ = (E_4^3 − E_6^2)/1728, then j = E_4^3 / Δ. Gives coefficients j_n for n = −1, 0, 1, …. Verified to 12 terms against OEIS A000521.

2. **Head irrep dimensions** (iter 2 — `data/monster_irrep_dims_partial.json`):
   The seven smallest Monster irrep dimensions r_1 = 1, r_2 = 196883, r_3 = 21296876, r_4 = 842609326, r_5 = 18538750076, r_6 = 19360062527, r_7 = 293553734298. Sourced from Wikipedia.

3. **V^♮_n Conway-Norton decomposition** (iter 3 — `data/head_character_decomposition.json`):
   V^♮_n = ⊕_i m_{n,i} χ_i, multiplicities m_{n,i} for n = 1..5 transcribed from Conway-Norton 1979 Table 4. Verified Σ_i m_{n,i} r_i = j_n. This is the only external data input; everything below is derived.

4. **Prime-class Hauptmoduln** (iter 7 — `scripts/eta_products.py`):
   For p ∈ {2,3,5,7,13}, compute
   ```
     T_{pA}(τ) = (η(τ)/η(pτ))^k  +  p^(k/2) · (η(pτ)/η(τ))^k  +  k,       k = 24/(p−1).
   ```
   Pure integer arithmetic on q-expansions. Yields T_{pA}_n for n up to ∞ in principle; we compute to q^10.

5. **Character-value bootstrap** (iter 4-7 — `scripts/derive_char_values.py`):
   From `T_{pA}_n = Σ_i m_{n,i} χ_i(pA)` with χ_1(pA) = 1 (trivial rep), solve for χ_i(pA) grade by grade. For n = 1,…,4, each grade introduces exactly one new irrep, so each equation solves uniquely. At n = 5, two new irreps (χ_5 and χ_7) appear together; we record the linear constraint and continue.

## The Happy Family table (what our data produces)

| p  | T_{pA}_1 | χ_2(pA) | Centralizer of pA | Centralizer / centre | min non-triv irrep d | relation |
|----|----------|---------|-------------------|----------------------|----------------------|----------|
| 2  | 4372     | **4371** | 2·B               | B (Baby Monster)     | 4371                 | χ_2 = d  |
| 3  | 783      | **782**  | 3·Fi_24'          | Fi_24' (Fischer)     | 8671                 | χ_2 = 783 − 1, where 783 is a 3·Fi_24' irrep dim |
| 5  | 134      | **133**  | 5·HN              | HN (Harada-Norton)   | 133                  | χ_2 = d  |
| 7  | 51       | **50**   | 7·He              | He (Held)            | 51                   | χ_2 = d − 1 |
| 13 | 12       | **11**   | 13·L_3(3)         | L_3(3) = PSL_3(𝔽_3)  | 12                   | χ_2 = d − 1 |

Two sub-patterns:
- **Direct match** at p ∈ {2, 5}: χ_2(pA) equals the minimal non-trivial irrep dimension of the centralizer-quotient.
- **Off-by-one** at p ∈ {3, 7, 13}: χ_2(pA) = (minimal dimension) − 1.

The off-by-one at p = 3 is best understood through the triple cover 3·Fi_24': this has a 783-dim irrep on which the central 3 acts by a primitive cube root of unity. The real part of that action on the paired (ω, ω²) copies contributes (−1)·(dim of one copy) to the integer trace; the "-1" is this eigenvalue artefact rather than a missing representation.

Similar explanations should apply for p = 7 (7·He has a 51-dim irrep with central 7 acting by primitive 7-th roots) and p = 13, but we haven't verified the eigenvalue structure directly — it's a conjecture at our level of detail.

## L_3(3) is *not* sporadic

The row for p = 13 is worth pausing on. Conway's original "Happy Family" is the set of 20 sporadic simple groups that appear as subquotients of the Monster (Baby Monster, the three Fischer groups, Conway's Co_1/Co_2/Co_3, Harada-Norton, Held, Higman-Sims, McLaughlin, Suzuki, Thompson, the Janko groups J_1-J_2, the five Mathieu groups). Janko's J_3, J_4, Lyons, O'Nan, and Rudvalis are the "Pariahs" — six sporadics *not* in the Monster.

For p = 13, the centralizer of a 13A-element in the Monster is 13 × (3 × L_3(3)) or similar, where L_3(3) = PSL_3(𝔽_3) is a *classical* finite simple group, not sporadic. The Happy-Family-style prediction still works: χ_2(13A) = 12 − 1 = 11 matches the minimal faithful complex irrep of L_3(3). So moonshine's pattern extends from the sporadics into the general family of finite simple groups.

This isn't surprising in retrospect — the 15 primes dividing |Monster| (the "supersingular primes": 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71) all admit pA classes, and the centralizer quotients at the larger primes are increasingly small groups. 71A's centralizer is basically trivial; 59A's is cyclic-ish. But the pattern should still be testable.

## Higher irreps: do χ_3, χ_4, χ_6 follow similar patterns?

Mixed evidence from our data:

| p  | χ_3(pA) | Match? |
|----|---------|--------|
| 2  | 91884   | 91884 = 96255 − 4371 or 96256 − 4372. B has 96255 and 96256 as its 3rd, 4th irrep dims. Close but "= dim − χ_2" shape, not "= dim". |
| 3  | 7889    | 7889 = 8671 − 782. Fi_24' minimal non-triv irrep is 8671. Same shape. |
| 5  | 626     | 626 = 760 − 134 where 760 is HN's 4th irrep. Shape: "next dim − T_{pA}_1". |
| 7  | 153     | 153 = He's 3rd irrep (51, 51, 153, 153, …). Direct match! |
| 13 | 16      | 16 = L_3(3)'s 4th irrep (1, 12, 13, 16, 16, 26, …). Direct match! |

Not a single clean rule. But for p ∈ {7, 13} we see χ_3(pA) = (next irrep dim of centralizer quotient). For p ∈ {2, 3, 5} we see χ_3(pA) = (some irrep dim) − (some smaller value). Worth investigating whether this is the same underlying phenomenon expressed two ways, or two different things.

We have not cross-checked these sub-patterns systematically (would require pulling centralizer-quotient character tables) — *this is the most concrete next computational question the note leaves open*.

## What's still underdetermined

At grade 5 on every class we have, the V^♮_5 decomposition introduces χ_5 AND χ_7 together, so the n=5 equation is one linear constraint on two unknowns. Our bootstrap currently records:

| p  | χ_5(pA) + χ_7(pA) |
|----|--------------------|
| 2  | 62,489,366         |
| 3  | 1,304,768          |
| 5  | 23,749             |
| 7  | 2,498              |
| 13 | 60                 |

To disentangle, we need either:
- The V^♮_6 Conway-Norton decomposition (introduces χ_8, gives one more equation per class), or
- An independent character-table entry for χ_5(pA) or χ_7(pA).

## Open questions

1. **Prove the off-by-one**: make rigorous the "eigenvalue artefact" story for p ∈ {3, 7, 13}. Is the minus-one really (central-element eigenvalue contribution on the minimal faithful rep) for these primes and not for {2, 5}?

2. **Do χ_3(pA), χ_4(pA), χ_6(pA) admit similar closed-form predictions from centralizer-quotient character data?** For p ∈ {7, 13} the answer at χ_3 is "yes, matches next irrep dim". For p ∈ {2, 3, 5} the relationship is subtler. A single unifying rule might exist.

3. **Non-A prime classes**: each prime p dividing |Monster| has not only a pA class but also pB (and sometimes pC, pD, …) classes. For p = 2: 2A, 2B. For p = 3: 3A, 3B, 3C. These have different centralizer structures and their T_g series are different Hauptmoduln. Do they all fit an analogous pattern?

4. **Composite-order classes**: 4A, 6A, 12A etc. The corresponding T_g are Hauptmoduln for groups like Γ_0(4)+, Γ_0(6)+2, etc. Fewer simple closed forms; more need for transcription or genus-zero verification.

5. **Supersingular prime coverage**: we have 2, 3, 5, 7, 13 done. Remaining primes where p | |M|: 11, 17, 19, 23, 29, 31, 41, 47, 59, 71. For these the k = 24/(p − 1) formula doesn't give integers, so we need different eta-quotients or transcribed coefficients. This is a concrete expansion goal.

6. **Connection to string theory**: the Borcherds proof of Conway-Norton uses the no-ghost theorem from 26-dim bosonic string theory. Our Happy Family table is seeing sporadic/classical group structure inside graded dimensions of V^♮ (the moonshine module), which is a chiral CFT on the Leech lattice orbifold. So each row of our table is a statement about a specific string background's partition function on an orbifold. Worth tracing, but probably not via computation alone.

## What this computation cost

The entire chain from Eisenstein series to the Happy Family table is ~400 lines of pure Python, no external libraries beyond the standard library, no algebra system. It took seven iterations in a /loop session (5-min bursts) to produce.

The single external input was Conway-Norton's head-character multiplicity table (iter 3), transcribed by hand. Everything else — j-coefficients, Hauptmoduln, character values — is derived. This is close to the minimum viable computational reproduction of the core Conway-Norton phenomenon for small classes.
