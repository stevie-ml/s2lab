# Destruction-verb S2 premium: control analysis (2026-12-23)

**Question:** The 2026-12-21 verb-class finding said destruction verbs (kill, burn, die, bury…) have S2 +1.04 vs baseline −0.25. Is that real, or a lexical/poet/position artifact?
Script: `experiments/destruction_verb_control.py` → `results/destruction_verb_control.json` (n=37,864 whole words, 147 destruction tokens).

## Results
| cut | n | mean S2 |
|---|---|---|
| all destruction verbs | 147 | +1.04 |
| **die/dies/died/dying** | 66 | **−0.13** (`die` alone −1.38, n=37) |
| **non-"die" destruction verbs** | 81 | **+2.00** |
| followed by another word (transitive / particle) | 77 | **+2.18** |
| followed by punctuation/newline (intransitive, line- or clause-final) | 70 | −0.20 |
| *non-destruction words, for reference*: before punctuation / before word | — | +0.62 / −0.53 |

Per-word (n≥3): buried +4.5, tore +4.9, burns +4.9, torn +2.8, breaks +2.7, broke +2.6, dying +2.6, dies +2.5, broken +2.1, burn +1.8; but die −1.4, killed −0.4, break −0.1, tear 0.0.

Within-poet control (18 poets with ≥3 destruction tokens): mean diff vs poet's own baseline +0.30, bootstrap 95% CI [−0.44, +1.19], 9/18 poets positive. **Not significant.**

## Finding
The "destruction is the one S2-positive verb class" result is **fragile**:
1. It is carried by the physical-violence verbs (bury, tear, burn, break: +2 to +5), not by death-as-event. The most frequent member, `die`, is *conformist* (−1.4): the model expects it.
2. The premium exists only when the verb is followed by an object/particle (+2.18); verb-final destruction words are at baseline (−0.20). For ordinary words the pattern is the reverse (clause-final words are higher), so destruction verbs invert the usual position effect.
3. Within-poet, the effect shrinks to +0.3 and the CI spans zero; with n=147 spread over ~18 poets, poet identity (Browning, Tennyson, Nashe, Hopkins) explains much of it.

**Revised hypothesis:** what is unexpected is *violent physical transitive action* (a verb that opens a slot for an object), not mortality per se. "Die" is the most predictable verb in the poetic register.

## Next steps
- Rebuild with a POS tagger/WordNet supersenses to get n in the thousands and test violence-transitive vs death-intransitive properly.
- Check whether the +2 is surprisal on the verb itself driven by low-frequency inflections (buried, tore, torn) — control for token frequency/BPE split.
- Apply the same transitive/intransitive split to motion and creation verbs.
