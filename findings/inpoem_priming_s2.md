# In-poem priming: do poets follow GPT-2's copy pull? (2026-12-18)

**Question.** When GPT-2's top-1 prediction is a word already used earlier in the same poem (an induction/copy pull), does the poet follow it or break from it? Compared with top-1 words that are new to the poem.

**Method.** `experiments/inpoem_priming_s2.py`, 510 poems. Alphabetic top-1 candidates of length >= 3. "primed" = top-1 seen earlier in the poem; "novel" = not seen. Results in `results/inpoem_priming_s2.json`.

## Overall
| class | n | mean S2 | mean surprisal | follow rate (poet wrote top-1) | mean top-1 conf | mean entropy |
|---|---|---|---|---|---|---|
| primed | 16563 | -0.455 | 6.16 | 0.324 | 0.286 | 6.61 |
| novel | 15503 | -0.129 | 7.11 | 0.211 | 0.212 | 7.24 |

## Matched on top-1 confidence
| conf bin | follow (novel -> primed) | S2 (novel -> primed) |
|---|---|---|
| 0-0.2 | 0.090 -> 0.127 | -0.21 -> -0.45 |
| 0.2-0.4 | 0.284 -> 0.353 | -0.24 -> -0.57 |
| 0.4-0.6 | 0.484 -> 0.546 | 0.07 -> -0.59 |
| 0.6-0.8 | 0.642 -> 0.744 | 0.25 -> -0.42 |
| 0.8-1.0 | 0.849 -> 0.940 | 0.69 -> -0.03 |

## Finding
1. Primed predictions are followed more often than novel ones at every confidence level (+4 to +10 points). The poem's own vocabulary is a real attractor.
2. Primed positions have lower S2 at every confidence level, with the gap widest at high confidence (0.69 vs -0.03 at 0.8-1.0). The model is more reliably right when copying from context, so the "ambush" supply (confident model, wrong) is concentrated in **novel-to-poem** top-1 words.
3. By era, primed S2 is lower than novel S2 in most eras (ballad, imagist, 19th-century, confessional, ekphrastic, postcolonial). Exceptions with higher primed S2: found poetry, procedural, parody, black arts. These are small cells, so treat them as hypotheses.

**Caveat.** Matching is on top-1 confidence only. Primed positions also differ in entropy (6.6 vs 7.2) and probably in word class (repeated function words), which was not controlled. The gap is descriptive, not causal.

## Next steps
- Restrict to content words (POS filter) and rerun.
- Match on entropy as well as confidence.
- Split primed by distance since last occurrence and compare with the forgetting curve.
- Check the found/procedural exceptions with more poems.
