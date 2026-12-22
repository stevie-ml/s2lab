# Clause-start S2 premium: per-poet control (2026-12-22)

**Question.** `clause_position_s2.md` found that the first word after a hard break (hyphen, period, dash) has S2 of about +0.5 to +1.1, while the first word after a comma sits near -0.12. It left open whether a few poets drive this and whether it is a function-word effect. This run is the follow-up. Code: `experiments/clause_start_poet_control.py`. Data: `results/clause_start_poet_control.json`.

**Method.** Same token filter as before (whole-word, space-initial English tokens, non-control poems, N = 41,308). For each poet, I took mean S2 of the first word after a delimiter minus mean S2 of that poet's non-initial words. I averaged these differences across poets, weighted by n, and bootstrapped over poets (2,000 resamples). A poet needs at least 3 delimiter-initial tokens to count. The "content" rows drop a 70-word function-word stoplist from both sides.

## Results (within-poet S2 difference, first word minus other words)
| Delimiter | Words | Poets | n first | Pooled first-word S2 | Within-poet diff | 95% CI | Poets > 0 |
|---|---|---|---|---|---|---|---|
| period/!/? | all | 52 | 431 | +0.94 | **+0.81** | [0.27, 1.26] | 36/52 |
| period/!/? | content | 22 | 128 | +3.68 | **+1.92** | [0.84, 3.11] | 16/22 |
| hyphen | all | 26 | 186 | +1.16 | **+1.12** | [0.68, 1.68] | 21/26 |
| hyphen | content | 18 | 119 | +1.97 | **+0.76** | [0.21, 1.51] | 13/18 |
| em-dash | all | 13 | 119 | +0.55 | +0.68 | [-0.62, 1.80] | 5/13 |
| semicolon | all | 16 | 87 | +0.42 | +0.09 | [-1.02, 1.00] | 6/16 |
| comma | all | 156 | 2188 | -0.12 | -0.15 | [-0.38, 0.11] | 64/156 |
| comma | content | 94 | 942 | +2.27 | **+1.06** | [0.73, 1.45] | 71/94 |
| newline | all | 204 | 5812 | +0.09 | +0.12 | [-0.08, 0.34] | 89/204 |
| newline | content | 173 | 3524 | +1.34 | +0.34 | [0.13, 0.57] | 95/173 |

Hyphen-initial tokens are dominated by Whitman (27), Keats (25), Dickinson (18), Browning (14) and Hopkins (13).

## Finding
1. **The hard-stop premium survives the poet control.** Period and hyphen starts stay at about +0.8 to +1.1 bits within poet, with CIs that exclude 0, and most poets show it (36/52 and 21/26). It is not one poet's habit.
2. **The comma "dip" is a function-word artifact.** Comma-initial words look flat (-0.12) overall, but among content words the first word after a comma is **+1.06** above that poet's other content words (71/94 poets). Commas are followed mostly by "and/but/the", which are cheap. When a content word follows a comma, it is a real choice point.
3. Newlines carry a small content-word premium (+0.34), which is much weaker than punctuation-driven starts. This agrees with the earlier enjambment results.
4. Em-dash and semicolon effects are not distinguishable from zero with these samples.

## Caveats
- Content-word baselines are much lower than function-word ones, so "first minus other" within content words partly reflects the absolute S2 gap between a clause's first and later content words. I did not match on word frequency.
- Hyphen tokens may include some compound-word hyphens rather than clause breaks (tokenizer-level). I did not separate them.
- Content-word poet counts are small for hard stops (22 poets, 128 tokens).

## Next steps
- Match first-word and other-word tokens on unigram frequency, then re-test.
- Split hyphens into dash-like (" -" with spaces) and in-word forms.
- Test the same pattern on a prose control corpus to see whether it is specific to poetry.
