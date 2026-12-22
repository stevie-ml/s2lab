# Clause position and S2: distance since last punctuation

**Date:** 2026-12-22
**Script:** `experiments/clause_position_s2.py` | **Data:** `results/clause_position_s2.json`

## Question
Does S2 change as a clause unfolds? Each word is indexed by how many words have passed since the last clause delimiter (`, ; : - — . ! ?` or a newline).

## Method
Whole-word, space-initial English tokens in non-control poems (N = 41,308; mean S2 ≈ 0.00). Position 9 pools 9 and above.

## Results
| Words since delimiter | n | mean S2 | surprisal | entropy |
|---|---|---|---|---|
| 1 | 9,982 | +0.13 | 7.53 | 7.40 |
| 2 | 8,674 | -0.18 | 6.97 | 7.15 |
| 3 | 7,130 | -0.04 | 7.00 | 7.04 |
| 4 | 5,465 | +0.06 | 6.89 | 6.83 |
| 5 | 3,911 | +0.11 | 6.95 | 6.84 |
| 6 | 2,653 | -0.04 | 6.67 | 6.72 |
| 7 | 1,595 | +0.08 | 6.89 | 6.81 |
| 8 | 851 | +0.07 | 6.65 | 6.58 |
| 9+ | 1,047 | -0.20 | 6.09 | 6.29 |

Spearman (position, S2) = +0.011 (p = 0.032): practically zero.

First word after each delimiter:
| Delimiter | n | mean S2 |
|---|---|---|
| hyphen | 240 | **+1.10** |
| period | 356 | +0.91 |
| exclamation | 108 | +0.74 |
| em-dash | 149 | +0.55 |
| semicolon | 149 | +0.42 |
| newline | 6,030 | +0.09 |
| colon | 155 | +0.04 |
| comma | 2,271 | **-0.12** |

## Finding
1. S2 is flat across clause position. Surprisal and entropy both fall by about 1.2 bits from first to ninth word, because the context narrows, but they fall together, so their difference stays near zero. The poet's deviation from expectation is not paid up front or saved for the clause end.
2. Clause starts after hard breaks (hyphen, period, exclamation, dash) are the exception, at roughly +0.5 to +1.1. Starts after a comma are slightly negative. This fits the idea that a new sentence opens a wider space where the poet can choose something unexpected, while a comma continues a syntactic frame the model already predicts.
3. Line breaks alone (+0.09) have almost no effect, which agrees with earlier enjambment findings.

## Caveats
Single-tier test with no per-poet control. Hyphen cases (n=240) may be dominated by a few poets (e.g. Dickinson's dashes). The 41k-token baseline here (≈0.00) differs from the 0.496 baseline in `domestic_vs_nature_lexicon_s2.md`, which used a different token filter or corpus snapshot, so absolute S2 values should not be compared across the two.

## Next steps
- Check poet clustering for the hyphen and period effects (per-poet mixed model).
- Test whether the post-period S2 premium holds in prose controls.
