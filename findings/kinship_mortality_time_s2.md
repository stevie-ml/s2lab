# Kinship, mortality and time vocabulary vs S2 (2026-12-21)

**Question:** Do the "big theme" lexicons of poetry (family, death, time) behave as conformist defaults or as surprising choices?

**Method:** `experiments/kinship_mortality_time_s2.py` → `results/kinship_mortality_time_s2.json`. English non-control poems; alphabetic tokens only; p(newline) ≥ 0.9 slots excluded. Baseline = all remaining word tokens (n=41,242, mean S2 ≈ 0). Bootstrap 95% CIs (1000 resamples). Added a corpus-count-matched control (non-lexicon words with count within ±30% of each lexicon word's count).

| Lexicon | n | mean S2 | surprisal | slot entropy | next-word S2 | Δ vs baseline [95% CI] | Δ vs count-matched [95% CI] |
|---|---|---|---|---|---|---|---|
| kinship (mother, father, child, wife…) | 159 | -1.18 | 6.57 | 7.75 | +1.43 | -1.18 [-1.74, -0.56] | -2.24 [-2.80, -1.61] |
| mortality (death, die, dead, grave…) | 204 | +0.43 | 8.40 | 7.96 | +0.30 | +0.44 [-0.08, +0.95] | -0.75 [-1.28, -0.23] |
| time (time, now, once, still, hours…) | 641 | +0.31 | 7.13 | 6.82 | +0.45 | +0.31 [+0.05, +0.59] | +0.07 [-0.18, +0.34] |

Per word (n≥15): child -2.02, father -1.78, mother -1.67, die -1.38, dead -1.04, time -0.89 … but death +1.10, still +1.29, once +1.35, past +1.46, hours +2.46.

## Findings
1. **Kinship terms are the most conformist theme lexicon tested so far** (-1.18, stronger than light words at -0.52 from the 12-20 run). The model already expects "mother/father/child" in these slots. The effect survives the count-matched control (-2.2), so it is not just frequency. The by-era split is thin (the only era with n≥25 is prose poetry, -2.87), so this may be driven by a few texts — treat as provisional.
2. **Mortality splits by part of speech/form:** verb/adjective forms (die, dead) are conformist (-1.4, -1.0), while the noun "death" is positive (+1.10). Poets reach for the noun in slots where the model didn't expect it; the verb/adjective is the expected elegiac default. Overall mortality is *not* above a count-matched control (-0.75), i.e. it looks surprising versus baseline only because the words are rarer.
3. **Time words are neutral once matched** (+0.07 vs matched). Within the class, deictic/temporal adverbs (now, once, still, past, hours) are positive while the abstract noun "time" is conformist (-0.89).
4. **Next-word effect:** the word after a kinship term has S2 +1.43 — the highest follow-on S2 seen in any lexicon test so far. Pattern: after the predictable family noun, the poet departs (consistent with the earlier "post-cliché departure" finding).
5. Caveat on the matched control: matched words are low-count and the mean S2 of rare words is itself > 0 (+1.1), so the control is conservative; the baseline comparison is the more interpretable one for kinship.

## Next steps
- Check whether the kinship follow-on effect (+1.43) holds against count-matched nouns' next-word S2.
- Split kinship by possessive context ("my mother" vs "the mother") — likely a determiner confound.
- Add more family-heavy poems (elegies to parents, lullabies) to raise per-era n.
