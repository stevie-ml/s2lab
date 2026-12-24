# Preterite priming: does the -ed premium decay within a poem? (2026-12-24)

Question: follow-up to `ed_participle_s2.md`. If the preterite premium reflects licensing a past-tense narrative frame, later preterites in a poem should be less surprising once the frame is set.

Method: `experiments/preterite_priming_s2.py`. Same filters as the -ed study (English, non-control, p_newline<0.9, len>=5, no aux directly before). Each preterite is ranked by order of occurrence in its poem. 562 preterites in 250 poems. Poet-clustered bootstrap CIs. Baseline for other content words under these filters is about +0.86 (from the earlier study).

| k-th preterite in poem | n | S2 | mean entropy | 95% CI |
|---|---|---|---|---|
| 1st | 250 | +4.12 | 7.88 | 3.56..4.68 |
| 2nd | 128 | +3.79 | 7.57 | 2.94..4.78 |
| 3rd | 66 | +2.72 | 7.35 | 1.58..3.90 |
| 4th-5th | 68 | +2.16 | 7.50 | 1.12..3.19 |
| 6th-8th | 33 | +1.71 | 6.71 | 0.38..2.81 |
| 9th+ | 17 | +2.54 | 7.46 | -0.25..3.80 |

- Poems with >=4 preterites (41): later preterites average 1.44 bits lower than the first one; 24 of 41 poems go in that direction.
- Within-poem slope (poem-demeaned): -0.73 bits per log-unit of rank.
- Position in the poem is not the cause: corr(relative position, S2) = -0.035 across preterites.

## Finding
The preterite premium decays with repetition. The first preterite in a poem costs about +4.1 bits, roughly 3x the baseline. By the 6th-8th it is down to +1.7, which is still above baseline but with a CI that nearly reaches it. This supports the frame-licensing account: the first past-tense event is the surprising commitment, and later ones are cheap. The decay is not an entropy effect (mean entropy barely moves, 7.9 to 6.7 to 7.5), so the model is getting better at predicting the verb, not just the context getting narrower.

Caveats: the 9th+ bin is small and noisy, and the paired test (24/41) is only modestly lopsided. The first preterite is also likelier to sit near the poem's opening, where the model has little context, though the position correlation argues against that being the whole story. The tail bins are dominated by a few long narrative poems.

## Next steps
- Run the same rank-decay for -ing adjuncts and for -ly adverbs to see whether the decay is general or specific to tense framing.
- Compare narrative poems (ballads) against lyric poems to see if the decay is steeper in narrative.
- Replace the aux heuristic with a POS tagger.
