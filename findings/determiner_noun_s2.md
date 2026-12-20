# Determiners and the word they license (2026-12-20)

**Question:** does the kind of determiner (the / a / possessive / demonstrative / quantifier) change S2 of the determiner itself, or of the word that follows it?

Script: `experiments/determiner_noun_s2.py` → `results/determiner_noun_s2.json`. English, non-control poems (GPT-2 small). Pairs where either token crosses a newline, or the determiner has p_newline ≥ 0.9, are skipped. "Next" = the following alphabetic, space-initial word.

## Results

| class | n | det S2 | next-word S2 | next-word entropy | next S2 > 2 |
|---|---|---|---|---|---|
| definite (the) | 2682 | -3.445 | -0.213 | 9.57 | 24.7% |
| indefinite (a, an) | 860 | -2.529 | +0.118 | 9.40 | 26.2% |
| possessive | 1324 | -1.357 | -0.215 | 8.34 | 25.2% |
| demonstrative | 486 | -0.565 | -0.126 | 8.14 | 24.5% |
| quantifier | 614 | -0.175 | -0.172 | 7.07 | 27.0% |

Bootstrap contrasts on next-word S2 (diff, 95% CI):
- definite − indefinite: −0.331 [−0.611, −0.071] (excludes 0)
- possessive − definite: −0.002 [−0.234, +0.243] (null)
- demonstrative − definite: +0.087 [−0.273, +0.425] (null)

Per-word next S2 (n ≥ 30): many −2.04 (n=30), all −0.64, my −0.44, this −0.32, the −0.21, a +0.14, that +0.14, each +1.59 (n=47).

## Findings
1. **The determiner itself is nearly always "over-predicted" relative to context entropy.** Its S2 is strongly negative and shrinks along the order the > a > possessive > demonstrative > quantifier. This is mostly a property of how peaked the model's distribution is at a determiner slot, not a poetic choice.
2. **The word after a determiner is about 0.3 bits more surprising after an indefinite than after "the".** This is the only contrast whose CI excludes zero. It is small. Reading it as "indefinite introduces new, less-constrained referents" is plausible but is a hypothesis; this experiment does not test it.
3. **Possessive/demonstrative vs definite: no detectable difference.** The share of next-word S2 > 2 sits at 24–27% for every class.
4. **Next-word entropy falls with the specificity of the determiner** (9.6 → 7.1), yet next-word S2 stays about the same. The model is more confident after possessives and quantifiers, and poets pay about the same excess cost anyway.

## Caveats
- Per-era splits (in the JSON) have n of 30–250 per cell and range from −1.8 to +1.3. I ran no multiple-comparison correction, so I draw no era conclusions. ghazal, found_poetry, harlem_renaissance and oulipo cells are the most extreme but are not evidence by themselves.
- Per-word values for "each" and "many" rest on 30–47 tokens.
- Only the definite-vs-indefinite contrast was clearly separated from noise.

## Next steps
- Control for the next word's POS and frequency, to see whether the indefinite effect is lexical (adjective vs noun after "a").
- Permutation test on era × determiner class with FDR correction.
- Repeat with GPT-2 medium to see if the 0.33-bit gap holds.
