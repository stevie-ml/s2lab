# Collocation strength (corpus PMI) vs S2 — 2027-01-01

**Question:** Is a word that forms a weak collocation with its predecessor (low in-corpus PMI) more S2-surprising in GPT-2? Script: `experiments/collocation_pmi_s2.py`, data: `results/collocation_pmi_s2.json`.

**Method:** 25,649 adjacent within-line word pairs (alphabetic, space-initial tokens, no line break between). PMI is computed from the poetry corpus itself, leave-one-poem-out (the poem's own counts removed), with 0.5 smoothing. Pairs whose words are unseen elsewhere are dropped.

## Results
| PMI quintile | mean PMI | S2 | surprisal | entropy |
|---|---|---|---|---|
| Q0 (weakest) | 0.76 | -1.08 | 5.83 | 6.91 |
| Q1 | 2.56 | -1.27 | 5.62 | 6.88 |
| Q2 | 3.65 | -0.83 | 6.15 | 6.97 |
| Q3 | 5.17 | -0.20 | 6.52 | 6.72 |
| Q4 (strongest) | 8.46 | **+1.50** | 8.42 | 6.92 |

- Naive Spearman rho(PMI, S2) = **+0.24**, the *opposite* of the naive expectation (strong collocations appear *more* surprising).
- This is a **frequency artifact**. Smoothed PMI is inflated for rare second words, and rare words are surprising. Controlling for second-word unigram frequency, partial rho(PMI, S2) = **+0.014** (null). Partial rho(PMI, surprisal | freq) = **-0.160**, so the expected direction appears once frequency is removed, but weakly.
- Pair never seen elsewhere in the corpus (47% of pairs): S2 +0.70 vs seen pairs -1.33. Frequency-matched (0.5-log bins) premium for unseen pairs = **+1.03 S2**. So corpus-novel pairings are more surprising to GPT-2 even at equal word frequency. This is partly expected, since GPT-2 and the corpus both reflect English collocation.
- Entropy is flat across PMI quintiles (rho 0.002). Collocation strength changes surprisal, not the model's uncertainty.

## Poets and eras
- Fewest novel pairs: Christopher Smart (7%), Hopkins (27%), Tennyson (29%), Harjo (30%), Rossetti (30%). The low Smart figure is probably a corpus-coverage effect (repeated refrains in Jubilate Agno), not a measure of conventionality.
- Most novel pairs: Hardy (58%), the synthetic "Research Composition" (51%), Poe (51%), Carroll (50%), Hebrew Bible (47%).
- Eras by novel-pair rate: war_poetry 62%, plague 59%, found_poetry 59%, early_modern 57%; 18th_century is the lowest at 33%. Novel-pair rate is *not* aligned with mean S2 (found_poetry has 59% novel pairs but the lowest S2, -0.95).

## Interpretation / caveats
1. "Novel pair" in a 73k-token corpus mostly measures corpus size, not poetic novelty. Hardy's and Carroll's high rates likely reflect rich vocabulary.
2. Naive PMI-vs-S2 analyses are invalid without a frequency control. The same trap may sit in earlier findings that use rare-word counts.
3. The frequency-matched unseen-pair premium (+1.03) is the one robust result. It needs validation against an external collocation source (e.g. GPT-2's own bigram probability), which would be circular here.

## Next steps
- Replace corpus PMI with an external bigram table, or with GPT-2 on prose-only control text, to test whether *poetic* novelty (not just corpus sparsity) carries S2.
- Restrict to content-word pairs (adjective-noun) to see whether the effect is driven by function-word collocations.
- Check whether the Smart and Hardy extremes hold after removing refrains.
