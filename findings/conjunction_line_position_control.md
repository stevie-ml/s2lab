# Conjunctions: does the line break license them? (2026-12-27)

Script: `experiments/conjunction_line_position_control.py` (results in `results/conjunction_line_position_control.json`). Follow-up suggested by `interjection_line_position_control.md`. Corpus: 510 poems, 62,432 tokens. Baseline is mean S2 within (integer-entropy bin x line-initial flag), and premium is S2 minus that baseline. Whole-word tokens only. Bootstrap CIs use 1000 resamples. Words with fewer than 15 tokens in a position are omitted.

| Word | Line-initial: n, matched [CI] | Mid-line: n, matched [CI] |
|---|---|---|
| and | 355, **-3.18** [-3.33,-3.03] | 1207, -1.89 [-2.01,-1.74] |
| that | 85, -1.64 [-2.09,-1.19] | 335, -0.45 [-0.68,-0.19] |
| for | 101, -2.20 [-2.86,-1.60] | 301, -0.26 [-0.52,+0.03] |
| but | 57, -1.42 [-1.77,-1.06] | 113, -0.04 [-0.58,+0.55] |
| as | 40, -0.52 | 186, -0.15 |
| if | 24, -0.46 | 63, -0.88 [-1.45,-0.22] |
| than | n/a | 57, -2.34 |
| yet | 15, **+1.24** [+0.50,+2.13] | 42, +0.63 [-0.38,+1.72] |
| though | n/a | 32, +1.19 [+0.22,+2.29] |
| while | n/a | 21, +1.55 [+0.39,+2.69] |
| **All listed** | 818, **-1.90** [-2.06,-1.73] | 2702, **-0.95** [-1.05,-0.85] |

## Finding
The prediction from the interjection result was wrong. The line break does not license conjunctions as ambushes, it makes them more conformist. A line-initial conjunction is about 1 bit more predictable than a mid-line one at the same model entropy (-1.90 vs -0.95). The line-initial "and" is the extreme case: -3.18 matched. That is the polysyndeton/anaphora scaffold, where the model has learned that a line starting with "And" follows a line starting with "And". "for" (-2.20) and "but" (-1.42) behave the same way, and a line-initial "but" is conventional where a mid-line "but" is at baseline (-0.04).

Interjections and conjunctions therefore split the lexicon in two. Interjections are cheap at line start and expensive mid-line. Conjunctions are cheap at line start and neutral mid-line, with the line start as a conformity slot. The line break is a "formula slot" for connective words. It is not a license for surprise.

The only conjunctions with positive premiums are the concessive/temporal subordinators: yet, though, while (+1.2 to +1.6). They are low frequency in poetry, and a concession is a real semantic choice the model cannot predict. The result is consistent with the earlier absolute/hedge and adversative-turn findings.

## Caveats
- "than" is -2.34 because its entropy is low. The "more/-er ... than" comparative frame predicts it.
- "and" is the largest group, so the aggregate is dominated by it. Without "and", the all-conjunction gap shrinks. Not tested here.
- Line-initial detection relies on newline tokens. Poems formatted as one stream would be missed.
- yet/though/while have n of 15-42, so the CIs are wide.
- The entropy-bin baseline does not control for poet. Whitman and the King James style poems are heavy on line-initial "And".

## Next steps
- Rerun excluding "And"-anaphora poems (use `anaphora_scaffold` poem flags) to see if the line-initial penalty survives.
- Per-poet control for line-initial "and".
- Test whether the line-initial conjunction penalty grows with position in the poem (scaffold learning within poem).
