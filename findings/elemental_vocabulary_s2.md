# Classical Elements (Fire / Water / Earth / Air) and S₂

**Date:** 2026-12-28
**Experiment:** `experiments/elemental_vocabulary_s2.py`
**Data:** `results/elemental_vocabulary_s2.json`

## Question
Do words from the four classical elements carry systematically different S₂? Premium = S₂ minus the mean S₂ of tokens in the same integer-entropy bin (entropy-matched), 95% bootstrap CI. N = 62,432 tokens (newline-predicted tokens excluded); corpus mean S₂ −0.27. Lexicon is hand-built (~20 words per element), so n is small for individual words.

## Results
| Element | n | raw S₂ | mean H | matched premium | 95% CI |
|---|---|---|---|---|---|
| fire | 104 | +1.55 | 7.54 | **+1.83** | [+1.02, +2.72] |
| air | 323 | +0.25 | 8.46 | **+0.58** | [+0.17, +0.99] |
| water | 316 | −0.06 | 8.54 | +0.26 | [−0.20, +0.72] |
| earth | 208 | −0.32 | 8.49 | +0.01 | [−0.47, +0.54] |
| all | 951 | +0.16 | 8.39 | +0.49 | [+0.22, +0.76] |

Only fire and air have CIs excluding zero. Water and earth are indistinguishable from baseline.

## The premium lives in the rarer words; the headline nouns are conformist
Within each element, the canonical word is predictable and the peripheral word is a surprise (matched premium, n≥4):
- **fire:** burning +4.9, burn +3.5, ash +2.8, flame +2.6, ashes +2.4 — but the word *fire* itself −0.1.
- **water:** spring +2.9, ocean +2.6, wave +2.5, tears +1.9 — but *sea* −1.3, *river* −1.1, *rain* −0.5.
- **earth:** clay +2.7, stones +2.7, dust +2.0 — but *ground* −1.9, *hills* −1.3, *earth* −0.4.
- **air:** fog +5.8, cloud +5.7, wing +2.0, air +1.7 — but *sky* −1.5, *wings* −0.9.

So "sea", "sky", "ground" and "river" are the poetic defaults, which the model expects. The surprises are the less obvious members, especially transformed or process forms (burning, ash, ashes, drowned). Fire's high premium comes from its *consequence* vocabulary (ash, burn), not the noun fire.

## By era (all elemental words, matched premium, n≥20)
Objectivist +3.58 (n=23), early modern +1.58, modernist +1.02, contemporary +0.90, surrealist +0.91, riddle +0.98, victorian +0.78; romantic +0.06, postcolonial +0.06, prose poetry −0.58, ghazal −0.77, ekphrastic −0.86. Elements read as fulfilled convention in romantic, ghazal and ekphrastic verse, and as deviation in modernist/objectivist work. Era samples are small and unadjusted for word mix.

## Hypothesis
Elemental nouns are the lyric tradition's shared stock, so the model assigns them high probability. Poets generate surprise by moving along the element's *periphery* (fog, ash, clay, spring) rather than through its center. Compare with the colour finding, where rarity tiers predicted S₂ monotonically.

## Caveats
- Hand-picked lexicon; polysemy is not resolved (*spring* the season vs. the water source, *ash* the tree, *tears* the weeping).
- Word-level estimates with n of 4–20 are noisy.

## Next steps
- Disambiguate polysemous words (spring, ash) by context.
- Test whether the center/periphery split holds via GPT-2 unigram frequency instead of hand labels.
- Check whether an element word's premium falls when the same element has appeared earlier in the poem (priming).
