# Why our machinery works for exactly 5 primes

*A structural note on the boundary of what iterations 1-11 can reach.*

## The fact

Our eta-quotient Hauptmodul formulas

  T_{pA}(τ) = (η(τ)/η(pτ))^k + p^(k/2) · (η(pτ)/η(τ))^k + k,   T_{pB}(τ) = (η(τ)/η(pτ))^k + k

require **k = 24/(p-1) to be a positive integer**. The primes p satisfying this are exactly

  **p ∈ {2, 3, 5, 7, 13}.**

These are the five primes where p-1 ∈ {1, 2, 4, 6, 12} divides 24. (Since 24 = 2³·3, its divisors are {1, 2, 3, 4, 6, 8, 12, 24}, and p-1 in that set gives p in {2, 3, 4, 5, 7, 9, 13, 25}, of which the primes are {2, 3, 5, 7, 13}.)

For these five primes, k takes the values {24, 12, 6, 4, 2} — decreasing as p grows. k=24 for p=2 gives us the largest Fricke coefficient p^(k/2) = 4096; k=2 for p=13 gives the smallest, 13.

## The other 10 supersingular primes

The 15 primes dividing |Monster| are 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 41, 47, 59, 71 (the "supersingular primes"). Of these, exactly 5 give integer k via 24/(p-1):

| p  | p−1 | 24/(p−1)       | status |
|----|-----|----------------|--------|
| 2  | 1   | 24             | ✓ integer, our formulas work |
| 3  | 2   | 12             | ✓ |
| 5  | 4   | 6              | ✓ |
| 7  | 6   | 4              | ✓ |
| 11 | 10  | 12/5 = 2.4     | ✗ non-integer |
| 13 | 12  | 2              | ✓ |
| 17 | 16  | 3/2            | ✗ |
| 19 | 18  | 4/3            | ✗ |
| 23 | 22  | 12/11          | ✗ |
| 29 | 28  | 6/7            | ✗ |
| 31 | 30  | 4/5            | ✗ |
| 41 | 40  | 3/5            | ✗ |
| 47 | 46  | 12/23          | ✗ |
| 59 | 58  | 12/29          | ✗ |
| 71 | 70  | 12/35          | ✗ |

For the 10 primes with non-integer k, Γ_0(p)+ is still genus-zero (that's the content of Ogg's theorem / the moonshine conjecture's support), but the Hauptmoduln cannot be expressed as a naive eta-quotient of the form (η/η_p)^k. They require:

- **Products of eta at multiple levels** (e.g. η(τ)^a η(11τ)^b with specific (a,b) giving integer leading exponent), possibly together with **Hecke operators** applied to j.
- Or: the Hauptmodul as a ratio of weight-2 cusp forms (X_0(p) as an elliptic curve for p=11, 17, 19).

## What this means for our character-table predictions

Our multiplier identity

  χ_i(pA) − χ_i(pB) = p^(k/2) · c_i(k)

with closed forms c_2(k)=1, c_3(k)=k−1, c_4(k)=(k+2)(k−1)/2 (p≥3), c_6(k)=k(k+1)(k+8)/6−(2k+1)−(k+2)(k−1)/2 (p≥4) — is **entirely dependent on k being an integer**. Plugging k=12/5 into c_3(k) gives 7/5, which cannot equal an integer character difference. So the framework genuinely breaks at p=11 and higher non-supersingular-integer primes.

What we'd need to extend to 11A, 17A, etc.:

1. A different Hauptmodul formula, e.g. via Borcherds products or Hecke-operator traces: `T_{11A}(τ) = (j(τ) | T_{11})(τ)` normalized.
2. Transcribe the published coefficients (Conway-Norton Table 3 has them for all 194 classes).
3. Or: derive via the **Monstrous Moonshine genus-zero classification** — Ford-McKay-Norton 1994 proved every T_g is a Hauptmodul for a specific genus-zero group Γ_g; knowing Γ_g lets us compute T_g numerically by finding the unique q-expansion-normalized generator.

## Why the 5-prime pattern is beautiful

The divisors of 24 controlling the eta-quotient machinery is not a coincidence — 24 is the dimension of the Leech lattice, and η(τ)^24 = Δ(τ) is the modular discriminant. The fact that 24/(p−1) picks out exactly the primes {2, 3, 5, 7, 13} is part of a deeper story: these are the primes where the subspace of weight-12 modular forms on Γ_0(p)+ has dimension 1 (just Δ or its pullback), making the eta-quotient formula clean.

For the other supersingular primes, weight-12 forms have higher dimension, and the Hauptmodul construction needs more moving parts. But — miraculously — they still exist, and Γ_0(p)+ is still genus zero for all 15 supersingular primes. That extra miracle is the "monstrous" part of monstrous moonshine.

## Action items

- Keep the current framework tight around the 5 primes where it works cleanly. Don't force-fit to 11A, 17A, etc. without the right formula.
- When we do want to add those classes, the path forward is: (a) transcribe coefficients from Conway-Norton, (b) verify by implementing Ford-McKay-Norton genus-zero reconstruction, or (c) install GAP/SageMath and use their built-in McKay-Thompson series tables.
