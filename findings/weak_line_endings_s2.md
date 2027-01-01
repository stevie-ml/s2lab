# Weak line endings (function-word line-finals) vs S2 — 2027-01-01

**Question:** Lines that break on an unpunctuated function word ("of", "the", "me"...) — do they carry a different S2 signature from lines that end on a content word? Script: `experiments/weak_line_endings_s2.py`, output `results/weak_line_endings_s2.json`.

## Data (510 poems; only unpunctuated, alphabetic line-final words, n=2130)
| Ending type | n | mean S2 of final word | mean S2 of next-line opener | median p(newline) |
|---|---|---|---|---|
| function word | 307 (14%) | **-1.24** | 7.94 | 0.055 |
| content word | 1823 | **+1.18** | 6.83 | 0.103 |

Difference in final-word S2 (function − content): **-2.42**, bootstrap 95% CI [-2.84, -1.93].

Most frequent weak endings (n, mean S2): me (21, -2.27), we (16, -2.35), the (16, -2.66), you (13, -1.75), I (11, -2.21), be (11, -3.25), of (10, -1.88), is (10, -3.44), and (9, -2.20).

## Reading
- Weak endings are *predictable as words* (negative S2: the model expected them given the line so far) yet the **line break after them is less expected** (p(newline) ~half that of content endings). The poet commits the surprise to the *break itself*, not the word.
- The next-line opener after a weak ending is more surprising (+1.1 S2) — consistent with the earlier U-shaped enjambment finding (`linebreak_predictability_s2.md`): the surprise is displaced across the break.
- The matched control (same function word mid-line vs line-final) is underpowered: only 3 words reach n≥15 at line end; 2 of 3 (we, me) are *lower* S2 at line end, "the" is higher (-2.66 vs -3.43 mid-line, i.e. not clearly different). Mean end−mid = -0.40 over 3 words. **Not conclusive.**

## Caveats
- The content-vs-function gap is largely expected from word class alone (function words have high model probability everywhere; cf. `content_vs_function_word_s2.md`). The new information is the break-probability and opener effects, not the word S2.
- Unpunctuated line-finals are only ~2k of the corpus's line breaks, and the era split has only one era (modernist) clearing the n thresholds, so no era/poet conclusions are drawn. Content "words" include subword fragments.
- Function-word list is hand-made (no POS tagger).

## Next steps
1. Enlarge the set of unpunctuated line endings (add free-verse / modernist poems with heavy enjambment to corpus/poems.py) so the matched mid-line control has power.
2. Regress next-opener S2 on p(newline) with word class as covariate to separate break-surprise from word-class effects.
3. Compare weak-ending rate per poet once n allows (Williams, cummings, Creeley are candidates).
