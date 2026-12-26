# Demonstratives, existential "there", and "it" — S2 on the form and the next token
**Date:** 2026-12-26 · **Script:** `experiments/demonstrative_existential_s2.py` · **Data:** `results/demonstrative_existential_s2.json`

## Question
Deixis words point at something the poem must then supply. Does the premium sit on the pointer or on what it points to? (Fills a gap: no prior finding covers demonstratives, existential/locative *there*, or *it*.)

## Method
GPT-2 small tokens from `corpus_results.json` (artifact-filtered, p_newline<0.9; N=69,418, baseline S2 -0.42). Premium = S2 minus mean S2 at the same integer entropy bin; 95% bootstrap CI. Roles are heuristic: *there*+be = existential, other *there* = locative; *it*+be vs other *it*. Next-token premium computed the same way, with count of poets whose mean next-token premium is positive.

## Results (matched premium; next-token premium)
| form | n | form m [CI] | next-token m [CI] | poets + |
|---|---|---|---|---|
| these | 31 | +1.28 [+0.18,+2.28] | -1.22 [-2.10,-0.16] | 6/21 |
| those | 31 | +1.06 [-0.06,+2.37] | -1.01 [-1.71,-0.26] | 9/21 |
| this | 137 | +0.06 [-0.40,+0.49] | -0.25 [-0.81,+0.34] | 34/73 |
| here | 40 | +1.31 [+0.21,+2.53] | -0.72 [-1.39,-0.03] | 9/26 |
| that | 338 | -0.28 [-0.52,-0.05] | +0.42 [+0.01,+0.88] | 62/120 |
| there (existential) | 38 | +0.01 [-0.57,+0.64] | -0.75 [-1.28,-0.22] | 6/28 |
| there (locative) | 88 | +0.53 [-0.10,+1.15] | +1.16 [+0.35,+2.06] | 29/45 |
| it + be | 49 | -0.60 [-1.30,+0.16] | -2.16 [-2.64,-1.60] | 3/36 |
| it (other) | 256 | -0.81 [-1.06,-0.51] | +1.10 [+0.69,+1.53] | 50/89 |

## Findings
1. **Two opposite deixis profiles.** Plural/proximal pointers (*these, those, here*) carry a positive premium themselves (+1.1 to +1.3) and the token after them is *more* predictable than matched (-0.7 to -1.2): the poet spends surprise on the pointer, and the noun is then constrained. *It* and *that* do the reverse: conformist themselves, premium shifts to the next token (+1.10 and +0.42).
2. **Be-forms after *it*/*there* are the most conformist tokens in the set** (-2.16 for *it*+be, -0.75 for existential *there*+be; only 3/36 and 6/28 poets positive). Expletive/existential frames are formula, not choice — consistent with the earlier be/have auxiliary result.
3. **Locative *there* is the exception**: positive on the following token (+1.16, 29/45 poets) — a place-pointer opens a slot the poet fills unexpectedly.
4. *this* is at baseline in both positions: the singular proximal demonstrative is not a locus of surprise (unlike its plural).

## Caveats
Small n for several rows (CIs wide for those/there-exist/it+be); *that* mixes complementizer, relative and demonstrative uses; role assignment is next-word heuristic; GPT-2 small only; one-pass bootstrap over tokens, not clustered by poet.

## Next steps
- Cluster bootstrap by poet; split *that* by next-token POS.
- Test whether a "pointer-then-constrained-noun" pattern (these/those/here) recurs in the text that follows within the line, i.e. whether plural deixis predicts lower line-final S2.
- Compare with prose control to see if *these/those* premium is poetic or generic.
