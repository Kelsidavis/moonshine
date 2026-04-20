# Monster irrep dimensions satisfy tight modular constraints at supersingular primes

*Iteration 43.*

## The observation

For several primes p, every one of the 194 Monster irreducible representation dimensions satisfies

    d ≡ 0, 1, or p-1   (mod p).

Verified numerically (from GAP's authoritative character table):

| p  | d ≡ 0 mod p | d ≡ 1 mod p | d ≡ p−1 mod p | in allowed set | exceptions |
|----|-----------|-----------|---------------|----------------|------------|
| 41 | 153       | 23        | 18            | **194 / 194**  | 0          |
| 47 | 144       | 27        | 19            | 190 / 194      | 4 (all at d ≡ 23 mod 47) |
| 59 | 163       | 12        | 17            | 192 / 194      | 2 (at d ≡ 29 mod 59) |
| 71 | 157       | 15        | 20            | 192 / 194      | 2 (at d ≡ 35 mod 71) |

Run `scripts/modular_constraints.py` (or the inline in iter-43 LOG entry) to reproduce.

## Why

For a class g of order p (prime) with nearly-cyclic centralizer C_M(g), every Monster irrep V_i has a character value

    χ_i(g) = m_0 − m_1

where m_0 is the multiplicity of the trivial p-th-root eigenvalue on V_i|_{C(g)} and m_1 is the common multiplicity of each non-trivial p-th-root (all equal by integrality). The total dim constraint is

    dim V_i = m_0 + (p − 1)·m_1  ⇒  m_0 = (dim V_i + (p − 1)·χ_i(g)) / p.

For m_0 to be a non-negative integer, `dim V_i + (p−1)·χ_i(g) ≡ 0 (mod p)`, i.e., `dim V_i ≡ −(p−1)·χ_i(g) ≡ χ_i(g) (mod p)`.

So **dim V_i mod p equals χ_i(g) mod p**.

If V(g) = {−1, 0, 1} (the "trivial-V" case), then every dim V_i mod p ∈ {0, 1, p−1}. And we verified 37 Monster classes have this trivial-V property, yielding the modular constraint for every prime p such that some order-p class has V(g) = {−1, 0, 1}.

## The 4 exceptions at p = 47

Four Monster irreps have dim ≡ 23 mod 47. This means χ_i(47A) ≡ 23 mod 47 for those i — but 23 = (47−1)/2. For 47 to give χ ∈ {−1, 0, 1}, we'd need 23 ≡ {−1, 0, 1} mod 47, which it isn't. So those 4 irreps have χ_i(47A) *not* in {−1, 0, 1}.

Indeed, the GAP character table confirms: some χ_i on 47a take *irrational* values (sums of primitive 47-th roots of unity), specifically at irreps associated to Galois-conjugate class pairs (47a ↔ 47b). Our `V(g)` counted only integer entries; the 4 "exceptions" correspond to χ values that are algebraic integers in Q(ζ_47), not rational integers.

Similar explanations hold at p = 59 (2 exceptions, Galois-paired 59a/59b) and p = 71 (2 exceptions, 71a/71b).

At p = 41, there's ONLY ONE class of order 41 (no 41b), so no Galois-conjugate pair, and all χ values are rational integers. Hence the constraint is 194/194.

## Consequence: modular structure of Monster irrep dim multiset

Let D = multiset of 194 Monster irrep dimensions. For each p ∈ {41, 47, 59, 71}, the reduction D mod p is concentrated in 3-4 specific residues. This is a substantial structural fact about the Monster's representation theory — implied by the Schur-Frobenius modular structure of the 194 × 194 character table.

## Relationship to Ogg's theorem

Ogg observed (1975) that the 15 primes dividing |Monster| = |M| coincide *exactly* with the "supersingular primes": primes p such that every supersingular elliptic curve in characteristic p has its j-invariant in F_p (rather than F_{p²}). Equivalently: primes where X₀(p)⁺ has genus 0.

The modular constraint on Monster irrep dimensions is closely related: it reflects the p-modular reduction of the Monster group's representation ring, which is constrained by the fact that Monster has a cyclic Sylow-p subgroup for the 15 supersingular primes.

Our observation makes this concrete at p ∈ {41, 47, 59, 71}: the Monster irrep dimensions mod p cluster into {0, 1, p−1}. At smaller supersingular primes (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31), the constraint is weaker because the centralizer of a p-element is larger than cyclic, giving χ values beyond {−1, 0, 1} and hence dim residues beyond {0, 1, p−1}.
