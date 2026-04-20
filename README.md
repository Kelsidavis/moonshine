# Moonshine: computational walk through V^♮_n

A reproducible derivation of the Conway-Norton graded decomposition of the moonshine module V^♮ for grades n = 1..28, with ~6,300 independent consistency checks.

## What's in here

| Artifact | Description |
|----------|-------------|
| `data/v_flat_multiplicities_extended.json` | V^♮_n multiplicities for n = 1..28 (193 irreducibles × 28 grades) |
| `data/mckay_thompson/*.json` | 95 validated McKay-Thompson eta-quotient q-series (through n = 35) |
| `data/monster_character_full.json` | Full 194×194 Monster character table (GAP-extracted) |
| `data/all_mckay_thompson_extended.json` | T_g(n) for all 194 classes at n = 1..28 (computed from V^♮ decomposition) |
| `data/first_occurrence_table.json` | h(χ_i) for 63 Monster irreducible representations |
| `data/j_coefficients.json` | j-invariant q-expansion through q^50 |
| `notes/` | 20 synthesis documents — structural observations, proofs, literature review |
| `scripts/` | Derivation pipelines + 6 validation scripts |

## Key results

### V^♮_n uniquely derived for n = 1..28

The classical Conway-Norton 1979 table gives V^♮_1..5 explicitly. We extend this to n = 6..28 via a constrained-integer-programming pipeline:

```
for each n:
  A · x = b  over Z  where
    A[g][i] = Σ_{i' in Galois-orbit of i} χ_{i'}(g)  for g in our 94 classes
    b[g]    = T_g(n)  from eta-quotient formulas
    x[i]    = multiplicity of χ_i in V^♮_n
```

**n = 1..24**: closed by Galois-pair merging + bounded-max DFS (pure Python, < 1s total).

**n = 25..28**: requires Sage + Parma Polyhedra Library for exact-integer LP (12s to 40s per grade).

### Structural observations

1. **Galois-pair absence** (potentially novel): All 22 Galois-conjugate pairs of Monster irreducibles have multiplicity zero at every grade n ≤ 28. V^♮_{n≤28} lies entirely in the ℚ-rational subspace of the Monster representation ring. (See `notes/galois_pair_absence.md`.)

2. **h(χ_16) = h(χ_17) ≥ 29** — the most delayed Monster irreducibles relative to their dimensional lower bound. The Galois-conjugate pair via ℚ(√−23) of dim 8.98 × 10^15 has conformal weight ≥ 29 while dimensional fitting suggests ≥ 10.

3. **Non-monotonicity of conformal weight h in dimension** — four+ explicit inversions tabulated in `REPORT.md`.

4. **T_{pA}(n) ≡ j_n (mod p)** verified for all 15 supersingular primes at every derived grade (360+ congruences).

### Validation

```
python3 scripts/validate_all.py
```

Runs six independent integrity checks (~6,300 mathematical identities):

| Script | Checks what |
|--------|-------------|
| `run_all_checks.py` | 12 classical moonshine identities (power-map, Atkin-Lehner, etc.) |
| `verify_v_flat_all.py` | T_g(n) = Σ m_i(n) χ_i(g) for 94 classes × 28 grades |
| `verify_inner_product.py` | ⟨V^♮_n, V^♮_n⟩ = Σ m_i² agrees with Σ_g T_g(n)² / ⎸C(g)⎸ |
| `verify_orthogonality.py` | m_i(n) = Σ_g T_g(n) χ_i(g) / ⎸C(g)⎸ for every rational irrep |
| `verify_supersingular_congruence.py` | T_{pA}(n) ≡ j_n (mod p) for 15 primes × 28 grades |
| `verify_bootstrap.py` | Pre-GAP bootstrap values match authoritative table |

All scripts pass with zero mismatches.

## Reproducing

### Python 3 only (for n = 1..24)

```
git clone https://github.com/kelsidavis/moonshine
cd moonshine
python3 scripts/derive_v_flat_dfs.py   # Re-derives V^♮_1..24
python3 scripts/validate_all.py        # Runs all 6 validation scripts
```

Pure Python 3.9+ standard library. No external dependencies.

### Sage + python-flint (for n = 25..28)

```
python3 -m venv .venv
source .venv/bin/activate
pip install sympy python-flint
# (Sage installed separately: brew install --cask sage on macOS)

sage scripts/solve_n_sage_fast.sage 25 26 27 28
```

## Core scripts

| Script | Purpose |
|--------|---------|
| `scripts/eta_products.py` | q-series arithmetic for eta quotients |
| `scripts/j_invariant.py` | j(τ) from Eisenstein series |
| `scripts/derive_v_flat_rational.py` | Rational-subspace linear algebra over Q |
| `scripts/derive_v_flat_galois.py` | Galois-pair merging with cyclotomic arithmetic |
| `scripts/derive_v_flat_dfs.py` | DFS with bounded max_m (canonical for n ≤ 24) |
| `scripts/solve_n_sage_fast.sage` | Sage SNF + LLL + PPL pipeline (for n ≥ 25) |
| `scripts/solve_n_sage_common.sage` | Shared setup (OUR_CLASSES, GAP_MAPPING, build_system) |
| `scripts/extract_monster_v2.g` | GAP script for 194×194 character table extraction |

Derivation from raw first principles:
1. j-invariant from E_4, E_6 via `j_invariant.py`
2. Monster character table from GAP via `extract_monster_v2.g`
3. Eta-quotient hauptmoduln via `eta_products.py`
4. Linear algebra → V^♮ via `derive_v_flat_*.py`
5. Validation via `verify_*.py`

## Background

Monstrous moonshine (Conway-Norton 1979, Borcherds 1992) relates the Monster sporadic finite simple group to the j-invariant via the moonshine module V^♮ = ⊕_n V^♮_n, with

    Σ_{n ≥ -1} (dim V^♮_n) q^n = j(τ) − 744,

where each V^♮_n is a finite-dimensional representation of the Monster. Each Monster element g acts on V^♮_n, and the graded trace T_g(τ) = Σ (tr g | V^♮_n) q^n is the McKay-Thompson series — a hauptmodul for a specific genus-0 modular curve.

This repository computes the *irreducible decomposition* m_i(n) for each grade n, i.e., the numerical content of the moonshine conjecture.

Key references:
- Conway & Norton, "Monstrous moonshine", *Bull. London Math. Soc.* 11 (1979).
- Frenkel, Lepowsky & Meurman, *Vertex Operator Algebras and the Monster* (1988).
- Borcherds, "Monstrous moonshine and monstrous Lie superalgebras", *Invent. Math.* 109 (1992).
- Koike, "On moonshine for PSL_2(F_7)", *Adv. Stud. Pure Math.* 7 (1985).
- Dawsey & Ono, "Higher width moonshine" (2019).

## Status

**Current barrier at n = 29**: the integer LP to find non-negative solution has coefficients ~10²⁸, overflowing CBC/GLPK's floating-point backend. PPL (exact rationals) runs hours without completion. Likely needs fpLLL-based techniques or specialized Hensel lifting.

**Pipeline consumer summary** (for further work):
- Grades 1–24: pure-Python stdlib; seconds per grade.
- Grades 25–28: Sage + PPL; minutes per grade.
- Grades 29+: open problem in our pipeline.

## Citation

```bibtex
@misc{davis2026moonshine,
  author = {Davis, Kelsi},
  title = {Monstrous moonshine: computational walk through V^{\natural}_n for n \leq 28},
  year = {2026},
  url = {https://github.com/kelsidavis/moonshine},
}
```

See `CITATION.cff` for the machine-readable citation.

## License

MIT. See `LICENSE`.
