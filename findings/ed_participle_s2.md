# -ed words: preterite vs participle S2 (2026-12-24)

Question: parallel to the -ing series (progressive at baseline, adjunct +2.9), does the -ed split show the same pattern? Finite preterite -ed (no be/have aux directly before) vs participle after an auxiliary.

Method: `experiments/ed_participle_s2.py`. English, non-control era, p_newline<0.9, len>=5 for -ed words (len>=4 for baseline), whole words only, small exclusion list (need, hundred, naked...). Baseline = other alphabetic content tokens. Poet-level bootstrap CIs, entropy-bin matching, within-poet paired difference (poets with >=5 target and >=20 baseline tokens).

| class | n | S2 | surprisal | entropy | 95% CI | entropy-matched diff | within-poet diff (poets +/total) |
|---|---|---|---|---|---|---|---|
| preterite (-ed, no aux) | 562 | +3.45 | 11.07 | 7.62 | 3.07..3.87 | +2.57 | +2.32 (31/32) |
| participle (after be/have) | 141 | +1.29 | 9.08 | 7.79 | 0.62..1.94 | +0.59 | +1.95 (3/4, too few poets) |
| other content words | 20109 | +0.86 | 8.46 | 7.60 | 0.75..0.98 | - | - |

Per-word (n>=8): followed +4.09, remembered +3.87, asked +2.30; looked -0.34, loved -1.32 (conformist, high-frequency).

## Finding
Preterite -ed carries a robust premium, +2.6 bits entropy-matched and 31 of 32 poets in the same direction. Participles after an auxiliary are close to baseline, and the auxiliary absorbs the surprise. This mirrors -ing: the premium goes with the verb that has to be licensed by narrative frame, not with the morphology. A bare preterite commits the poem to a past-tense narrative event, and the model rarely expects that commitment.

Caveats: the participle class is small (n=141, only 4 poets in the paired test). The aux rule misses participles after adverbs or other intervening words, and some preterites in that class are adjectival (tired, loved). Per-word means are noisy.

## Next steps
- Check whether the preterite premium falls off after the first few preterites in a poem (narrative-frame priming).
- Split preterites by narrative vs lyric poems.
- Use a POS tagger to replace the aux heuristic.
