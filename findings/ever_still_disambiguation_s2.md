# Disambiguating *ever* and *still*: is the next-token spike a formula effect?
**Date:** 2026-12-26 · **Script:** `experiments/ever_still_disambiguation_s2.py` · **Data:** `results/ever_still_disambiguation_s2.json`

## Question
`degree_intensifier_s2.md` found *ever* is conformist on the form (-0.26) but followed by the most surprising token in the set (+3.05), and *still* pays on the form (+2.06). Is the *ever* spike just the formulaic frames (*for ever, than ever, if ever*), and is *still*'s premium a sense (temporal vs. concessive) artifact?

## Method
Same as the parent: GPT-2 small tokens from `corpus_results.json`, p_newline<0.9, premium = S2 minus mean S2 in the same integer entropy bin, 1000x token bootstrap 95% CI, next token must be a whole alphabetic word. Split by previous word (*ever*) and by next-word class / previous word (*still*).

## Results
| subset | n | form premium [CI] | next-token premium [CI] | poets + |
|---|---|---|---|---|
| *ever* (all) | 34 | -0.28 [-1.31,+0.88] | **+2.94** [+1.56,+4.45] | 17/19 |
| *ever*, prev in for/than/if/as/ever | 10 | **-1.89** [-2.90,-0.93] | +1.32 [-0.68,+3.46] | 4/6 |
| *ever*, other contexts | 24 | +0.39 [-0.93,+1.99] | **+3.61** [+1.96,+5.28] | 15/16 |
| *still* (all) | 42 | +2.06 [+0.99,+3.19] | +0.58 [-0.55,+1.66] | 16/31 |
| *still*, next = function word | 10 | +0.40 [-0.81,+1.71] | **-1.21** [-2.34,-0.08] | 2/8 |
| *still*, next = content word | 32 | **+2.58** [+1.25,+3.87] | +1.14 [-0.24,+2.46] | 16/25 |

(Per-previous-word rows for *ever* had n<8 and are not reported; the continuation list is a flat tail, no repeated formula.)

## Findings
1. **The *ever* next-token spike is not a formula artifact — it is stronger outside the formula.** Formulaic frames (*for ever, than ever, if ever*) are strongly conformist on the form (-1.89) and carry a smaller, non-significant continuation premium (+1.32). In free contexts the form is neutral but the next token is +3.61 (15/16 poets positive). The earlier "*ever* opens a slot" reading was right, but the slot is opened mainly by free-standing *ever* (e.g. *ever thou*, *ever tirelessly*), not by idiom.
2. ***still* splits cleanly.** Before a function word (*still the, still and, still in*) it is a near-neutral form (+0.40) and the next token is *conformist* (-1.21, 2/8 poets +) — plausibly temporal/adverbial *still* in a routine slot. Before a content word the form premium is +2.58 and the continuation is positive (+1.14). The scalar-particle premium therefore lives in the content-word-modifying uses.
3. Together: surprise goes where the poet stakes a claim — on the particle when it is chosen against expectation, on the continuation when the particle merely clears the ground.

## Caveats
Small n (10–34 per cell, 6–25 poets), wide CIs; the function-word cell for *still* is n=10. Next-word class is a hand-built stop list, not a POS tagger, and conditioning on the *next* word partly conditions on the outcome variable's neighbourhood (a function word following is itself low-surprisal by construction), so finding 2's next-token half is partly mechanical; the form premium split is the safer result. GPT-2 small only; token-level not poet-clustered bootstrap.

## Next steps
Use a real POS tagger (spaCy) to split *still*/*so*/*even* by function; poet-clustered bootstrap for these small cells; replicate on GPT-2 medium; test whether other "ground-clearing" adverbs (*now, then, once*) share *ever*'s free-context pattern.
