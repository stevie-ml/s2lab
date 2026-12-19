# Subword Continuation vs Word-Initial Tokens (2026-12-19)

**Question:** When a poet uses a word GPT-2 must split into several BPE pieces, where does S2 live — in the first piece, or the continuation? (Experiment: `experiments/subword_continuation_s2.py`, data: `results/subword_continuation_s2.json`.)

Corpus: English, non-control poems (alphabetic tokens only). Word-initial = leading space / line start; "first piece" = word-initial piece followed by a no-space alphabetic continuation.

## Results

| Token class | n | mean S2 | mean surprisal | % with S2<0 |
|---|---|---|---|---|
| Single-piece words | 43,029 | **+0.60** | 7.22 | 59.2% |
| First piece of multi-piece words | 4,443 | **+4.22** | 11.76 | 27.2% |
| Continuation pieces | 6,580 | **−0.25** | 4.23 | 72.0% |

- Bootstrap 95% CI, first − single: [+3.19, +4.00]; continuation − single: [−1.16, −0.57].
- Multi-piece words are only 9.4% of words but supply ~42% of the net positive S2 mass (18.7k of ~44.4k units, continuation pieces net −1.6k).
- Poem-level correlation between multi-piece word fraction and poem mean S2 is weak (r = 0.07, poems with ≥40 words): rare-word rate is *not* what makes a poem high-S2 overall.

## Extremes
Highest multi-piece fraction: Queneau (51%), "Edward, Edward" (45%), Dunbar's "Lament for the Makaris" (35%), Goblin Market, Jabberwocky (28%) — i.e. dialect/archaic spelling and coinages. Zero multi-piece words: Ashbery "A Wave", "A Blessing in Disguise", Bernstein, Forché "The Colonel", Limón "Bright Dead Things" — plain-diction poems.

## Era/form notes (n of first pieces in parentheses; thin cells are noisy)
First-piece S2 is highest in black_arts (12.6, n=10), double_dactyl (11.2, 36), clerihew (8.6, 27), objectivist (9.4, 54), beat (6.7, 54), villanelle (7.9, 16); lowest in concrete (0.8, 38), ballad (2.1, 119), nonsense (2.1, 61), mystical (3.1). Comic/light-verse forms put their S2 in coined/rhymed multi-piece words (rhyme-forcing), while ballad/nonsense multi-piece words are *predictable* in context (dialect spellings repeat).

## Finding
1. **The surprise of a rare word is paid once, at its first piece.** Continuation pieces are net *under*-surprising (S2<0 in 72% of cases), as expected once the model has committed to a stem. Any per-token S2 average therefore mixes two regimes; the effective S2 of a rare word is "first-piece S2 + a small negative tail".
2. Per-poem mean S2 is diluted by continuation pieces; analyses of tokenisation-heavy poems (Jabberwocky, Scots ballads) should be run at word level (sum S2 across pieces) to avoid understating them.
3. Rare-word *rate* does not predict poem-level S2 (r≈0.07), supporting the earlier finding that S2 is mostly contextual defiance by common words rather than vocabulary rarity.

## Caveats
Word-boundary heuristic ignores punctuation-attached words (e.g. hyphenated compounds) and capitalised line-initial words without leading space; per-era cells with n<30 should not be over-read.

## Next steps
- Re-run key era/author comparisons with word-level aggregation (sum over pieces) and check which rankings change.
- Test whether coined words (Jabberwocky, Queneau, Cummings) show larger *continuation* S2 (model still uncertain mid-word) than archaic spellings.
- Control for word frequency using a unigram table instead of piece count.
