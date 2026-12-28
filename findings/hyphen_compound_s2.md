# Hyphenated compounds and S2 (2026-12-28)

**Question:** Does the hyphen license surprise? Entropy-matched baseline (integer entropy bin), bootstrap 95% CI. Newline-likely positions excluded. N = 62,432 tokens.

| position | n | mean S2 | mean H | matched premium | 95% CI |
|---|---|---|---|---|---|
| the "-" token | 423 | -2.34 | 6.49 | **-2.04** | [-2.29, -1.79] |
| word-internal token after "-" | 411 | +0.24 | 7.39 | **+0.57** | [+0.23, +0.91] |

**Finding:** The hyphen is a conformist, highly predictable move (the model expects the compound to continue: -2.04 matched), but the word *after* it sits in a high-entropy slot (H 7.4 vs 6.5) and carries a modest positive premium (+0.57). The hyphen works like a deferral: the surprise is not paid at the hyphen but postponed to the second element, i.e. the poet commits to a compound cheaply and then spends the novelty in the completion.

**Caveats:** The "-" token set may include some dash-like uses despite the alphabetic-neighbour filter on the following token; n is small (~400); the CI on the after-hyphen premium is wide. Premium is not split by poet or era.

**Next steps:** Split compounds by type (adjective-noun coinages like Hopkins/Dickinson vs. conventional "well-known"); test whether the first element predicts the second's rank; check poets with high compound density.

Code: `experiments/hyphen_compound_s2.py`, data: `results/hyphen_compound_s2.json`.
