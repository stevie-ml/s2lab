# Genitives: "of" vs "'s" vs other prepositions (2026-12-20)

**Question:** does the genitive construction (X of Y vs X's Y) change how surprising the licensed word Y is, compared with ordinary prepositions?

Script: `experiments/genitive_s2.py` → `results/genitive_s2.json`. English non-control poems (GPT-2 small); pairs crossing a newline or with p_newline ≥ 0.9 skipped; next word must be alphabetic, space-initial. Baseline = in/on/with/from/to/by/for/at/upon/through.

| construction | n | head-token S2 | next-word S2 | next-word entropy | next S2 > 2 |
|---|---|---|---|---|---|
| other prepositions | 2775 | -0.94 | -0.57 | 6.32 | 23.0% |
| "of" | 1018 | -2.22 | -0.48 | 7.34 | 25.0% |
| "'s" | 289 | -2.20 | +0.03 | 8.80 | 26.6% |

Bootstrap contrasts (next-word S2, diff [95% CI]):
- of − other prepositions: +0.08 [-0.20, +0.36] → null
- 's − of: +0.51 [+0.04, +1.02] → excludes 0 (marginally)

## Finding
- "of" opens a noticeably higher-entropy slot than other prepositions (+1.0 bit) but the poet's choices there are *not* any more surprising than the model's own uncertainty: S2 is flat. The extra surprisal is absorbed by extra entropy.
- The Saxon genitive "'s" opens the highest-entropy slot (8.8 bits, the possessed noun is nearly unconstrained) and is the only construction with S2 ≈ 0 or above; it sits +0.5 bits over "of" (CI barely clear of 0). Possessive-'s is a place where poets get slightly more room to be unexpected than the model anticipates.
- Per-era breakdown is noisy (n<110 everywhere; "'s" n≥25 only for Victorian and dramatic monologue, both ≈ +0.26), so no era claims.
- Head-token S2 of "of" and "'s" are both ≈ -2.2: the genitive marker itself is highly predictable.

## Caveats
- Single-token "'s" detection misses curly-apostrophe or split-tokenized variants; n is small.
- Next-word S2 is confounded by word frequency (see frequency_confound_audit.md).

## Next steps
- Split "of" by the head noun's class (partitive "of": cup of / host of vs. abstract "of": beauty of) to see whether partitive slots are the low-S2 ones.
- Compare possessor type after 's (proper name vs common noun).
