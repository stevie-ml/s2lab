# Be/have/do forms and the participle they license: auxiliaries are conformist, and they discount the next word (2026-12-25)

**Question:** Do forms of *be/have/do* differ in S2 by role (auxiliary vs copula/main), and what happens to the token after them?

**Method:** `experiments/copula_auxiliary_s2.py` on corpus_results.json (69,418 artifact-free tokens, p_newline<0.9, baseline S2 = -0.42). Role heuristic: form followed by a word-initial alphabetic token ending in -ing/-ed/-en (len>4) => auxiliary; otherwise copula/main. "Matched" = S2 minus mean S2 in the same integer-entropy bin. Bootstrap 95% CI (1000) on next-token premium.

| form / role | n | entropy | S2 | matched S2 | next-token matched | 95% CI |
|---|---|---|---|---|---|---|
| be, aux | 200 | 6.51 | -2.90 | -2.44 | +1.54 | [1.05, 2.01] |
| be, copula | 1116 | 6.29 | -2.68 | -2.22 | -0.05 | [-0.26, 0.17] |
| have, aux | 74 | 6.61 | -1.90 | -1.48 | +1.95 | [1.15, 2.80] |
| have, main | 277 | 5.72 | -1.47 | -1.11 | -0.16 | [-0.56, 0.26] |
| do, main | 123 | 7.15 | +0.11 | +0.63 | +0.10 | [-0.50, 0.76] |
| pooled next | aux 276 / cop 1516 | | | | +1.66 / -0.06 | [1.25, 2.09] / [-0.23, 0.13] |
| **control**: -ing/-ed/-en words after non-be/have | 1592 | | | | **+3.34** | [3.12, 3.57] |

## Finding
1. **be/have are among the most conformist tokens** (-2.2 to -2.4 matched; ~-2.7 raw): high-entropy slots where the model's pick is nearly always right. *do* is the exception (+0.63), plausibly emphatic/archaic "do" in verse, but its CI on the next token spans 0.
2. **The word after an auxiliary has a modest premium (+1.66), but a verbal-shaped word anywhere else has +3.34.** Equal-shape words are about half as surprising when licensed by be/have. This is consistent with the frame-licensing pattern seen earlier for -ing/-ed (the auxiliary "pays" for the participle), and shows that the earlier -ed/-ing premiums are mostly carried by *unlicensed* occurrences (adjectival/free participles, preterites).
3. Copulas leave the next word at baseline (-0.05): the predicate slot after "is" is not a place poets spend surprise.

## Caveats
Role is inferred by looking at the *next* token's shape, which conditions on a surprising-prone word class; the control addresses this partly (same shape, different left context), but a POS tagger would be cleaner. The -en rule catches non-verbs (e.g. "golden", "often" excluded by len/alpha only loosely). Entropy matching uses integer bins.

## Next steps
- Replace the heuristic with a POS tagger; separate progressive (-ing) from passive/perfect (-ed/-en).
- Test whether the aux discount scales with the auxiliary's own entropy (more "paid" => lower premium?).
- Does the "do" premium come from archaic poets (Donne, Shakespeare)?
