# Possessive 's and clitics: the clitic is conformist, the noun it licenses is not (2026-12-25)

**Question:** Do contraction/possessive clitics ('s, 'd, 't, 'm, 'll, 've, 're) carry different S2 than baseline, and does the token *after* them (e.g. the possessed noun) carry a premium?

**Method:** `experiments/possessive_clitic_s2.py` on corpus_results.json (510 poems, 69,418 artifact-free tokens, baseline S2 = -0.42). "Matched" = S2 minus mean S2 of all tokens in the same integer-entropy bin. Next-token restricted to word-initial tokens. Bootstrap 95% CI (1000 resamples) on next-token matched premium.

| clitic | n | S2 | entropy | matched S2 | next-token n | next S2 | next matched | 95% CI |
|---|---|---|---|---|---|---|---|---|
| 's | 322 | -1.91 | 5.68 | -1.47 | 291 | 0.06 | +0.50 | [0.07, 0.91] |
| 'd | 105 | 0.57 | 4.58 | +0.90 | 82 | 0.91 | +1.40 | [0.49, 2.33] |
| 't | 51 | -0.24 | 1.38 | -0.42 | 48 | 0.07 | +0.55 | [-0.52, 1.71] |
| 'm | 35 | -1.73 | 5.29 | -1.29 | 34 | 0.21 | +0.61 | [-0.66, 2.07] |
| 'll | 26 | -1.45 | 5.66 | -0.98 | 26 | -0.96 | -0.48 | [-1.50, 0.67] |
| 've | 16 | -1.26 | 6.34 | -0.80 | 16 | -0.26 | +0.20 | [-0.89, 1.20] |
| 're | 12 | -1.93 | 6.43 | -1.40 | 12 | 1.12 | +1.64 | [-0.11, 3.26] |

Other: possessed-noun premium after 's is positive in 15/21 poets (>=4 instances each). Poet-level clitic rate vs mean S2: r = -0.19 (56 poets, >=300 tokens) — weak, not significant at this n.

## Finding
1. **The possessive 's itself is among the most conformist tokens in the corpus** (-1.47 matched): it follows a noun in a high-entropy slot (H=5.7) and is almost always predicted — the poet has no freedom there.
2. **The word after 's carries a small but reliable premium** (+0.50, CI excludes 0, 15/21 poets). The clitic "spends" the predictability and the poet's choice moves to the possessed noun — consistent with the frame-licensing pattern seen for -ing adjuncts and -ed preterites.
3. **'d (would/had) is the exception**: positive both on itself (+0.90) and on its continuation (+1.40). Ambiguity between 'would' and 'had' plus verse-register usage seems to make it a genuine choice point. The 'd sample is small (105), so treat as a hypothesis.
4. Negative/other clitics (n't, 'm, 'll, 've, 're) have CIs spanning 0 — underpowered.

## Caveats
GPT-2 tokenizes "'s" as one token regardless of possessive vs "is/has" contraction; this analysis does not separate them. Entropy matching uses integer bins only.

## Next steps
- Separate possessive 's from contracted is/has using the preceding token's POS.
- Test whether 'd premium differs for would vs had (look at following token: past participle vs bare verb).
- Add more dialect/vernacular poems (Dunbar, Burns, Hughes) to power the 't/'ll/'re cells.
