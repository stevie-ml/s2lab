# Sound/Silence vs Plant Vocabulary and S₂

**Date:** 2026-12-29
**Experiment:** `experiments/sound_plant_vocabulary_s2.py`
**Data:** `results/sound_plant_vocabulary_s2.json`

## Question
Do acoustic words (silence, voice, music, noise) and botanical words (tree, flower) carry different S₂? Premium = S₂ minus the mean S₂ of tokens in the same integer-entropy bin, with 95% bootstrap CI. N = 62,432 tokens (newline-predicted tokens excluded); corpus mean S₂ −0.27. The lexicon is hand-built (~12–15 words per category).

## Results
| Category | n | raw S₂ | mean H | matched premium | 95% CI |
|---|---|---|---|---|---|
| silence | 121 | +1.79 | 7.70 | **+2.15** | [+1.51, +2.80] |
| noise | 66 | +0.57 | 8.74 | +0.93 | [−0.29, +2.24] |
| music | 130 | +0.12 | 7.89 | +0.43 | [−0.22, +1.12] |
| flower | 108 | −0.13 | 8.81 | +0.25 | [−0.33, +0.87] |
| tree | 129 | −0.15 | 9.05 | +0.20 | [−0.32, +0.81] |
| voice/speech | 148 | −0.40 | 8.02 | −0.08 | [−0.72, +0.56] |

Only the silence category has a CI that excludes zero, and its premium (+2.15) is the largest of any vocabulary domain I have seen in this repo apart from fire (+1.83) and clothing (+2.62).

## Word level (n≥8, matched premium)
- **Silence cluster:** quiet +2.9, silent +2.6, silence +2.0, still +1.75 (n=66, see caveat).
- **Producing sound is near baseline or conformist:** sing −0.05, song +0.2, voice −0.66, word −1.42, cry −1.38. The generic nouns of speech are the model's default.
- **Plants:** *wood* +2.35, *leaves* +1.15 and *rose* +0.95 are surprises. The head nouns *tree* (−2.2), *trees* (−1.66), *woods* (−1.22) and *grass* (−1.19) are conformist.

## Finding
The absence of sound is a surprise, and the presence of sound is not. Words for voice, singing and speech are predictable poetic furniture, whereas silence, quiet and silent are what the model does not expect. This is the same core-versus-periphery pattern seen in elements, colour and materials. Head nouns (tree, voice, word) are conformist and the less obvious member of each field is where the surprise sits. Silence stands apart because the whole category is surprising, not just its periphery.

## Caveats
- *still* is mostly the adverb ("still" = yet), not stillness. It is counted in silence, so the +2.15 is partly a function-word effect. Excluding it is the first next step.
- *wood*, *rose*, *ring* are polysemous.
- Hand-picked lexicon, unadjusted for era or poet mix. Word-level n is 8–66.

## Next steps
1. Rerun silence without *still*, and with sense disambiguation (verb vs noun *rose*).
2. Check whether silence tokens cluster at poem endings (closure by silence).
3. Test whether silence words lower the entropy of the following tokens (a "hush" effect).
