# Reduplication ("X and X", "day by day") and S2 — 2026-12-19

Script: `experiments/reduplication_s2.py` → `results/reduplication_s2.json`.
Pattern: content word X (≥3 letters) + frame word (and/by/to/after/…) + same X, within a line, English non-control poems.
Controls: same frame followed by a different word (n=2253).

## Numbers
| | n | mean S2 | mean surprisal | share S2>2 |
|---|---|---|---|---|
| Echo (2nd X) | 37 | -0.73 | 2.14 | 5.4% |
| Control (frame + different word) | 2253 | -0.43 | 6.24 | 23.6% |
| First X (before frame) | 37 | **+3.13** | – | – |
| All word-initial words (baseline) | 41242 | 0.00 | – | 26.1% |

Echo vs control S2 difference: 95% bootstrap CI [-0.93, +0.41] (null). By frame: "and" echo S2 -1.32 (n=14), "to" -1.29 (n=9), "by" +0.50 (n=10; "one by one", "day by day").
Common: one by one, shut and shut, face to face, again and again, day by day.

## Finding
1. GPT-2 nearly fully absorbs the echo: surprisal drops ~4 bits (2.1 vs 6.2), but entropy drops too, so **S2 does not differ** (CI spans 0). Echo is predictable, not "negative surprise".
2. The cost is paid at the **first X** (+3.1 S2 vs ~0 baseline). Poets spend the surprise on the word they will then repeat; the repetition is the cheap ratification. Only 5% of echoes are ambushes vs 24% of controls.
3. Caveat: n=37, so the first-X result is suggestive; selection effect possible (idiomatic "one by one" is low-entropy).

## Next steps
- Add more reduplicative-heavy poems (Stein, Whitman, ghazals) to raise n.
- Test whether first-X S2 is higher than matched content words in the same frame position ("X and").
- Extend to non-adjacent echoes (ABA with intervening material).
