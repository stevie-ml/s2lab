# Love, affect and place vocabulary: entropy-matched S2 (2026-12-30)

**Question.** Earlier runs found that some lexical fields carry an S2 premium (clothing +2.62, silence +2.15, memory +1.30) and others are conformist (heart/soul/eyes, thresholds). Do *emotion* words, the most "poetic" vocabulary, behave the same way? Method: S2 minus the mean S2 of tokens in the same 1-nat entropy bin, with a 1000-sample bootstrap 95% CI. Newline-likely tokens are excluded. Script: `experiments/love_violence_place_vocab_s2.py`. Data: `results/love_violence_place_vocab_s2.json`, `results/affect_era_s2.json`.

| Group | n | matched S2 | 95% CI |
|---|---|---|---|
| hate/anger | 21 | +2.57 | [+0.82, +4.22] |
| pain/grief | 112 | **+1.20** | [+0.48, +1.99] |
| joy/delight | 89 | **+0.95** | [+0.27, +1.75] |
| journey/motion | 242 | +0.13 | [-0.27, +0.52] |
| love/desire | 181 | +0.06 | [-0.42, +0.60] |
| violence/blood | 56 | +0.27 | [-0.80, +1.37] |
| city/street/room | 177 | -0.10 | [-0.66, +0.47] |
| country/land | 132 | **-0.62** | [-1.21, -0.03] |

Per word (n>=8): grief +2.36, sad +1.92, tears +1.88, pain +1.47, glad +3.94, run +2.21, kill +2.24. Conformist: loved -1.01, love -0.39, streets -2.93, room -1.14, river -1.10, hills -1.26, cry -1.38.

## Finding
1. **Naming a negative or a positive emotion is a premium move, but "love" is not.** Pain/grief and joy vocabulary are chosen against the model's expectation (CIs exclude 0). "Love", the canonical poetry word, sits at baseline (-0.39 for the lemma, -1.01 for "loved"). The model expects it, so it carries no Straussian gap. This extends the earlier heart/soul/eyes result: the stock Romantic lexicon is conformist, and specific affect words (grief, glad, sad) are where poets deviate.
2. **Landscape nouns are mildly conformist (-0.62, CI excludes 0)**, matching the earlier finding that thresholds and plants are at or below baseline. Domestic and urban nouns are at baseline.
3. Era split (n 8-24 per cell, suggestive only): "love" is strongly conformist in early_modern (-2.98) and positive in metaphysical (+1.00) and romantic (+1.12). Joy is premium in dramatic_monologue (+3.19). Negative affect is premium in elegy (+1.67) but not in romantic or victorian (about -0.3).

## Caveats
Small word-level n; hate/anger has no word with n>=8, so its +2.57 is from sparse words. The era cells overlap with a few poems each. The corpus is skewed to canonical English poems.

## Next steps
- Test whether the grief/joy premium survives controlling for line position (line-final emotion words).
- Compare named emotion with emotion implied by a concrete image (e.g. "tears" vs "grief").
- Add elegy-heavy poems to firm up the elegy vs romantic negative-affect contrast.
