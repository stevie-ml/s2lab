# Comparatives & Superlatives vs S2 (2026-12-18)

**Question (syntactic position / degree morphology):** Do degree markers carry distinctive S2, and do they change what follows?

**Method:** `experiments/comparative_superlative_s2.py`. 510 poems; subword tokens merged to whole words (word S2 = sum of token S2). Classes by whitelist (no POS tagger: the NLTK data download failed in this sandbox). Comparison against all other words (n=42,015).

| class | n | mean S2 | median | z vs other | mean S2 of NEXT word |
|---|---|---|---|---|---|
| other words | 42015 | 0.385 | -1.05 | 0 | 0.399 |
| comparative (-er, better, worse) | 56 | 1.603 | 1.54 | +1.42 | 0.138 |
| superlative (-est, best, worst) | 30 | -0.135 | -0.42 | -0.44 | **2.273** |
| more / less | 86 | **-1.558** | -1.55 | **-2.81** | -0.088 |
| most / least | 12 | 2.073 | 2.19 | +0.91 | 0.198 |

**Findings (tentative; small n):**
1. `more`/`less` are the most predictable degree words: poets treat them as scaffolding (significant, z=-2.8).
2. Morphological comparatives run surprising (+1.6 bits vs +0.39 baseline), though not significantly (z=1.4). The poet commits to a specific adjective instead of the periphrastic `more X`.
3. Superlatives are themselves unremarkable, but the word *after* one carries about 5.7x baseline S2 (2.27 vs 0.40). The superlative sets up a slot (the "best ___", "most ___") that the poet fills unexpectedly, which fits the telegraphed-setup pattern.

**Caveats:** whitelist covers ~50 adjectives, so recall is limited. Superlative n=30 is too small for the next-word effect to be reliable.

**Next steps:** get a proper POS tagger (pip-installable, such as spaCy or flair, since NLTK data is blocked) and re-run with full JJR/JJS/RBR coverage. Test the superlative to next-word effect with bootstrap CIs, and split by "the best X" versus predicative "is best".
