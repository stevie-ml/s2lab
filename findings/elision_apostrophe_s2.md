# Poetic elision & apostrophe orthography vs S2 (2026-12-19)

**Question:** Poets mark words with apostrophes (o'er, 'tis, look'd, lovin'). Does GPT-2 charge a surprise "tax" for the spelling itself, and how does it compare to ordinary contractions? Scripts: `experiments/elision_apostrophe_s2.py`, `experiments/elision_ed_control.py`. Words reassembled from BPE pieces; word S2 = sum of piece S2; positions with p(newline) >= 0.9 excluded (see stanza_break_artifact.md). English, non-control poems.

## Word-level S2 (bits) by form
| Form | n | mean S2 | 95% CI | mean surprisal | BPE pieces |
|---|---|---|---|---|---|
| plain words (baseline) | 44,752 | -0.05 | - | 7.4 | 1.11 |
| standard contractions (I'm, don't, we'll) | 136 | -2.28 | [-2.92, -1.63] | 7.9 | 2.03 |
| possessive / 's (it's, man's) | 282 | -1.12 | [-1.67, -0.48] | 13.8 | 2.17 |
| leading elision ('tis, 'twas) | 27 | +0.92 | [-0.97, 2.79] | 13.4 | 2.56 |
| poetic elision (o'er, e'er, ne'er) | 26 | +2.24 | [0.22, 4.17] | 16.0 | 3.23 |
| plural possessive (winds') | 33 | +2.29 | [0.07, 4.38] | 18.9 | 2.36 |
| dropped-g (lovin') | 9 | +4.70 | [0.98, 8.58] | 17.3 | 2.89 |
| **-'d past participles (look'd, weather'd)** | 73 | **+7.51** | [6.24, 8.67] | 22.0 | 2.37 |

## Control for -'d forms
| | n | mean S2 |
|---|---|---|
| -'d words (look'd) | 69 | +7.10 |
| regular -ed words | 1,046 | +3.36 |
| paired: same stem, -'d vs -ed | 35 | +6.79 vs +3.82 |

Of the -'d cost, ~6.0 bits lands on the first piece and ~1.1 on the remainder: the model is surprised by the *word-initial choice* of a verb stem it did not expect. The apostrophe itself is a smaller cost.

## Findings
1. **Standard contractions are strongly negative S2 (-2.3).** They have the same piece count as elisions but are well predicted given context. Contractions are not "poetic".
2. **Archaic -'d spelling carries a ~3 bit S2 premium over the same stems spelled -ed** (paired, n=35: +6.8 vs +3.8). That is orthographic, not semantic, surprise: it measures GPT-2's training-corpus register (modern prose spells it -ed), not the poet's choice.
3. **Regular -ed words are themselves +3.4 bits above plain words.** Past-tense verbs (especially in narrative poetry) are an unusually high-S2 class. This is worth checking against POS-controlled baselines before attributing S2 to poetics.
4. Implication: era rankings (Romantic/Victorian high S2) are partly inflated by elision spelling, adding to the layout-artifact caveats in the README. Elided forms are rare (~0.5% of words), so the effect on era means is small but their S2 is large (-'d: +7.5 vs baseline -0.05).

## Caveats
- Small n for poetic elision, 'tis and dropped-g; era breakdown only meaningful for -'d (Victorian +8.4, Romantic +6.7, 19th c. +6.3) and contractions.
- Word-level sum of S2 is not comparable per-token across words with different piece counts; the controls partly address this via same-stem pairs, but multi-piece words also pay a rare-word cost (see subword_continuation findings).

## Next steps
- Normalize spellings (look'd -> looked, o'er -> over) and re-run the engine on a de-archaized corpus to measure how much era S2 differences survive.
- POS-matched baseline for -ed words (finding 3).
- Test whether the modern contemporary "lovin'" dialect spellings behave like Victorian elisions (needs more dialect poems).
