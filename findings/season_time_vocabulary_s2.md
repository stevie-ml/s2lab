# Seasons and times of day: entropy-matched S2 (2026-12-28)

**Question.** Are the stock temporal nouns of poetry (seasons, dawn/dusk, night, day, months) surprising choices, or conformist ones? Method as in `elemental_vocabulary_s2`: S2 minus the mean S2 of all corpus tokens in the same integer-entropy bin. N = 62,432 tokens, 510 poems, GPT-2 small. Bootstrap 95% CIs. Script: `experiments/season_time_vocabulary_s2.py`.

Ambiguous words ("may", "fall", "march") were dropped in the final run. In the first run they were included and the season premium was +1.90 instead of +2.44.

| Class | n | raw S2 | mean H | matched S2 | 95% CI |
|---|---|---|---|---|---|
| season (spring/summer/autumn/winter) | 68 | +2.04 | 8.05 | **+2.44** | 1.49–3.36 |
| month names | 11 | +5.61 | 7.34 | +6.01 | 4.12–7.64 (tiny n) |
| evening/dusk/twilight | 34 | +1.46 | 8.72 | +1.83 | 0.77–2.95 |
| morning/dawn | 39 | +0.50 | 8.01 | +0.87 | -0.33–2.03 (n.s.) |
| day/days/noon | 145 | -0.89 | 6.66 | -0.66 | -1.22 – -0.08 |
| night/midnight | 116 | -1.04 | 6.76 | -0.79 | -1.33 – -0.14 |
| all temporal | 413 | +0.05 | 7.23 | +0.34 | -0.05–0.73 |

Per word (n>=15, matched-S2 not shown, raw S2): spring +2.90, summer +1.56, evening +0.78, morning +0.01, days -0.29, day -1.02, night -1.23.

By era (all temporal words, raw S2): romantic +0.55, 19th_century +0.51, victorian +0.34, dramatic_monologue +0.32, modernist -0.32.

## Finding
Temporal vocabulary splits in two.
- **Cyclical, named time** (seasons, months, dusk) is a surprise site. The model is uncertain at those slots (H of 7.3–8.7 bits) and the poet picks a specific cycle-position, so S2 is high.
- **Generic, ambient time** (day, night) is conformist. `night` and `day` sit about 0.7–0.8 bits below baseline even though the model is fairly confident there (H about 6.7). They are filler for "all night", "every day", "one day" formulae.

The poets' favorite time words are therefore the safest tokens, and the seasons are where they deviate. This echoes the elemental result, where core nouns (sea, sky) were conformist and peripheral ones were surprising.

## Caveats
- Month names (n=11) and individual seasons (n=16–24) are small samples.
- "Spring" is also a noun for water or a verb, and "winter" and "summer" may be proper-noun-like in titles. I did not disambiguate senses.
- The season premium is partly an entropy effect, since H is high at these slots. The matched baseline controls for this, but not for the position in the line.

## Next steps
- Add a line-position control, since seasons may cluster in line-final or title-adjacent slots.
- Check whether the season premium holds after excluding the token directly after "of", "in" and "the", the likely formulaic contexts ("the spring of", "in winter").
- Compare the seasonal vocabulary of the haiku subset, which has kigo conventions, with the rest.
- Test whether the season token raises the model's later prediction of other seasonal words (priming).
