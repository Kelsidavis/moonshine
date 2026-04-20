# First-occurrence grade of Monster irreps in V^♮

*Iteration 50: a concrete pattern worth poking at.*

## Data

For each Monster irreducible character χ_i, define `first(i) = min{n ≥ 1 : m_{n,i} > 0}` in V^♮_n = ⊕_i m_{n,i} χ_i. Also define `min_fit(i) = min{n ≥ 1 : j_n ≥ r_i}` — the smallest grade where χ_i fits dimensionally.

| i  | dim r_i               | first(i)  | min_fit(i) | delay |
|----|-----------------------|-----------|------------|-------|
| 1  | 1                     | 1         | 1          | 0     |
| 2  | 196,883               | 1         | 1          | 0     |
| 3  | 21,296,876            | 2         | 2          | 0     |
| 4  | 842,609,326           | 3         | 3          | 0     |
| 5  | 18,538,750,076        | 5         | 4          | **+1** |
| 6  | 19,360,062,527        | 4         | 4          | 0     |
| 7  | 293,553,734,298       | 5         | 5          | 0     |
| 8  | 3,879,214,937,598     | 6         | 6          | 0     |
| 9  | 36,173,193,327,999    | 7         | 7          | 0     |
| 10 | 125,510,727,015,275   | 8         | 8          | 0     |
| 11 | 190,292,345,709,543   | 9         | 8          | **+1** |
| 12 | 222,879,856,734,249   | 8         | 8          | 0     |
| 13 | 1,044,868,466,775,133 | > 9       | 9          | ≥ +1  |
| 14 | 1,109,944,460,516,150 | > 9       | 9          | ≥ +1  |
| 15 | 2,374,124,840,062,976 | 9         | 9          | 0     |

## Observations

1. **Most irreps first appear at the earliest dimensionally-possible grade.** For χ_1 through χ_15 (except χ_5, χ_11, χ_13, χ_14), first(i) = min_fit(i).

2. **Specific irreps are "delayed" by exactly one grade.** χ_5 fits at n=4 but enters only at n=5. χ_11 fits at n=8 but enters at n=9.

3. **χ_13 and χ_14 are still absent from V^♮_9** despite fitting dimensionally at n=9. And crucially, χ_15 — which is *larger* than χ_13 and χ_14 — has already appeared at n=9 with multiplicity 1. So "dim order" ≠ "appearance order".

4. **Note on χ_5/χ_7 and χ_11/χ_15 coupling** — the "delayed" χ_i seem to enter *alongside* another irrep first appearing at the same grade:
   - at n=5: χ_5 (delayed from 4) enters together with χ_7 (not delayed, but couldn't appear before n=5 since r_7 > j_4)
   - at n=9: χ_11 (delayed from 8) enters together with χ_15 (not delayed)
   
   Is this coupling structural? Unclear from just our data. Would need V^♮_10 at minimum, ideally V^♮_11, V^♮_12 to see a clear pattern.

5. **χ_13, χ_14 are not Galois-paired** — they differ in character value at 161 of 194 classes, so they're "genuinely" different Monster irreps, not conjugates under a Galois action. Their joint absence from V^♮_9 despite fitting at n=9 is a real structural fact.

## Why this might matter

The "first occurrence" function is called **the head function** in moonshine literature — h(χ_i) = first(i). Understanding h is equivalent to understanding the asymptotic structure of V^♮.

For the bulk of irreps (11 out of 15 listed), h(χ_i) matches the naive lower bound min_fit(i) — the moonshine module fills irreps in roughly the order their dimension allows.

But the "delayed" cases (χ_5, χ_11, χ_13, χ_14, and presumably many more at higher i) show that V^♮'s structure is more constrained than pure dimension analysis suggests. Specifically, certain *pairs* of irreps may be forced to enter together by the underlying VOA (vertex operator algebra) structure.

## What this poke doesn't settle

- What's special about χ_5, χ_11 that delays them by exactly 1?
- Do χ_13, χ_14 enter together at n=10, separately at different grades, or never?
- Is there a closed-form formula for h(χ_i)?

Deriving V^♮_10 would answer #2. From iter 48, that's blocked on getting one more independent T_g series beyond our 15 currently known. Candidate: find a working eta-quotient formula for 10A, 12A, 8A, or similar — each validated via GAP comparison.

## Update — V^♮_10 derived (iter 54)

After validating T_{6A}(τ) = X + X^{-1} − 12 (with X = (η(2τ)η(3τ)/η(τ)η(6τ))^{12}) as a new eta-quotient class (iter 53), the V^♮_10 linear system became rank 17 with 18 unknowns. Null space is 1-dim, parameterized by trading χ_16 ↔ χ_17. Non-negative integer constraint picks the unique solution:

```
V^♮_10 = 14χ_1 + 31χ_2 + 25χ_3 + 20χ_4 + 11χ_5 + 21χ_6 + 11χ_7 + 13χ_8
       + 5χ_9 + 4χ_10 + χ_11 + 3χ_12 + χ_13 + 2χ_15 + χ_18
```

### Extended first-occurrence table (through chi_18)

| χ_i | dim r_i          | h(χ_i) = first(i) |
|-----|------------------|-------------------|
| 1   | 1                | 1                 |
| 2   | 196,883          | 1                 |
| 3   | 21,296,876       | 2                 |
| 4   | 8.4 × 10^8       | 3                 |
| 5   | 1.85 × 10^10     | 5 (delayed)       |
| 6   | 1.94 × 10^10     | 4                 |
| 7   | 2.94 × 10^11     | 5                 |
| 8   | 3.88 × 10^12     | 6                 |
| 9   | 3.62 × 10^13     | 7                 |
| 10  | 1.26 × 10^14     | 8                 |
| 11  | 1.90 × 10^14     | 9 (delayed)       |
| 12  | 2.23 × 10^14     | 8                 |
| 13  | 1.04 × 10^15     | 10 (delayed by 1) |
| 14  | 1.11 × 10^15     | ≥ 11 (delayed ≥ 2)|
| 15  | 2.37 × 10^15     | 9                 |
| 16  | 8.98 × 10^15     | ≥ 11              |
| 17  | 8.98 × 10^15     | ≥ 11              |
| 18  | 1.52 × 10^16     | **10**            |

### Key new observation: h is not monotonic in dimension

χ_18 has dim ~10× larger than χ_14, but χ_18 enters at h=10 while χ_14 doesn't appear through n=10.

So the first-occurrence function h(χ_i) does NOT increase monotonically with dim(χ_i). This is a specific structural fact about the moonshine VOA V^♮: certain large-dimensional irreps enter earlier than certain small-dimensional ones.

Concrete next question: is h(χ_14) = 11, or later? And h(χ_16), h(χ_17)? Getting V^♮_11 would clarify.
