# Work, money, city and machine vocabulary: matched S2 premium (2026-12-30)

**Question.** Affect words (pain/grief, joy) carry an S2 premium over entropy-matched baselines. Does everyday socio-economic vocabulary behave the same way, or is it conformist like heart/soul? Method: S2 minus the mean S2 of tokens in the same (1-nat entropy bin x line-final flag) cell, newline-likely tokens excluded, English poems only, 1000-sample bootstrap 95% CI. Script: `experiments/work_money_urban_s2.py`; data: `results/work_money_urban_s2.json`.

| Group | n | matched S2 [95% CI] |
|---|---|---|
| money/commerce | 88 | **+1.57 [+0.70,+2.34]** |
| machine/modern | 46 | **+1.50 [+0.50,+2.61]** |
| work/labor | 83 | +0.34 [-0.43,+1.14] |
| country/field | 103 | +0.13 [-0.53,+0.80] |
| city/street/house/door | 207 | -0.37 [-0.86,+0.14] |

Selected words (n>=8): rich +4.02, poor +1.98, town +1.68, car +1.61, gold +1.56, silver +1.54, wood +2.39; door -2.05, streets -2.91, hands -1.52, room -1.09.

Robustness: money without rich/poor still +1.15 [+0.26,+2.02]; machine without "car" +1.43 [+0.11,+2.96].

## Finding
1. **Money and machine words are poets' "off-register" vocabulary**: a premium of about +1.5 nats, comparable to grief/joy, and not driven by one word.
2. **Domestic/urban and pastoral words are at or below baseline.** Doors, rooms, streets and hands are strongly conformist (-1 to -3), consistent with the earlier heart/soul "possessive frame" result. The model expects poems to be about interiors and landscapes; it does not expect commerce or machinery.
3. Hypothesis: premium tracks mismatch with the genre prior (what GPT-2 expects poems to be about), not word concreteness: concrete nouns split both ways (door -2.05, gold +1.56).

## Caveats
Hand-chosen word lists; small n per word; era splits are mostly under the n=15 cutoff so no era claim is made; "car"/"iron" may include non-modern senses; homographs (wood, rich as a predicate) not disambiguated.

## Next steps
- Test the genre-prior hypothesis directly: correlate each word's matched S2 with its corpus-wide frequency in poetry vs a prose reference (use the corpus's prose controls).
- Check money/machine premium by era once more 20th-c. poems are added (industrial-era poems, Objectivists).
- Add 5-10 poems on labor, finance and technology to the corpus to firm up n.
