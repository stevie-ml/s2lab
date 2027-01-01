# Repeat-lag curve: how fast does a repeated word's surprise recover? (2027-01-01)

**Question.** When a content word recurs in a poem, how do S2 and surprisal depend on the lag since its previous occurrence? Does the "re-mention discount" decay with distance?

**Method.** `experiments/repeat_lag_s2.py`, 510 poems. Word-initial tokens, alphabetic, length >= 3, stopwords removed. Each re-occurrence is binned by token lag to the previous occurrence. The last column compares it with the same word's first-mention S2 in the same poem, so word identity is controlled. Results are in `results/repeat_lag_s2.json`.

| lag (tokens) | n | mean S2 | surprisal | entropy | S2 minus own first-mention S2 |
|---|---|---|---|---|---|
| first mention | 19387 | 1.76 | 9.90 | 8.14 | - |
| 1-5 | 396 | -1.35 | 4.61 | 5.97 | -3.34 |
| 6-15 | 694 | -1.92 | 3.90 | 5.81 | -3.67 |
| 16-40 | 929 | -1.41 | 4.03 | 5.43 | -2.82 |
| 41-100 | 1072 | -1.19 | 4.50 | 5.68 | -2.30 |
| >100 | 513 | -0.69 | 6.53 | 7.22 | -1.76 |

## Finding
1. Re-mention is a large discount: S2 falls from +1.76 to about -1.4, and surprisal halves (9.9 to about 4).
2. The discount is **non-monotonic in lag**. It is deepest at 6-15 tokens (-3.67 vs own first mention), not at 1-5. Very close repeats (1-5) are slightly more surprising than medium-lag repeats. A plausible reading is that immediate repetition is a marked rhetorical gesture (epizeuxis, stuttering), not a default copy.
3. Beyond about 15 tokens the discount decays steadily, from -3.67 to -1.76 at more than 100 tokens, and surprisal returns to 6.5. GPT-2's in-context recall fades with distance, so a distant refrain is partly "re-learned" as surprise.
4. Practical use: a repeat at lag 6-40 is a low-S2 anchor (refrain or anaphora scaffold). Repeats at lag above 100 behave more like new information to the model.

**Caveats.** The lag 1-5 cell is small, so the dip may be noise. Lag is in GPT-2 tokens, not words or lines. Word-initial tokens only. First mentions are not matched on position in the poem. Position is a confound: later tokens have more context.

## Next steps
- Repeat lag measured in lines, and split by whether the repeat is line-initial (anaphora) or not.
- Matched-position control, sampling first mentions from the same positions as the repeats.
- Test whether the poet-level refrain users show a flatter lag curve.
