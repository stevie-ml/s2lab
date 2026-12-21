# Concrete-noun domains and S2: food, household, urban, pastoral, sea, sky, body

**Date:** 2026-12-21
**Script:** `experiments/domestic_vs_nature_lexicon_s2.py` | **Data:** `results/domestic_vs_nature_lexicon_s2.json`

## Question
Is S2 higher for concrete-noun domains that GPT-2 does not associate with "poetic" contexts (food, household, urban-industrial) than for conventional poetic furniture (pastoral, sky, sea)?

## Method
Whole-word, space-initial English tokens, excluding control and non-English poems. N = 48,348 tokens. Baseline mean S2 is 0.496. Each domain is compared with the baseline by Mann-Whitney U. I also compare domain residuals after a linear fit of S2 on entropy.

## Results
| Domain | n | mean S2 | mean surprisal | mean entropy | % S2>4 | p vs all |
|---|---|---|---|---|---|---|
| food_drink | 88 | **+0.95** | 8.54 | 7.59 | 19.3% | 0.0087 |
| urban_industrial | 90 | +0.01 | 8.78 | 8.78 | 14.4% | 0.95 |
| sea_water | 237 | -0.50 | 7.98 | 8.48 | 16.0% | 0.019 |
| household | 201 | -0.44 | 7.69 | 8.13 | 9.0% | 0.055 |
| sky_celestial | 274 | -0.43 | 7.95 | 8.38 | 10.6% | 0.17 |
| pastoral | 288 | -0.42 | 8.32 | 8.74 | 9.4% | 0.12 |
| body | 509 | **-1.44** | 6.87 | 8.31 | 7.7% | 2e-18 |

Pairwise: food > pastoral by +1.37 (p=0.0016). Food > household by +1.39 (p=0.0009). Household, urban and pastoral do not differ significantly.

Entropy-adjusted residuals (S2 minus the entropy-predicted S2): food +1.27, urban +1.10, pastoral +0.65, sky +0.40, sea +0.40, household +0.23, body -0.65.

Words with n>=8:
- Highest mean S2: glass (+6.08), bones (+3.68), ocean (+2.32), wave (+2.27).
- Lowest mean S2: streets (-3.31), heart (-2.70), table (-2.67), hair (-2.52), door (-2.31), hand (-2.34), eyes (-2.30).

## Findings
1. **Food and drink are the one "unpoetic" domain that is reliably surprising.** The effect holds after the entropy adjustment. Surprisal is high (8.5) even though contexts are lower-entropy (7.6), so the word is a real departure from expectation.
2. **The household and urban hypotheses are not supported.** Household words have S2 close to pastoral words. Urban words are high-surprisal but also arrive in high-entropy contexts, so the surprise is warranted rather than "Straussian". Urban n=90 is small.
3. **Body words are the most predictable domain** (S2 -1.44). Surprisal is the lowest (6.9), at roughly baseline entropy. The model expects `heart`, `hand` and `eyes` almost anywhere in verse. This matches the earlier content-versus-function and cliché findings.
4. **Within each domain a few words carry the signal.** `glass` and `bones` score high. `table`, `door` and `streets` score very low, so lexical identity matters more than domain. Domain-level effects are partly driven by these items.
5. **Era splits are too thin to read** (n<30 per cell, with signs flipping). I do not interpret them.

## Caveats
- The word lists are hand-built and small. The food list includes polysemous items (`salt`, `corn`, `oil`, `glass`, `green`).
- I only check the next token for subword continuation, so some multi-token words may be partly counted.
- Entropy adjustment is a single linear fit, so it is crude.
- No frequency control beyond the entropy fit.

## Next steps
- Bootstrap by poem to confirm the food effect is not driven by a few poems. Candidates are New York School, Plath and Williams plums-style poems.
- Add a word-frequency control (GPT-2 unigram log-prob) to separate "rare word" from "unexpected in context".
- Expand lists using embedding neighbours and test again with matched sample sizes.
- Compare the same word lists in the prose controls.
