# moonshine

A computational exploration of monstrous moonshine, run as an iterated research loop.

## Premise

Monstrous moonshine connects the Monster sporadic group to the j-invariant modular function. Conway and Norton conjectured (1979) that the graded representation V = ⊕ V_n of the Monster has McKay-Thompson series T_g(τ) = Σ tr(g|V_n) q^(n-1) that are Hauptmoduln for genus-zero subgroups of SL₂(ℝ). Borcherds proved this (1992). Since then: Mathieu moonshine, umbral moonshine, and suspected deeper structure nobody has fully named.

This repo is a disciplined computational walk through the foundations, with the eventual aim of (a) producing clean reference datasets, (b) looking for patterns worth a mathematician's attention, (c) writing up what we learn.

## Layout

- `PLAN.md` — phased roadmap and current state
- `LOG.md` — append-only iteration log
- `scripts/` — Python implementations
- `data/` — computed coefficients, character tables, derived artifacts
- `notes/` — exposition and synthesis

## Running

Each iteration advances one concrete step. See `PLAN.md` for what's next.
