# Line length and the line-final word's S2 (2026-12-27)

Script: `experiments/line_length_final_word.py` (results in `results/line_length_final_word.json`). Corpus: 510 poems, 6,972 lines of 2+ tokens. Baseline is mean S2 within (integer-entropy bin x final-word flag), and premium is S2 minus that baseline. Bootstrap CIs use 1000 resamples. Related earlier notes: `line_length_vs_s2.md`, `line_length_transition.md`.

| Line length (tokens) | Lines | Final-word S2 | Final-word H | Final matched [CI] | Non-final matched |
|---|---|---|---|---|---|
| 2-3 | 264 | +0.49 | 6.73 | **+1.24** [+0.74,+1.74] | +4.34 |
| 4-5 | 664 | -0.53 | 5.76 | +0.30 [+0.04,+0.56] | +1.04 |
| 6-7 | 1384 | -0.72 | 5.21 | +0.06 [-0.10,+0.23] | +0.34 |
| 8-9 | 1754 | -0.80 | 5.09 | +0.01 [-0.12,+0.15] | +0.17 |
| 10-11 | 1458 | -0.93 | 5.01 | -0.07 [-0.22,+0.07] | -0.05 |
| 12-14 | 979 | -1.07 | 4.84 | -0.22 [-0.38,-0.04] | -0.26 |
| 15+ | 466 | -1.44 | 4.37 | **-0.63** [-0.80,-0.44] | -0.65 |

Overall r(line length, final-word S2) = -0.08.

## Finding
The final word of a line is more surprising when the line is short and more conformist when the line is long. The matched premium runs monotonically from +1.24 at 2-3 tokens to -0.63 at 15+ tokens. Final words in lines of 8-9 tokens sit at baseline (+0.01). A short line is a high-stakes slot, because the poet has spent only a few tokens of context and the break lands immediately. A long line lets prose-like syntax run to a predictable closure.

The non-final tokens show the same gradient, and more steeply (+4.34 to -0.65). So the effect is not specific to the line-final slot. Short lines are surprising throughout.

## Caveats
- Confound: very short lines are probably concentrated in poem openings and fragmentary or imagist verse. Line position within the poem is not controlled. Opening tokens have little context and high S2.
- The line-final effect is smaller than the whole-line effect, so most of the gradient may be a line-level effect and not a final-slot effect.
- Tokens, not words, are counted. Rare words that split into several tokens inflate length.

## Next steps
- Exclude the first 2 lines of each poem and rerun.
- Regress premium on line length with poet fixed effects to separate poet style from line length.
- Compare the S2 of the line-final word with the S2 of the first word of the following line, by line length.
