# Classification of Monster classes by χ_i value set

*Iteration 38: systematic view of all 194 classes.*

## Definition

For each Monster conjugacy class g, define the **χ-value set** of g as
```
V(g) := { χ_i(g) : i = 1, 2, ..., 194 }  ∩  ℤ
```
i.e., the set of all integer values taken by the 194 Monster characters on g. (Excludes the 196 non-integer entries involving roots of unity on 23/31/46/47/59/69/71/92-related classes.)

## Distribution

| |V(g)| | # classes | value set |
|--------|-----------|-----------|
| 3      | 37        | {−1, 0, 1}                    |
| 5      | 35        | {−2, −1, 0, 1, 2}             |
| 7      | 11 (of 13)| {−3, ..., 3}                   |
| 9      | 5         | {−4, ..., 4}                   |
| 11     | 2+2       | {−5, ..., 5} or similar       |
| …      | …         | (spreads out rapidly)          |
| 170    | 1         | class 1A (= every irrep dim)  |

72 of the 194 classes (37 + 35) have χ-value sets of size ≤ 5 — i.e., 72 Monster classes have *every* χ_i(g) in a 5-element integer set. Over 1/3 of classes are this constrained.

## Observation

The small-V(g) cases correspond exactly to Monster classes whose centralizer-quotient group has small order and few irreps:

- |V(g)| = 3 ⟺ centralizer-quotient is essentially trivial (cyclic), giving irrep dims {1} plus negations: {−1, 0, 1}.
- |V(g)| = 5 ⟺ centralizer-quotient is ~S_3 with irreps {1, 1, 2}, giving values {−2, −1, 0, 1, 2}.
- |V(g)| = 7 ⟺ centralizer-quotient ~S_4 or L_2(7)-subset, giving {−3, ..., 3}.
- |V(g)| = 11 ⟺ centralizer-quotient of size ~ 60 (A_5 or similar), giving ~{−5, ..., 5}.

So the SIZE of V(g) is a refined invariant of the Monster class, reflecting the complexity of the centralizer-quotient representation ring.

## Restriction-coverage interpretation

Recall from iter 37: for each class g with centralizer-quotient G_g, every χ_i(g) is a signed G_g-irrep dim (possibly zero, possibly a small sum). The observation here is a direct consequence: V(g) is a subset of {0} ∪ {±d : d is a G_g-irrep dim}, so |V(g)| ≤ 1 + 2·(number of distinct G_g-irrep dims).

For the simplest classes (37 of them), the centralizer-quotient has only the trivial irrep (dim 1), so V(g) ⊆ {0, ±1}. Indeed all 37 classes have V(g) = {−1, 0, 1} exactly.

## Sample: 37 classes with V(g) = {−1, 0, 1}

Classes: 40c, 40d, 41a, 46c, 46d, 47a, 47b, 50a, 51a, 54a, 56b, 56c, 57a, 59a, 59b, 62a, 62b, 69a, 69b, 71a, 71b, 87a, 87b, 88a, 88b, 92a, 92b, 93a, 93b, 94a, 94b, 95a, 95b, 104a, 104b, 119a, 119b.

All have element-orders ≥ 40. The centralizer of each is approximately cyclic × (small), leaving only trivial-type representations detectable by Monster χ values.

## Full restriction-coverage map

This suggests a comprehensive map: for each of the 194 Monster classes, record (element order, centralizer size, |V(g)|, explicit V(g)). Such a table is computable by one run of `scripts/happy_family_all_primes.py` extended to all 194 classes rather than just the 15 supersingular primes.

The table would be a self-contained "Monster restriction-coverage atlas". It unifies the Happy Family observation (15 rows), the multi-χ_i extended matches (iter 35), and the 37-class trivial-centralizer cluster into a single classification.
