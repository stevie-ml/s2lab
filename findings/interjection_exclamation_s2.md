# Interjections and exclamation marks (2026-12-27)

Script: `experiments/interjection_exclamation_s2.py`. Corpus: 510 poems, 69,418 tokens, baseline S2 -0.42. "Matched" means S2 minus the mean S2 of tokens in the same integer-entropy bin. CIs are 1000-resample bootstraps.

| Class | n | S2 | H | Matched | 95% CI |
|---|---|---|---|---|---|
| Interjection form (O/oh/ah/lo/...) | 210 | +0.69 | 6.56 | **+1.10** | [+0.64, +1.57] |
| Token after interjection | 210 | -0.54 | 5.04 | -0.21 | [-0.69, +0.27] |
| "!" mark | 288 | -0.26 | 4.83 | +0.14 | [-0.12, +0.41] |
| Token after "!" | 258 | -1.18 | 6.11 | **-0.75** | [-1.18, -0.26] |

Per word (n>=8; matched premium): ah +2.39 (n=20), lo +2.99 (n=15), oh +1.54 (n=20), O +0.85 (n=118), ha -0.90 (n=18), ay -0.80 (n=9).

Poem-level "!" rate vs poem mean S2: r = 0.05 (n=421), so there is no relationship.

## Findings
1. **Interjections are real ambushes.** The model puts them in high-entropy slots (H about 6.6), and they still beat the matched baseline by about 1.1 bits. Apostrophic "O" is the weakest; "ah" and "lo" are the strongest. This is a lexical-surprise effect: the model does not expect an address or cry at a line or clause start.
2. **The cost is paid on the form, not on what follows.** The token after an interjection is at baseline (CI spans 0). The interjection does not set up a surprising continuation.
3. **The "!" mark is unremarkable.** It sits at baseline (+0.14, CI spans 0). Exclamation is predictable once the emotional register is established. This agrees with the apostrophe and punctuation findings.
4. **After "!" the poet is conformist (-0.75).** The next token is easier than its entropy implies, so the poem resets into a predictable register after an exclamatory beat. This looks like the "closure/reset" behaviour in earlier findings.
5. **Poem-level exclamation density tells you nothing about S2** (r = 0.05).

## Caveats
- "ha" and "ay" are probably BPE fragments of longer words (e.g. "ha|rk", "ay|e"), which drags them negative. A whole-word merge is needed before trusting the per-word rows.
- The interjection list is hand-picked. "Hail" and "behold" are ambiguous between interjection and verb.
- Matched baseline pools all token types, so part of the premium may be capitalization or line-initial position.

## Next steps
- Merge BPE fragments into words and rerun per word.
- Control for line-initial position and capitalization (compare "O" mid-line vs line-initial).
- Check whether the post-"!" conformity is concentrated in particular eras or poets.
