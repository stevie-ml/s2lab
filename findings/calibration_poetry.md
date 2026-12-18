# Calibration of GPT-2 on poetry: the model is ~2x overconfident (2026-12-18)

**Question:** S2 assumes the model's entropy is a fair measure of what "the language expects". If GPT-2 is miscalibrated on verse, some of what we call a poet's "Straussian gap" is model overconfidence. How bad is it, and does it vary by era or poet?

**Method** (`experiments/calibration_poetry.py`, output `results/calibration_poetry.json`): for each token, take GPT-2's top-1 confidence `c` and check whether the poet's actual token was that top-1. Bin by `c` and compare confidence with hit rate (a reliability diagram). Rows where the model's top-1 is whitespace or a newline are excluded (see artifact note). N = 61,620 tokens, 510 poems.

## Results
Overall mean confidence is 0.272 and top-1 hit rate is 0.141. Expected calibration error (ECE) is 0.131.

| top-1 confidence | n | mean conf | actual hit rate |
|---|---|---|---|
| 0.00–0.10 | 16537 | 0.058 | 0.032 |
| 0.10–0.20 | 15554 | 0.146 | 0.079 |
| 0.20–0.30 | 9927 | 0.246 | 0.130 |
| 0.30–0.40 | 6272 | 0.346 | 0.182 |
| 0.40–0.50 | 3714 | 0.445 | 0.236 |
| 0.50–0.60 | 2449 | 0.547 | 0.282 |
| 0.60–0.70 | 1741 | 0.647 | 0.329 |
| 0.70–0.80 | 1379 | 0.749 | 0.368 |
| 0.80–0.90 | 1305 | 0.852 | 0.395 |
| 0.90–0.95 | 823 | 0.926 | 0.446 |
| 0.95–1.00 | 1919 | 0.984 | 0.497 |

**Hit rate is about half of stated confidence in every bin.** Even when GPT-2 says ≥95%, the poet writes its word only half the time. This is a roughly constant ~0.5× scale factor, not a ceiling effect.

Overconfidence gap (confidence − hit rate), selected eras:
- Smallest: old_english 0.088, elegy 0.104, metaphysical 0.107, ekphrastic 0.108, dramatic_monologue 0.111, confessional 0.113
- Middle: modernist 0.129, surrealist 0.150, oulipo 0.154
- Largest: found_poetry 0.189, biblical 0.204, song_lyrics 0.207

Poets (n ≥ 1500 tokens, only four qualified): Tennyson 0.101, Keats 0.108, Browning 0.108, Whitman 0.117.

## Interpretation
1. Absolute S2 values include a baseline of model overconfidence. A positive S2 is not purely authorial. Even at the same confidence, poetry departs from GPT-2's top choice about twice as often as the model expects. Cross-corpus *comparisons* are still fair, because the baseline is shared.
2. The era ordering is informative. The gap is largest for formulaic, repetition-heavy, or prose-trained registers (song lyrics, biblical, found text). There the model's confidence is highest (0.45–0.48) but the poet is still not following it. The gap is smallest for dense syntactic or argumentative verse (metaphysical, elegy, dramatic monologue, Old English). Those are the registers where the model is already least confident, so it has less to be wrong about.
3. The Victorian narrative and dramatic poets (Tennyson, Browning, Keats) are the best-calibrated. Their syntax is the kind of 19th-century text most present in GPT-2's training data.
4. **Artifact found:** before filtering, the 0.95–1.00 bin showed only 30% hits. The cause was newline and space top-1 predictions (3,116 and 618 of the high-confidence cases) that the text does not follow, because the tokens are scored without line-break tokens. These inflate S2 at line starts. This agrees with the earlier line-position findings and is worth re-checking in other experiments. Any analysis using `p_newline` or top-1 gaps should exclude whitespace predictions.

## Caveats
- "Hit" means exact top-1 match, which is harsh for synonyms. A softer metric (top-1 in the poet's top-5, or embedding-neighbour hits) would show less overconfidence.
- GPT-2 small only. Larger models are usually better calibrated, so the 0.5× factor may shrink.
- The poet-level result rests on 4 poets, so it is only suggestive.

## Next steps
- Fit temperature scaling per era, then recompute S2 under calibrated entropy. Test whether era or poet rankings change.
- Re-run key results with whitespace-top-1 positions excluded, to see which line-start findings survive.
- Repeat on GPT-2 medium and large to see whether miscalibration shrinks with scale.
