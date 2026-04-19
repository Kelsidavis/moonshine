# Umbral moonshine — first steps

*Iteration 20: opening the second moonshine track.*

## Background

After monstrous moonshine (proven by Borcherds 1992), a second moonshine phenomenon was discovered by Eguchi-Ooguri-Tachikawa in 2010: **Mathieu moonshine**, connecting the sporadic group M₂₄ (largest Mathieu group) to the K3 surface and a specific mock modular form H^{(2)}(τ).

This extends to **umbral moonshine** (Cheng-Duncan-Harvey 2014), which associates 23 different groups (one per Niemeier lattice of rank 24 without A₁ root components) with specific mock modular forms. The Mathieu case is one of the 23 (the "λ=2" case, A₁^{24} Niemeier lattice).

Umbral moonshine was conjectured by Cheng-Duncan-Harvey and proven by Duncan-Griffin-Ono in 2015. All 23 groups' mock modular form coefficients decompose into non-negative integer combinations of the corresponding group's irreducible representation dimensions — the umbral analog of Conway-Norton.

## What we've computed (iter 20)

Starting small. The Mathieu case at λ=2:

- **Input 1**: M₂₄ irreducible representation dimensions — 26 of them, from ATLAS:
  1, 23, 45, 45, 231, 252, 253, 483, 770, 770, 990, 990, 1035, 1035, 1035, 1771, 2024, 2277, 3312, 3520, 5313, 5544, 5796, 10395, 10395, 10395.

- **Input 2**: First 10 coefficients A_n of the mock modular form H^{(2)}(τ):
  45, 231, 770, 2277, 5796, 13915, 30843, 65550, 132825, 258336.

- **Output** (`scripts/verify_mathieu_moonshine.py`): the first six A_n decompose directly into M₂₄ irreps:

  ```
  A_1  =     45  = 45               (M_24 irrep, direct)
  A_2  =    231  = 231              (direct)
  A_3  =    770  = 770              (direct)
  A_4  =   2277  = 2277             (direct)
  A_5  =   5796  = 5796             (direct)
  A_6  =  13915  = 3520 + 10395     (sum of two M_24 irreps)
  ```

  A_7 through A_10 need multi-irrep decompositions with multiplicities (our greedy search doesn't find them, but Eguchi-Hikami and others have published explicit multiplicities).

## Structural comparison with monstrous moonshine

| Feature              | Monstrous (iters 1-19) | Mathieu / Umbral |
|----------------------|------------------------|------------------|
| Group                | Monster M              | M₂₄ (Mathieu) + 22 others |
| Modular object       | j(τ) = weight-0 modular function on SL₂(ℤ) | H^{(2)}(τ) = weight-1/2 mock modular form |
| Graded module        | V^♮ = moonshine module (VOA, Borcherds-FLM) | K3 elliptic genus decomposition |
| Proof tool           | Borcherds denominator identity, no-ghost theorem | Duncan-Griffin-Ono (2015) via skew-holomorphic Jacobi forms |
| "Head" irrep match   | 196884 = 1 + 196883 (1978) | 45 = 45 (direct, 2010) |
| McKay-Thompson analog | T_g for 194 Monster classes | H_g for M₂₄ classes |

The key technical difference is mock vs. ordinary modular: H^{(2)} has a "holomorphic anomaly" (transforms like a modular form only up to an explicit non-holomorphic correction). Our monstrous-moonshine machinery doesn't directly apply.

## Next iterations

1. **Extend the A_n decomposition search** to handle multi-irrep multiplicities (beyond greedy). Need linear-programming or integer-program for each n.
2. **Analog of McKay-Thompson series**: for each M₂₄ conjugacy class g, compute H_g(τ) = Σ tr(g|V_n) q^{n-1/8} where V_n are the graded pieces of the conjectured M₂₄-module. This is the Eguchi-Hikami conjecture, now theorem.
3. **Happy-Family analog for umbral**: the 23 cases (one per Niemeier lattice) connect specific mock modular forms to specific groups. See if the structural-predictions pattern (χ₂(g) ↔ centralizer-quotient minimal irrep) has an analog.
4. **K3 geometric interpretation**: the A_n count specific BPS states on K3 surfaces. That's where the physics enters — and where our computational framework might hit a wall.

## Scope flag

This iteration opens the umbral track; we have the basic data and a verification script for the simplest case. A full umbral moonshine analysis analogous to iterations 1-19 of monstrous moonshine would likely take many more iterations (each of the 23 cases has its own structure). Reasonable next checkpoint: complete Mathieu case through coefficient A_20 and write up analogs of the iteration-7 Atkin-Lehner structure.
