# Is within-poem rank decay specific to tense framing? (2026-12-24)

Question: follow-up to `preterite_priming_s2.md`. Does the "first occurrence is costly, later ones cheap" decay hold for -ing adjuncts and -ly adverbs, and for a control suffix class with no frame-licensing role?

Method: `experiments/decay_ing_ly_s2.py`, `experiments/decay_control_s2.py`. Same filters as the preterite study (English, non-control, p_newline<0.9, len>=5, no mid-word split, aux-preceded forms excluded for -ed/-ing). Each word is ranked by order of occurrence within its class in its poem.

| k-th in poem | -ed (n) S2 | -ing (n) S2 | -ly (n) S2 | control -ous/-ness/-tion/-ful (n) S2 |
|---|---|---|---|---|
| 1st | 250: +4.12 | 241: +4.72 | 113: +4.40 | 138: +3.34 |
| 2nd | 128: +3.79 | 141: +3.47 | 27: +2.64 | 48: +2.64 |
| 3rd | 66: +2.72 | 82: +3.20 | 8: +2.50 | 21: -0.24 |
| 4th-5th | 68: +2.16 | 57: +2.84 | 4: +5.82 | 10: +0.08 |
| 6th+ | 50: +1.99 | 29: +0.99 | 2: +2.01 | 13: -1.52 |

Within-poem slope per log-rank (poem-demeaned, poems with >=4 occurrences):

| class | poems | slope | 95% CI (poem bootstrap) | later minus first | poems decaying |
|---|---|---|---|---|---|
| -ed | 41 | -0.73 | -1.53..+0.13 | -1.44 | 24/41 |
| -ing | 40 | -1.55 | -2.72..-0.58 | -2.89 | 28/40 |
| -ly | 3 | +0.11 | n/a (too few) | +0.02 | 1/3 |
| control | 6 | -1.61 | not computed (too few poems) | n/a | n/a |

## Finding
The decay is general, not specific to tense. -ing shows a steeper and, unlike -ed, statistically clear slope (CI excludes 0): +4.7 on the first to +1.0 by the 6th+. The -ed slope CI as bootstrapped over poems includes 0, so the preterite result from the previous run is weaker than its poet-clustered table suggested. The control suffix class also drops from +3.3 to below 0, though from only 6 poems with >=4 items. So the "frame-licensing" reading of the preterite decay is not supported as tense-specific: the simplest explanation is that the first rare-ish morphological form in a poem is the surprising one and the model adapts to any recurring form in context (in-context repetition/priming), with a premium that a poem then pays only once.

-ly is too sparse in this corpus (3 poems with >=4) to say anything about decay beyond the 1st-vs-2nd drop (+4.4 to +2.6).

Caveats: the first occurrence also tends to come earlier in the poem, where the model has less context; the earlier study found corr(position, S2) near 0 for preterites, but that was not re-checked for the other classes. The control class is tiny. Bins beyond 3rd are small.

## Next steps
- Build a larger control: rank decay for all lexical items by word-class frequency stratum, to estimate the generic repeat-in-context decay and subtract it from each class.
- Test whether the first-occurrence premium persists after matching on exact word identity (a repeated exact word is trivially cheap; the question is novel forms).
- Replace suffix heuristics with a POS tagger.
