# Sensory-modality, sea, music, food and sleep vocabulary: entropy x line-final matched S2 (2026-12-30)

**Question.** Earlier runs mapped affect, inner-life, money/work and place vocabulary. Do the five senses and the remaining stock fields (sea, music, food, sleep/night) carry a Straussian-gap premium? Method: S2 minus the mean S2 of tokens in the same (1-nat entropy bin x line-final flag) cell; newline-likely tokens (p_newline >= 0.9) excluded; 1000-sample bootstrap 95% CI. Script: `experiments/sensory_sea_music_vocab_s2.py`. Data: `results/sensory_sea_music_vocab_s2.json`.

| Group | n | matched S2 | 95% CI |
|---|---|---|---|
| sight (see/saw/seen/look/gaze/behold/watch) | 203 | **-0.53** | [-0.96, -0.10] |
| hearing (hear/heard/sound/song/sing/voice) | 213 | +0.37 | [-0.16, +0.86] |
| touch (touch/feel/felt/hand/hold/held) | 174 | -0.44 | [-0.87, +0.05] |
| taste/smell | 71 | +0.55 | [-0.29, +1.52] |
| sea/ship | 156 | +0.09 | [-0.56, +0.70] |
| music | 57 | **+1.43** | [+0.32, +2.58] |
| food/drink | 121 | +0.53 | [-0.17, +1.19] |
| sleep/night | 182 | -0.29 | [-0.83, +0.24] |

Per word (n>=8): felt +2.74, ocean +2.65, wave +2.51, bitter +2.44, music +2.19, bell +2.18, nights +1.99, touch +1.68, held +1.55. Conformist: hand -1.94, hands -1.49, seen -1.42, see -1.36, night -1.27, sea -1.25, wine -1.23, saw -1.20, voice -0.68.

## Finding
1. **Seeing is mildly conformist; hearing is not.** Sight verbs sit below baseline (CI excludes 0), driven by the lemma "see/seen/saw" (about -1.3). Poets reach for "see" where the model expects it. Auditory words are at or above baseline, and music words are a clear premium (+1.43).
2. **The stock noun is conformist, its neighbours are not.** Within each field the headline word is predictable (sea -1.25, night -1.27, hand -1.94, wine -1.23), while the less canonical sibling is a premium (ocean +2.65, wave +2.51, nights +1.99, music +2.19). This repeats the heart/soul/eyes and love results: the model has the canonical lexicon, so deviation lives in the specific or inflected variant.
3. **Past-tense/perfective felt and held** (+2.74, +1.55) are premium while body nouns hand/hands are strongly conformist, consistent with the earlier "named affect vs body part" split.

## Caveats
Word-level n is small (8-100), groups are hand-picked, CIs for six of eight groups include 0. Singular vs plural and lemma vs variant comparisons are descriptive; no multiple-comparison correction. Corpus is skewed to canonical English poems.

## Next steps
- Test the "canonical lemma conformist, variant premium" pattern systematically: for every lemma with >=2 surface forms (n>=8 each), compare the most frequent form's matched S2 to its rarer forms.
- Check whether "see" conformity is a frame effect ("to see", "I see") like the "my ___" heart/soul result.
- Add more music/ekphrastic poems to firm up the +1.43.
