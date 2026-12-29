# Heart/soul/eyes conformity: era and cliché-phrase test (2026-12-29)

**Question:** Follow-up to `inner_life_vocab_s2.md`. Is the conformity of heart/soul/eyes a Romantic-era effect, and is it driven by cliché phrases ("my heart")? Entropy-matched S2 (token S2 minus same-integer-entropy-bin corpus mean), 95% bootstrap CIs, n=219 tokens (heart(s), soul(s), eye(s)/eyes). Script `experiments/heart_soul_era_phrase.py`, data `results/heart_soul_era_phrase.json`.

## Era (eras with n>=8)
| Era | n | matched S2 | 95% CI |
|---|---|---|---|
| romantic | 20 | -3.55 | [-4.27, -2.82] |
| contemporary | 10 | -2.65 | [-3.46, -1.76] |
| new_york_school | 10 | -2.31 | [-3.69, -0.83] |
| metaphysical | 8 | -1.97 | [-3.46, -0.42] |
| early_modern | 12 | -1.75 | [-3.46, +0.45] |
| dramatic_monologue | 18 | -1.63 | [-2.73, -0.45] |
| elegy | 8 | -1.55 | [-4.63, +1.90] |
| victorian | 25 | -1.28 | [-2.61, +0.08] |
| 19th_century | 25 | -0.69 | [-2.35, +0.99] |
| war_poetry | 9 | -0.38 | [-2.21, +1.35] |

All-token baselines per era sit near 0, so these are real deficits, not era artifacts.

## Preceding word
| Context | n | matched S2 | 95% CI |
|---|---|---|---|
| after possessive/determiner (my, thy, his, her, your, our, their, the, a, of) | 115 | -2.65 | [-3.14, -2.21] |
| after anything else | 104 | -0.48 | [-1.17, +0.22] |
| "my ___" | 39 | -3.61 | [-4.15, -2.98] |
| "his ___" | 11 | -2.75 | [-4.00, -1.28] |
| "the ___" | 29 | -1.25 | [-2.12, -0.38] |

## Finding
1. Conformity is strongest in Romantic poems (-3.55) but is **not** exclusive to them: contemporary (-2.65) and New York School (-2.31) are nearly as predictable, so the "heart/soul = stock diction" effect persists across eras. War poetry is the only era near zero (small n, wide CI).
2. The effect is mostly a **phrase** effect: after a possessive the word is -2.65, "my heart/soul/eyes" -3.61, while the same words in other syntactic positions (-0.48, CI spans 0) are not reliably conformist. The model predicts the body/soul noun after "my"; the poet supplies it. Poets are not conformist about the *word*, but about the possessive-noun frame.

## Caveats
Small n per era; era labels are corpus labels, uneven in size; "eye" includes literal use; possessive set is hand-chosen; confounded with line-position (possessive often mid-line).

## Next steps
- Test other possessive-noun frames ("my love", "thy hand", "her hair") to see if the penalty is general to possessive+noun.
- Control for entropy at the possessive's own position, i.e., whether poets "set up" the cliché.
- Add contemporary poems that subvert "my heart" frames.
