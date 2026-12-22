# Word-initial sound class vs S2 (2026-12-22)

**Question:** Does the onset sound of a word (plosive, fricative, nasal, liquid/glide, vowel) predict S2? Sound-symbolism hypothesis: poets choose sounds, so onsets might carry an S2 signature.

**Method:** `experiments/initial_sound_class_s2.py` — 41,245 whole-word English tokens (non-control poems, precomputed GPT-2 values), classified by spelling-based onset. Baseline S2 = 0.001.

## Raw results
| onset | n | mean S2 | surprisal | entropy | length-residual S2 |
|---|---|---|---|---|---|
| plosive (p b t d k g c) | 8744 | **+1.138** | 8.82 | 7.69 | +0.77 |
| fricative (f v s z h, sh, ph) | 8246 | +0.579 | 8.01 | 7.43 | +0.25 |
| liquid/glide (l r w y) | 5357 | +0.345 | 7.82 | 7.48 | +0.06 |
| nasal (m n) | 3256 | -0.087 | 6.86 | 6.94 | -0.03 |
| vowel | 10222 | -0.699 | 5.63 | 6.33 | -0.01 |
| th- | 4480 | **-2.189** | 4.10 | 6.29 | -2.02 |

Kruskal-Wallis p ≈ 0. Taken at face value: plosives are "ambush" onsets, th- words are the most predictable.

## The confound (the real finding)
th- is almost entirely function words (the, that, this, they, there…), and vowel onsets are dominated by a/an/and/in/of/is/on. Excluding the 150 most frequent word types, the ranking changes:

| onset (content-ish words) | n | mean S2 | type-level mean S2 |
|---|---|---|---|
| vowel | 2288 | **+2.45** | 2.50 |
| plosive | 6433 | +1.89 | 1.95 |
| fricative | 5216 | +1.50 | 1.67 |
| nasal | 1430 | +1.50 | 1.52 |
| liquid/glide | 3109 | +1.42 | 1.64 |
| th- | 369 | +1.35 | 1.64 |

Kruskal p ≈ 1e-22 still, but th- vanishes as an outlier (+1.35, in line with the rest) and the apparent "plosive effect" is mostly a function-word-share effect: vowel-initial tokens swing from the lowest S2 to the highest depending on whether function words are removed (Simpson-style reversal).

## Interpretation
- Onset phonology has no clean sound-symbolic S2 signature; the raw gradient is lexical frequency in disguise (S2 gap between function and content words ≈ 3+ bits dwarfs any onset effect).
- Residual onset differences among content words are small (≈1 bit spread) and the vowel-initial excess may reflect a/an agreement: GPT-2 strongly predicts "a" vs "an", so a vowel-initial *content* word after "an" is licensed, but after a consonant context it's a surprising break (untested).
- Note: `top1` field in the JSON is unreliable (rank is 1-indexed in the data); ignore it.

## Next steps
1. Test the a/an hypothesis: S2 of vowel-initial content words conditional on the preceding determiner.
2. Use CMU dict phonemes instead of spelling for onsets (silent h, "one", "use").
3. Matched-frequency comparison (bin by corpus frequency) to isolate any residual onset effect.
