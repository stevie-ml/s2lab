# Degree words, intensifiers and scalar particles — S2 on the form and the next token
**Date:** 2026-12-26 · **Script:** `experiments/degree_intensifier_s2.py` · **Data:** `results/degree_intensifier_s2.json`

## Question
Intensifiers (*so, very, too*), comparatives (*more, most*), distributives (*each, every, all*) and scalar/focus particles (*only, just, even, still*) modulate a following word. Does the poet's surprise sit on the modifier or on the word it modifies? (Prior findings cover focus particles, modals, negation and conjunctions, but not degree/distributive words as a class.)

## Method
GPT-2 small tokens from `corpus_results.json` (artifact-filtered p_newline<0.9; N=69,418; baseline S2 -0.42). Premium = S2 minus mean S2 in the same integer entropy bin; 95% token-level bootstrap CI. Next-token premium uses the following whole-word token; "poets +" counts poets whose mean next-token premium is positive.

## Results (matched premium)
| word / group | n | form m [CI] | next-token m [CI] | poets + |
|---|---|---|---|---|
| only/just/even/still/yet | 167 | **+1.79** [+1.27,+2.30] | +0.42 [-0.27,+1.06] | 37/87 |
| all/every/each | 286 | +0.42 [+0.10,+0.75] | +0.26 [-0.18,+0.75] | 49/104 |
| ever/never/always/forever | 96 | +0.41 [-0.24,+1.12] | **+1.44** [+0.67,+2.21] | 26/47 |
| very/so/too/quite/rather | 152 | +0.44 [-0.09,+0.98] | +0.06 | 32/77 |
| more/most | 76 | -0.06 | -0.02 | 20/45 |
| such/much/many | 86 | +0.38 | -0.66 [-1.41,+0.07] | 19/51 |
| *each* | 47 | **+2.34** [+1.49,+3.18] | **+2.02** [+0.76,+3.46] | 20/31 |
| *even* | 27 | +2.84 [+1.59,+4.25] | +0.04 | 6/15 |
| *just* | 39 | +2.34 [+1.39,+3.31] | +0.68 | 10/29 |
| *still* | 42 | +2.06 [+1.03,+3.26] | +0.58 | 16/31 |
| *too* | 35 | +2.04 [+0.92,+3.21] | -0.34 | 10/23 |
| *every* | 35 | +1.57 [+0.67,+2.42] | +0.45 | 8/21 |
| *ever* | 35 | -0.26 | **+3.05** [+1.71,+4.41] | 17/19 |
| *many* | 30 | +0.62 | -1.60 [-2.50,-0.52] | 4/20 |
| *all* | 204 | -0.21 | -0.17 | 34/88 |
| *so* | 99 | -0.17 | +0.17 | 23/57 |
| *more* | 68 | -0.54 | -0.22 | 17/40 |

## Findings
1. **The premium is word-specific, not class-wide.** The high-frequency degree words *so, more, all* are at or below baseline; the group premium for "all/every/each" (+0.42) hides *all* (-0.21) next to *each* (+2.34) and *every* (+1.57). Averaging by part of speech would miss this.
2. **Scalar particles pay on the form.** *even* (+2.84), *just* (+2.34), *still* (+2.06), *too* (+2.04) are chosen where the model expected something else, but the next token is not extra surprising: the poet spends the surprise on the stance marker itself.
3. ***ever* is the mirror image**: conformist on the form (-0.26), then the most surprising continuation in the set (+3.05, 17/19 poets positive). *Ever* is a formulaic hinge (*for ever, than ever, if ever*) that opens a slot. This echoes the *it/that* "premium shifts to the next token" pattern.
4. ***each* is positive on both sides** (+2.34 / +2.02): distributive individuation is unusual in verse and so is what it individuates.
5. ***many* constrains what follows** (-1.60, only 4/20 poets positive): quantity words before plural nouns lock the continuation, like plural demonstratives.

## Caveats
Per-word n is small (25-100), CIs wide; many rows are single-word. Token-level (not poet-clustered) bootstrap. *still/yet/even/just* have multiple senses (temporal, concessive, focus) and *so/too* mix degree and conjunctive uses; no POS disambiguation. GPT-2 small only; corpus mix of eras.

## Next steps
Disambiguate *still* (temporal vs concessive) and *so* (degree vs conjunction) by next-word class; test whether *ever*'s next-token spike survives conditioning on preceding *for/than/if*; repeat on GPT-2 medium.
