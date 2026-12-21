# Verb semantic classes vs S2 (2026-12-21)

**Question:** Do verbs of different semantic classes carry different S2 (surprisal − entropy)?
Script: `experiments/verb_semantic_class_s2.py` → `results/verb_semantic_class_s2.json`.
Method: whole-word, space-initial English tokens in non-control poems (n=37,864; baseline S2 = −0.250); lexicon of ~30-45 inflected forms per class, words assigned to one class only.

| class | n | S2 | surprisal | entropy | next-token S2 | % S2>4 | p vs all |
|---|---|---|---|---|---|---|---|
| destruction (kill, burn, die, bury…) | 147 | **+1.04** | 8.70 | 7.66 | −1.28 | 23.1% | 6e-6 |
| motion (go, fall, rise, drift…) | 487 | +0.25 | 7.61 | 7.36 | −0.12 | 14.4% | 8e-4 |
| creation (make, build, write…) | 180 | +0.18 | 7.49 | 7.31 | −0.60 | 12.8% | .018 |
| cognition | 309 | −0.16 | 6.99 | 7.15 | −0.26 | 11.7% | n.s. |
| speech | 358 | −0.22 | 6.63 | 6.85 | −0.54 | 10.1% | n.s. |
| emotion | 258 | −0.28 | 7.15 | 7.42 | −0.92 | 13.2% | n.s. |
| perception | 328 | −0.52 | 6.73 | 7.25 | −1.10 | 9.1% | n.s. |
| stative (be, have, seem, stand…) | 1818 | **−2.21** | 4.18 | 6.39 | −0.44 | 3.5% | 3e-129 |

## Findings
1. **Stative/copular verbs are the most conformist verbs** (S2 −2.2, stable across all ~23 eras/genres, −1.4 to −2.9). The model is uncertain which verb comes but the poet takes the high-probability one: a grammatical slot, not a choice.
2. **Destruction verbs are the only class with strongly positive S2** (+1.04; nearly 1 in 4 is a >4-bit ambush). Death/burning/burial are where poets deviate from the model's expectation at high confidence-adjusted cost.
3. Motion and creation verbs are mildly positive; mental/perceptual/speech/emotion verbs sit near baseline, so "inner" verbs are about as predictable as the average word.
4. After the verb, S2 is negative in every class (−0.1 to −1.3): the next word is conventional, especially after destruction verbs (−1.28), i.e. the ambush is spent on the verb itself.
5. Motion verbs are era-sensitive: contemporary +1.52, Victorian +0.82, New York School −1.09.

**Hypothesis:** semantic violence/finality, not mental life, is where poets spend their unexpectedness among verbs; copula-dominated lines are structurally "free" of Straussian gap.

## Caveats / next steps
- Lexicons are hand-built and small; destruction forms like "die" are frequent in elegy, so genre confounds are possible. Control by genre and poet.
- Test with a POS tagger + WordNet verb supersenses for full coverage.
- Check whether destruction-verb S2 is driven by the object-slot context (transitive vs intransitive "die").
