# a/an phonological leakage vs S2
**Date:** 2026-12-22 | **Script:** `experiments/a_an_leakage_s2.py` | **Data:** `results/a_an_leakage_s2.json`

**Question.** "an" commits the writer to a vowel-initial next word. Does that commitment shrink the model's next-token entropy, and do poets' words after "an"/"a"/"the" differ in S2? (English, non-control poems; next word alphabetic and space-prefixed; n=3,542 article→word pairs.)

| article | n | article S2 | article surprisal | next-word entropy | next-word surprisal | next-word S2 (poet-bootstrap 95% CI) | next is vowel-initial |
|---|---|---|---|---|---|---|---|
| a | 792 | -2.76 | 3.83 | 9.49 | 9.62 | +0.14 [-0.15, +0.42] | 0.0% |
| an | 68 | +0.13 | 7.30 | 8.39 | 8.32 | -0.08 [-1.12, +1.14] | 89.7% |
| the | 2682 | -3.45 | 2.72 | 9.57 | 9.35 | -0.21 [-0.40, -0.04] | 9.8% |

Within-poet (4 poets with ≥3 "an" and ≥5 "a"): next-word entropy after "an" is 0.69 bits lower than after "a" (3/4 poets lower); next-word S2 is 0.48 lower (not significant).

"an" before a consonant-initial word (n=7, e.g. h-words): next S2 = **+3.31**, entropy 6.68, surprisal 9.98, the only cell where S2 is clearly elevated.

## Findings
1. **The a/an leak is real but small.** "an" cuts next-word entropy by roughly 1.1 bits vs "a" pooled (8.39 vs 9.49), far less than the vowel/consonant split would allow in principle. GPT-2 uses the article's phonology only weakly; the entropy of the following slot stays near 8-9 bits whatever the article.
2. **Articles are conformist.** "a"/"the" have strongly negative S2 (-2.8/-3.4), because entropy at an article position is high and the article is cheap. "an" is the odd one out (S2 ≈ 0, surprisal 7.3), being rare and so a signal of the poet's intent to use a vowel word.
3. **Poets do not spend surprise right after the article.** Next-word S2 is ≈0 after "a" and slightly negative after "the", so the determiner slot does not carry extra S2 premium.
4. **Mismatches are the only spike.** "an + consonant-initial" is archaic/h-dropped spelling ("an hour", "an historic"); the model, having been told "vowel sound", sees a low-entropy slot violated: S2 +3.3. Small n, so treat as a hypothesis.

## Next steps
- Collect more "an + h-word" cases (add archaic/Victorian poems) to test the mismatch spike properly.
- Same leakage test for "my/mine", "thy/thine" before vowels (archaic phonological alternation).
- Pool across more poets for a within-poet "an" effect; only 4 poets currently qualify.
