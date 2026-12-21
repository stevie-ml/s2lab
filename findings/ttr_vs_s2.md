# Vocabulary richness (MATTR) vs S2 — 2026-12-21

**Question:** Do poems/poets with richer vocabulary have different information signatures?
**Method:** `experiments/ttr_vs_s2.py`. MATTR (moving-average type-token ratio, window 50 words) per English poem (n=379, poems ≥50 words, controls excluded). Spearman + partial Pearson controlling log length. Results: `results/ttr_vs_s2.json`.

## Poem-level correlations with MATTR
| Metric | Spearman ρ | Partial r (ctrl length) |
|---|---|---|
| mean surprisal | +0.55 | +0.57 (p~1e-34) |
| mean entropy | +0.57 | +0.58 (p~1e-35) |
| pos-S2 ratio | +0.53 | +0.53 |
| frac tokens S2>2 | +0.33 | +0.32 |
| **mean S2** | +0.07 (p=.2) | +0.09 (p=.08) |
| S2 std | -0.04 | -0.02 |

## MATTR quartiles
| Q | MATTR | surprisal | entropy | mean S2 |
|---|---|---|---|---|
| 1 (most repetitive) | 0.649 | 5.36 | 5.24 | 0.121 |
| 2 | 0.758 | 6.00 | 5.78 | 0.218 |
| 3 | 0.811 | 6.46 | 6.18 | 0.274 |
| 4 (richest) | 0.868 | 6.75 | 6.49 | 0.262 |

Poet-level (n=20 poets ≥4 poems): MATTR vs mean surprisal ρ=+0.61 (p=.005); vs mean S2 ρ=-0.04. Lowest MATTR: Stein (.54), Scottish ballads, Hebrew Bible, Blake. Highest: Browning, Pope, Tennyson, Hopkins, Keats. Per-era correlations are unstable (n≈8–37) and mixed in sign.

## Finding
**Vocabulary richness raises surprisal and entropy in lockstep and leaves S2 almost untouched.** Repetitive poems are predictable (the model learns the repeats in-context), so both surprisal and entropy drop; richer poems raise both. S2 = surprisal − entropy cancels this, so S2 is largely *independent* of lexical diversity — it is not a proxy for vocabulary size. Slight tendency: the lowest-richness quartile has lower S2 (0.12 vs ~0.26), consistent with repetition absorbing surprise, but the effect is small (partial r=.09, p=.08). The fraction of high-S2 tokens does rise with richness (r=.32), so richer poems contain more spikes even though the mean is unchanged — the mean is pulled down by negative-S2 tokens too.

Caveat: MATTR is itself partly produced by repetition (refrain, anaphora), so this overlaps with earlier repetition findings; GPT-2 in-context copying is the likely mechanism.

## Next steps
- Regress S2 spike rate on MATTR while masking repeated tokens, to separate "repetition absorbs surprise" from true lexical diversity.
- Test whether poets with high MATTR and *high* S2 (Hopkins) differ in rank-strategy from high-MATTR/low-S2 (Browning, Shelley).
- Use residual S2 given MATTR as a richness-corrected poet fingerprint.
