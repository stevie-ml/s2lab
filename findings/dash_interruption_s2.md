# Dash interruption: the word after a dash is the biggest post-punctuation surprise (2027-01-02)

Script: `experiments/dash_interruption_s2.py` → `results/dash_interruption_s2.json` (English poems, n=510-corpus subset).

## Question
Does an em-dash act as an "interruption" that resets prediction — i.e., is the word *following* a dash more Straussian than after a comma, semicolon, colon or sentence end?

## Results
| Punctuation | n | S2 of the mark | P(mark) | S2 of next word | next-word entropy |
|---|---|---|---|---|---|
| comma | 3947 | -2.65 | .27 | +3.13 | 5.92 |
| sentence end (.!?) | 2747 | -1.58 | .30 | +4.25 | 5.15 |
| semicolon | 544 | +0.01 | .08 | +6.37 | 4.48 |
| colon | 341 | +0.81 | .12 | +6.39 | 4.57 |
| **dash** | 436 | +0.87 | .12 | **+7.43** | 4.93 |

(Corpus mean S2 per token ≈ +0.43.)

- Next-word S2 after dash minus after comma = **+4.30** (bootstrap 95% CI 3.26–5.37).
- Excluding Emily Dickinson (13 dashes/100 tokens, 12 poems): dash n=288, +7.14 vs comma +3.11 — effect is not a Dickinson artifact.
- Dash rate by era: 19th_century 6.4/100 tokens (Dickinson-driven), haiku 3.5, clerihew/oulipo 1.6; zero in beat, confessional, metaphysical, biblical, limerick.

## Finding
Dash, colon and semicolon form a "low-confidence mark → high-surprise continuation" family: the mark itself is unlikely (p≈.1) and the following word is ~2x more surprising than after a comma, even though the model's entropy there is *lower* (4.5–4.9 vs 5.9). Dash is the top of the family: the model is moderately confident about what follows, and the poet defies it. Commas carry no such payoff — they are conformist glue. Dashes are where poets spend surprise.

## Caveats
- The dash mark and its continuation are counted in separate rows; part of the next-word effect is plain tokenization (dash often precedes a capitalised or rare word).
- Dash counts are small for non-Dickinson authors (n=288 after exclusion); era comparison is underpowered.

## Next steps
- Control for next-word frequency/capitalisation to isolate the structural effect.
- Compare dash vs colon at matched prior entropy.
- Test whether Dickinson's dashes are "predictable as a habit" (P(dash) in her poems vs others) — does the model learn her idiom in-context?
