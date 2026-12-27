# Interjections: line-position and BPE-fragment control (2026-12-27)

Script: `experiments/interjection_line_position_control.py`. Follow-up to `interjection_exclamation_s2.md`, which flagged that its premium might come from line-initial position, capitalization or BPE fragments. Corpus: 510 poems, 62,432 tokens kept. Baseline is matched on integer-entropy bin **and** a line-initial flag. Line-initial tokens average S2 -0.01 and mid-line tokens -0.29. Only 7.4% of tokens are line-initial. Interjections must be whole words, so the "ha"/"ay" fragments are dropped. That cuts n from 210 to 100. Bootstrap CIs use 1000 resamples.

| Class | n | S2 | H | Matched | 95% CI |
|---|---|---|---|---|---|
| Interjection, all | 100 | +1.44 | 7.11 | +1.70 | [+1.01, +2.44] |
| Line-initial | 40 | -0.35 | 7.20 | -0.28 | [-1.14, +0.58] |
| **Mid-line** | 60 | +2.63 | 7.05 | **+3.01** | [+2.10, +3.97] |

Per word (matched premium): ah +3.54 (n=12, 5 line-initial), O +1.18 (n=67, 24 line-initial), oh +1.26 (n=16, 11 line-initial). The other words in the list have fewer than 6 whole-word tokens.

## Finding
The earlier interjection premium is almost entirely a **mid-line** effect. A line-initial "O" or "oh" is at baseline (-0.28, CI spans 0). Once the line break has set up a fresh clause, the model treats an apostrophic cry as a normal opening move. The same cry dropped into the middle of a line, "...and, ah, ...", is a +3 bit ambush. The model's entropy is equally high in both positions (about 7.1), so this is not a difference in how uncertain the model is. It is a difference in what the model considers licensed. The line break is where a cry is permitted. Mid-line is where it is a Straussian gap.

This sharpens the earlier "interjections are real ambushes" result. It also fits the line-initial token class generally having the highest baseline S2 of any position.

## Caveats
- Line-initial detection is "previous token ends in newline". Poems that capitalize every line start but are formatted as one stream would be missed.
- The whole-word filter keeps only tokens whose next token does not start with a letter. This is heuristic. "ha", "ay", "lo", "hark" and the other words fell below the n>=6 cutoff, so per-word comparison is limited to O, oh and ah.
- n is small (40 and 60). The CIs are wide, though they clearly separate.
- Mid-line "O" may be a different phenomenon from line-initial "O". Mid-line "O" is often vocative inside a clause ("thee, O Death").

## Next steps
- Rerun with a per-poet control (a few poets use mid-line "O" heavily).
- Test the same line-initial vs mid-line split for other discourse particles ("but", "yet", "and"). Does the line break license them too?
- Do a whole-word merge across the corpus once, so every lexicon experiment can drop the fragment caveat.
