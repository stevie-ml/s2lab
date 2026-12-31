# Food, sleep/dream, travel and clothing vocabulary — matched S2 (2026-12-31)

Question: do everyday-life lexical fields (not yet covered by the affect, sensory, money/machine, landscape studies) carry an S2 premium? Method: S2 minus the mean S2 of tokens in the same (entropy bin × line-final) cell; 1000-sample bootstrap 95% CI. Script: `experiments/food_sleep_travel_s2.py`; data: `results/food_sleep_travel_s2.json`. Corpus: 510 poems.

| Field | n | matched S2 premium | 95% CI |
|---|---|---|---|
| food/drink | 102 | +0.79 | [+0.04, +1.56] |
| sleep/dream | 130 | +0.84 | [+0.20, +1.48] |
| travel/motion | 118 | +1.29 | [+0.62, +2.02] |
| clothing/cloth | 29 | +1.55 | [-0.11, +3.35] (too few tokens) |

Per word (n>=8): fruit +0.98, drink -0.04, ate -0.47, **wine -1.23** (food); sleep +0.73, bed +0.70, dream +0.67, dreams +0.39; walk +1.06, road +0.76, ship -0.21, path -0.59.

## Finding
Three of four fields carry a positive premium (~+0.8 to +1.3), comparable to the affect (+1.0-1.2) and money/machine (+1.5) fields. Within fields the pattern echoes the "canonical vs variant" result: stock poetic items (wine, path, ship) are conformist or near zero, while plain everyday items (walk, road, bed, fruit) are the premium carriers. Plain-life words are where poets surprise the model; stock-poetic props are where they don't.

## Caveats
Small per-word n; word lists hand-picked; line-final share is only ~5-10% so the line-final control has little leverage here; clothing CI includes 0.

## Next steps
Test the stock-vs-plain split directly with a frequency-in-poetry-vs-prose score per word; extend lists with a lemmatizer; add era split.
