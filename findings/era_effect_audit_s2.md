# Era effect audit: how much of poem-level S2 is era, author, or chance?
*2027-01-02 — statistical audit of the corpus's headline claims (experiments/era_effect_audit_s2.py)*

English poems only; eras with n>=8 (28 eras, 377 poems); poem-level bootstrap (2000x) and label-permutation (2000x) tests.

## Per-era mean poem S2 (95% bootstrap CI)
| era | n | mean S2 | CI | mean H | mean surprisal |
|---|---|---|---|---|---|
| haiku | 14 | +1.63 | [+1.13, +2.15] | 6.49 | 8.12 |
| clerihew | 10 | +1.55 | [+0.96, +2.07] | 6.88 | 8.43 |
| beat | 8 | +1.09 | [+0.33, +1.95] | 5.21 | 6.3 |
| modernist | 33 | +0.80 | [+0.37, +1.26] | 6.17 | 6.96 |
| fixed_form | 8 | +0.60 | [+0.17, +1.01] | 5.71 | 6.31 |
| ghazal | 8 | +0.56 | [+0.44, +0.68] | 5.39 | 5.96 |
| harlem_renaissance | 8 | +0.55 | [+0.14, +0.98] | 5.94 | 6.49 |
| 19th_century | 26 | +0.42 | [+0.13, +0.73] | 6.28 | 6.7 |
| imagist | 8 | +0.38 | [-0.25, +1.31] | 6.67 | 7.05 |
| victorian | 37 | +0.37 | [+0.20, +0.55] | 6.24 | 6.61 |
| elegy | 8 | +0.29 | [-0.05, +0.67] | 6.49 | 6.78 |
| contemporary | 25 | +0.26 | [-0.02, +0.57] | 5.76 | 6.02 |
| confessional | 8 | +0.26 | [-0.19, +0.73] | 6.53 | 6.79 |
| romantic | 25 | +0.17 | [-0.07, +0.42] | 6.23 | 6.41 |
| surrealist | 8 | +0.16 | [-0.17, +0.55] | 5.75 | 5.92 |
| early_modern | 13 | +0.13 | [-0.15, +0.45] | 6.39 | 6.52 |
| oulipo | 13 | +0.13 | [-0.27, +0.57] | 6.08 | 6.21 |
| ekphrastic | 8 | -0.04 | [-0.15, +0.06] | 6.69 | 6.65 |
| metaphysical | 8 | -0.06 | [-0.33, +0.20] | 6.54 | 6.48 |
| limerick | 10 | -0.06 | [-0.37, +0.27] | 5.93 | 5.87 |
| found_poetry | 9 | -0.08 | [-0.43, +0.30] | 4.64 | 4.57 |
| new_york_school | 26 | -0.12 | [-0.36, +0.13] | 6.19 | 6.07 |
| dramatic_monologue | 12 | -0.15 | [-0.34, +0.05] | 6.41 | 6.26 |
| 18th_century | 8 | -0.17 | [-0.29, -0.03] | 6.44 | 6.27 |
| prose_poetry | 12 | -0.18 | [-0.50, +0.18] | 5.44 | 5.26 |
| riddle_poetry | 8 | -0.18 | [-0.48, +0.13] | 6.39 | 6.21 |
| procedural | 8 | -0.32 | [-0.50, -0.15] | 5.86 | 5.54 |
| biblical | 8 | -0.39 | [-0.48, -0.27] | 4.9 | 4.51 |

## Variance explained (eta², permutation p)
| grouping | eta² | null expectation ≈(k-1)/(N-1) | perm p |
|---|---|---|---|
| era → poem S2 | 0.2918 | ~0.07 | 0.0005 |
| era → poem entropy | 0.2792 | same | 0.0005 |
| era → poem surprisal | 0.3727 | same | 0.0005 |
| era → S2 residual after log-length + mean H | 0.253 | same | 0.0005 |
| author (>=3 poems; 54 authors, 260 poems) → S2 | 0.6762 | ~0.20 | 0.0005 |
| author → S2 after removing era mean | 0.472 | ~0.20 | 0.0005 |

Length + mean entropy explain only R²=0.08 of poem S2 (S2 = 2.749 -0.334·ln n -0.141·H).

Bootstrap rank stability: highest era = haiku 53% / clerihew 38%; lowest = biblical 56% / procedural 19%.

## Findings
1. **Era is a real but moderate effect**: ~29% of poem-level S2 variance, far above the ~7% chance level (p<0.001), and it survives controlling for length and entropy (25%). Note era is largely a *surprisal* effect (eta² 0.37) rather than pure S2.
2. **Author is stronger than era**: after removing era means, author still explains ~47% of within-era variance vs ~20% expected by chance (p<0.001) — supporting the idea of poet-level information signatures over period style. (Caveat: authors with ≥3 poems were mostly chosen for the corpus by era, so the two are partially confounded.)
3. **Only the extremes are statistically secure.** Haiku/clerihew sit at the top and biblical/procedural at the bottom; the middle ~20 eras have overlapping CIs, so most pairwise "era X is more surprising than Y" claims in earlier findings with n≈8 deserve caution. Haiku and clerihew are short texts — short-poem S2 is inflated by context starvation (prior findings: length scaling), so even the top rank is partly a length artefact.
4. Biblical/procedural being lowest is plausibly memorization/repetition in GPT-2's training data, not poetics.

## Next steps
- Mixed-effects model (author nested in era) with token-count weights rather than poem-level means.
- Length-match haiku/clerihew against truncated first-N-token windows of long poems.
- Re-check earlier era rankings against these CIs and flag those that fall inside overlapping intervals.
