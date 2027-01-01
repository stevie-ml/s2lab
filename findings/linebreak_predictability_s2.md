# Line-break predictability and the next line's opening (2027-01-01)

**Question.** GPT-2 assigns each `\n` token a probability (`p_newline`). How predictable are poets' line breaks, and does an unexpected break change the S2 of the word that opens the next line?

**Method.** `experiments/linebreak_predictability_s2.py`. It uses 6,520 line-ending `\n` tokens that follow a real word. Breaks are split by whether the preceding word ends in punctuation (end-stopped) or not (enjambed). Results are in `results/linebreak_predictability_s2.json`.

## Key numbers

| Break type | n | median p(break) | mean S2 of next line's first token | mean S2 of last word before break |
|---|---|---|---|---|
| End-stopped (punctuation) | 4364 | 0.75 | 7.41 | -1.41 |
| Enjambed (no punctuation) | 2156 | 0.10 | 7.04 | +0.80 |

Quartiles of log10 p(break), from least to most expected:

| Quartile | % end-stopped | next-line-opener S2 | last-word S2 |
|---|---|---|---|
| Q0, least expected | 27% | **8.91** | +0.08 |
| Q1 | 51% | 6.27 | -0.19 |
| Q2 | 92% | 5.64 | -1.28 |
| Q3, most expected | 98% | 8.32 | -1.32 |

Breaks by era, ordered by median p(break). The low-p end is the modern and contemporary groups:

| Era | median p(break) | % enjambed |
|---|---|---|
| plague poetry | 0.91 | 15% |
| 18th century | 0.84 | 10% |
| romantic | 0.78 | 18% |
| modernist | 0.25 | 55% |
| found poetry | 0.25 | 45% |
| new_york_school | 0.18 | 64% |

Within enjambed breaks, rho(log p_break, next-line S2) = -0.13. Within end-stopped breaks it is 0.00.

## Findings

1. **Enjambment is measurable as a low-probability break.** The median enjambed break has p = 0.10, against 0.75 for an end-stopped one. Break predictability tracks the historical shift from end-stopped to free-verse lineation. New York School poems have the least predictable breaks (median p = 0.18). Plague and 18th-century poems have the most predictable (0.84–0.91).
2. **The cost is U-shaped, not monotonic.** The S2 of the next line's opener is highest (8.9) after the least expected breaks. It is lowest (5.6) after mid-expected breaks, which are mostly end-stopped lines. It rises again (8.3) after the most expected breaks. The last group is probably stanza-initial capitalised openers after a fully predicted break. So an unexpected break is followed by an unexpected word, and a fully predictable break frees the poet to open with a surprise.
3. **Across all breaks the last word before the break is more surprising when the break is enjambed.** Its S2 is +0.80, against -1.41 for end-stopped lines. That suggests poets place the surprise inside the line rather than at the line end, or the model is holding a syntactic expectation that the break cuts across. This is correlational.

## Caveats

- The `\n` token's own S2 reflects the model's newline probability. Its correlation with log p is almost mechanical, so I don't interpret it.
- Poem formatting in the corpus (stanza breaks, dropped punctuation) affects the end-stopped classification.
- The Q3 upturn is a hypothesis about stanza-initial position. I did not test it directly.

## Next steps

- Separate stanza-break openers from mid-stanza openers and re-test the U-shape.
- Control for the opener word's frequency and capitalisation.
- Check whether an unexpected break primes the next opener semantically, or just raises entropy.
- Per-poet enjambment rate against mean S2.
