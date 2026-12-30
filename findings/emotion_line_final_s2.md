# Do the grief/joy S2 premiums survive a line-position control? (2026-12-30)

**Question.** The previous run (`love_pain_place_vocab_s2.md`) found pain/grief (+1.20) and joy (+0.95) vocabulary carry an entropy-matched S2 premium while "love" does not. Line-final tokens have lower S2 (mean -0.80 vs -0.20 elsewhere), so could position explain it? Method: S2 minus the mean S2 of tokens in the same (1-nat entropy bin x line-final flag) cell; 1000-sample bootstrap 95% CI; newline-likely tokens excluded. Script: `experiments/emotion_line_final_s2.py`. Data: `results/emotion_line_final_s2.json`.

| Group | n | line-final share | entropy only | entropy + position | mid-line only |
|---|---|---|---|---|---|
| pain/grief | 112 | 10% | +1.20 [+0.48,+1.93] | **+1.20 [+0.54,+1.90]** | +1.24 [+0.46,+2.02] |
| joy/delight | 89 | 6% | +0.95 [+0.26,+1.77] | **+0.93 [+0.19,+1.69]** | +0.97 [+0.25,+1.73] |
| love | 148 | 5% | -0.32 [-0.88,+0.21] | -0.35 [-0.86,+0.17] | -0.32 [-0.87,+0.28] |
| abstract-named (grief, sorrow, joy, pleasure, delight, misery) | 64 | 6% | +0.77 [-0.06,+1.64] | +0.76 [-0.04,+1.62] | +0.95 [+0.13,+1.84] |
| concrete-embodied (tears, weep, wept, laugh(ed), laughter, cry, cried) | 61 | 15% | +1.02 [+0.03,+2.04] | +1.04 [+0.12,+2.01] | +0.88 [-0.09,+1.94] |

## Finding
1. **Position does not explain the premium.** Emotion words are rarely line-final (5-15%), and adding the line-final control changes the estimates by <0.05 nats. Pain/grief and joy keep CIs excluding 0; "love" stays at baseline.
2. **Named vs embodied emotion: no clear difference.** Abstract nouns (+0.76) and bodily expressions (+1.04) have overlapping CIs, so the premium is not specific to naming an emotion over showing it. This weakens the "naming vs imaging" hypothesis from the last run's next steps.
3. Line-final emotion words are too few (9-11 per group) to say anything on their own.

## Caveats
Small n per word group; word lists are hand-chosen; the abstract/concrete split is crude ("cry" and "laugh" are also verbs). Corpus skews to canonical English poems.

## Next steps
- Split by part of speech (noun "grief" vs verb "wept") to see whether the premium is a verb-choice effect.
- Test whether the preceding-token frame (e.g. "of grief", "with tears") accounts for it, as was found for heart/soul.
- Add elegy-heavy poems to firm up the elegy vs romantic contrast.
