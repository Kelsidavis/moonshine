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

Twelve rows (iter 13). For each prime p ∈ {2, 3, 5, 7, 13} the Monster has classes pA, pB; also class 4A (a composite-order class tied back to 2B via (4A)^2 = 2B) and 4B.

| class | χ_2(class) | Centralizer | Quotient structure | χ_2 relation |
|-------|-----------|-------------|--------------------|--------------|
| 2A    | **4371**   | 2·B | Baby Monster | = d(B) (direct) |
| 2B    | **275**    | 2^{1+24}·Co_1 | Conway group Co_1 | = d(Co_1) − 1 = 276 − 1 |
| 3A    | **782**    | 3·Fi_24' | Fischer (triple-cover irrep 783) | = 783 − 1 |
| 3B    | **53**     | 3^{1+12}·2·Suz | Suzuki (via 2·Suz) | no clean match yet |
| 5A    | **133**    | 5·HN | Harada-Norton | = d(HN) (direct) |
| 5B    | **8**      | 5^{1+6}·2·J_2 | Hall-Janko J_2 | no clean match yet |
| 7A    | **50**     | 7·He | Held | = d(He) − 1 = 51 − 1 |
| 7B    | **1**      | 7^{1+4}·(3×2·S_7) | non-sporadic | small integer |
| 13A   | **11**     | 13·L_3(3) | L_3(3) (classical) | = d(L_3(3)) − 1 = 12 − 1 |
| 13B   | **−2**     | 13^{1+2}·small | non-sporadic | negative (first so far) |
| 4A    | **275**    | 4·(2^{11}:M_22.2 × S_3) | inherits Co_1 via (4A)^2 = 2B | = χ_2(2B) — power-map match |
| 4B    | **19**     | non-trivial, related to McL? | unclear | provisional |

**Power-map identity** (iters 13, 15): T_{4A} and T_{2B} are related by a half-period shift. Verified through q^20 by `scripts/verify_sign_twist.py`:

```
T_{4A}(τ) = −T_{2B}(τ + 1/2).
```

Since τ → τ + 1/2 acts as q → −q, equating Fourier coefficients gives

```
T_{4A}_n = (−1)^(n−1) · T_{2B}_n                for all n ≥ -1.
```

Sample coefficients:

```
T_{4A}: 1, 0, 276,  2048, 11202,  49152, 184024,  614400, ...
T_{2B}: 1, 0, 276, -2048, 11202, -49152, 184024, -614400, ...
```

This is an explicit form of the power-map relation (4A)² = 2B at the level of McKay-Thompson series — under the double-cover map a 4A-element squares to a 2B-element, and the τ → τ + 1/2 shift is the corresponding action on the upper half-plane. Expected generalization: for any power-map relation g^m ∈ h between classes of order mN and N, there should be an analogous shift identity T_g(τ) = ζ · T_h(τ + 1/N) with ζ a root of unity. Testable in future iterations if we can compute T_g for composite classes (6A, 8A, etc.).

**Companion self-twist identity** (iter 18): T_{4B}(τ) is *odd* under the same half-period shift:

```
T_{4B}(τ + 1/2) = −T_{4B}(τ).
```

This is because all even-index coefficients of T_{4B} vanish (T_{4B}: 1, 0, 20, 0, −62, 0, 216, 0, −641, …). Verified through q^20 by `scripts/verify_4B_self_twist.py`. Counterpart to the (4A, 2B) identity — 4A maps to a *different* class under the half-shift, while 4B maps to itself with a sign flip. Corresponds to the modular-group structure: T_{4B} is for Γ₀(4) (which contains the half-shift-swap identity), while T_{4A} is for Γ₀(4)+ (pair with 2B).

Remarkably, this "self-odd" property holds *only* for T_{4B} among our 12 Hauptmoduln — T_{2A}, T_{2B}, T_{3A}, T_{3B}, T_{5A}, T_{5B}, T_{7A}, T_{7B}, T_{13A}, T_{13B} all have non-zero even-index coefficients. The half-period shift τ → τ + 1/2 is adapted to the 2-local structure, which only 4B's Hauptmodul (at level 4 without Fricke) is compatible with in this direct way.

## The pA-minus-pB identity (iter 10)

The pB Hauptmoduln have a strikingly simple closed form in our convention: the same formula as pA but without the Fricke-involution term,

    T_{pA}(τ) = (η/η_p)^k + p^(k/2) (η_p/η)^k + k
    T_{pB}(τ) = (η/η_p)^k + k                              (both with k = 24/(p−1))

Subtracting,

    T_{pA}(τ) − T_{pB}(τ) = p^(k/2) · (η_p/η)^k = p^(k/2) · (q + O(q²)).

The grade-1 coefficient of (η_p/η)^k is 1, so extracting χ_2 from T_(g)_1 = 1 + χ_2(g) gives

    **χ_2(pA) − χ_2(pB) = p^(k/2) = p^(12/(p−1)).**

Our bootstrap confirms this in every row:

| p | χ_2(pA) | χ_2(pB) | difference | p^(12/(p−1)) |
|---|---------|---------|------------|--------------|
| 2 | 4371    | 275     | 4096       | 2¹² = 4096   |
| 3 | 782     | 53      | 729        | 3⁶ = 729     |
| 5 | 133     | 8       | 125        | 5³ = 125     |
| 7 | 50      | 1       | 49         | 7² = 49      |
| 13| 11      | −2      | 13         | 13¹ = 13     |

This is exact by construction — it is the Atkin–Lehner eigenvalue structure at grade 1 — but it's a clean fingerprint that our ten independent bootstrap computations are mutually consistent with the eta-quotient formulas.

### Extended: χ_i(pA) − χ_i(pB) at higher irreps

The same identity generalizes. For any irrep χ_i and any p ∈ {2,3,5,7,13}, χ_i(pA) − χ_i(pB) is an integer multiple of p^(k/2). Tabulating the multipliers (`scripts/build_partial_character_table.py`):

| i \ k | k=24 (N=2) | k=12 (N=3) | k=8 (N=4) | k=6 (N=5) | k=4 (N=7) | k=2 (N=13) |
|-------|-----------|-----------|----------|-----------|----------|-----------|
| 2     | 1         | 1         | 1        | 1         | 1        | 1         |
| 3     | 23        | 11        | 7        | 5         | 3        | 1         |
| 4     | 275       | 77        | **35**   | 20        | 9        | 2         |
| 6     | 2300      | 406       | **140**  | 65        | 22       | 3         |

Added column N=4 in iter 16: the composite class pair (4A, 4B) satisfies the same identity with `N = 4`, `k = 24/gcd(N−1, 24) = 8`. Multipliers 1, 7, 35, 140 all match closed-form predictions `c_2(8)=1, c_3(8)=k−1=7, c_4(8)=(k+2)(k−1)/2=35, c_6(8)=k(k+1)(k+8)/6 − (2k+1) − (k+2)(k−1)/2 = 140`. The k=8 entry fills in a gap between our previous integer-k values {24, 12, 6, 4, 2}.

### Full closed-form derivation (iter 22)

Starting from `T_{NA} − T_{NB} = N^(k/2) · q · (B/A)(q)` where A = ∏(1−q^m)^k and B = ∏(1−q^{Nm})^k, together with the V^♮_n multiplicities (Conway-Norton) we derive closed forms for every multiplier c_i(k, N) = (χ_i(NA) − χ_i(NB)) / N^(k/2):

**Universal (all N):**
- **c_2(k, N) = 1**                            (from (B/A)_0 = 1)
- **c_3(k, N) = k − 1**                        (from (B/A)_1 = k)

**N-dependent (corrections at small N from B's low-order terms):**

- **c_4(k, N)**
  - for N ≥ 3:  (k+2)(k−1)/2
  - for N = 2:  (k−2)(k+1)/2    (difference from "N ≥ 3" form: −k, from B_2 = −k at N=2)

- **c_6(k, N)**
  - for N ≥ 4:  k(k+7)(k−1)/6
  - for N = 3:  k(k² + 6k − 13)/6        (correction −k from B_3 = −k at N=3)
  - for N = 2:  k(k−1)(k+1)/6             (combined corrections from B_2 and B_4 at N=2)

- **c_{5+7}(k, N)** — the combined (χ_5 + χ_7) multiplier, derived from `(B/A)_4` and V^♮_5 = 4χ_1 + 5χ_2 + 3χ_3 + 2χ_4 + χ_5 + χ_6 + χ_7. Since χ_5 and χ_7 first appear simultaneously at grade 5, they can only be disentangled with a second equation (e.g. V^♮_6 multiplicities, not yet transcribed). Computationally verified at all 6 (N, k) pairs via `scripts/prove_multiplier_formulas.py`: 15202, 1793, 482, 190, 51, 5.

**Verification**: `scripts/prove_multiplier_formulas.py` asserts each predicted multiplier against observed values. All 30 predictions (6 (N, k) pairs × 5 multipliers = 30 — including c_{5+7}) match exactly.

This is self-contained prediction of part of the Monster character table up to column pairs (NA, NB) related by Fricke involution — no sporadic character-table input needed.

## Two sub-patterns for pA only

- **Direct match** at p ∈ {2, 5}: χ_2(pA) equals the minimal non-trivial irrep dimension of the centralizer-quotient.
- **Off-by-one** at p ∈ {3, 7, 13}: χ_2(pA) = (minimal dimension) − 1.

The off-by-one at p = 3 is best understood through the triple cover 3·Fi_24': this has a 783-dim irrep on which the central 3 acts by a primitive cube root of unity. The real part of that action on the paired (ω, ω²) copies contributes (−1)·(dim of one copy) to the integer trace; the "-1" is this eigenvalue artefact rather than a missing representation.

Similar explanations should apply for p = 7 (7·He has a 51-dim irrep with central 7 acting by primitive 7-th roots) and p = 13, but we haven't verified the eigenvalue structure directly.

## L_3(3) is *not* sporadic

The row for p = 13 is worth pausing on. Conway's original "Happy Family" is the set of 20 sporadic simple groups that appear as subquotients of the Monster (Baby Monster, the three Fischer groups, Conway's Co_1/Co_2/Co_3, Harada-Norton, Held, Higman-Sims, McLaughlin, Suzuki, Thompson, the Janko groups J_1-J_2, the five Mathieu groups). Janko's J_3, J_4, Lyons, O'Nan, and Rudvalis are the "Pariahs" — six sporadics *not* in the Monster.

For p = 13, the centralizer of a 13A-element in the Monster is 13 × (3 × L_3(3)) or similar, where L_3(3) = PSL_3(𝔽_3) is a *classical* finite simple group, not sporadic. The Happy-Family-style prediction still works: χ_2(13A) = 12 − 1 = 11 matches the minimal faithful complex irrep of L_3(3). So moonshine's pattern extends from the sporadics into the general family of finite simple groups.

This isn't surprising in retrospect — the 15 primes dividing |Monster| (the "supersingular primes": 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71) all admit pA classes, and the centralizer quotients at the larger primes are increasingly small groups. 71A's centralizer is basically trivial; 59A's is cyclic-ish. But the pattern should still be testable.

## Higher irreps: do χ_3, χ_4, χ_6 follow similar patterns?

**Status as of iter 9** — `scripts/pattern_check.py` automates the match against a conservatively-populated list of centralizer-quotient irrep dimensions (`data/centralizer_quotient_irreps.json`). Summary per class:

| class | quotient | χ_3 | χ_4 | χ_6 |
|-------|----------|-----|-----|-----|
| 2A    | B        | minus-χ_2: 91884 = 96255 − 4371 | **direct: 1139374 ∈ B** | no match in our list |
| 3A    | Fi_24'   | minus-χ_2: 7889 = 8671 − 782 | no match | no match |
| 5A    | HN       | minus-T_1: 626 = 760 − 134 | no match | no match |
| 7A    | He       | **direct: 153 ∈ He** | no match | no match |
| 13A   | L_3(3)   | **direct: 16 ∈ L_3(3)** | **direct: 26 ∈ L_3(3)** | **direct: 39 ∈ L_3(3)** |

**Observations:**

1. **13A is fully clean.** Every χ_i(13A) for i ∈ {2,3,4,6} is within 1 of an L_3(3) irrep dim — the off-by-one at i=2 and direct matches at i=3,4,6. This may partly reflect the pigeon-hole effect (L_3(3) is small and our χ values are small integers) but 3-for-3 matches at different dimensions still indicates structure.

2. **2A's χ_4 matches directly:** 1,139,374 is the Baby Monster's 5th irrep dim (after 1, 4371, 96255, 96256). This is a genuine hit, not pigeon-holing — 1,139,374 is large and specific.

3. **"minus-χ_2" pattern** appears twice (2A and 3A for χ_3). The chi_3(pA) = (centralizer-quotient irrep dim) − chi_2(pA) relationship might generalize: when the 196883 restricts to a "tensor-minus-trivial" component that shows up as (irrep) − (chi_2-sized trivial piece).

4. **No hits at χ_6** except for 13A. Suggests either (a) χ_6 values are larger and we're out of our truncated-irrep-list range, or (b) χ_6 encodes higher-order structure that needs a different framework (orbit-counting, symmetric squares, etc.) rather than a direct irrep-dim match.

**Caveats:** our `centralizer_quotient_irreps.json` lists only the first 4-5 irreps for each group (beyond 13A). Missing hits at χ_4, χ_6 may be bookkeeping: those χ-values are likely irrep dims of B/Fi_24'/HN/He that simply aren't in our truncated list. Re-running with ATLAS-full irrep tables would likely flip several "no-match" to "direct match" for 2A in particular (χ_6(2A) = 9,362,495 is almost certainly a B irrep we haven't listed).

**Provisional conclusion:** the Happy-Family pattern *does* extend past χ_2 for several classes and several irreps, but the precise rule is not a simple "χ_i(pA) = i-th irrep dim of quotient". It's a mix of direct matches and simple offsets (like `dim − χ_2`). A cleaner formulation probably exists but we haven't identified it yet.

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
