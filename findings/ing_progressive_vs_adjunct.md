# -ing forms by syntactic frame: progressive carries no premium (2026-12-24)

**Question:** The -ing participle premium (+3.6 bits, ing_participle_s2.md) — does it hold for progressive verbs ("was burning"), or only for adjunct/modifier uses?

**Method:** `experiments/ing_progressive_vs_adjunct.py` -> `results/ing_progressive_vs_adjunct.json`. Same -ing heuristic as before (>=6 letters, stoplist), split by the preceding token: after be-auxiliary (progressive), after punctuation/line start (adjunct), after determiner/preposition (gerund/prenominal), other. Baseline is other >=5-letter words. No POS tagger.

| frame | n | mean S2 | entropy | 95% CI | entropy-matched vs other |
|---|---|---|---|---|---|
| progressive (after am/is/are/was/were/be/been) | 78 | +1.29 | 8.29 | [0.55, 2.19] | **+0.07** |
| adjunct (after punctuation / line start) | 63 | +4.67 | 8.00 | [3.39, 5.79] | **+2.91** |
| after determiner/preposition | 166 | +3.37 | 9.19 | [2.88, 3.86] | +2.59 |
| other -ing | 286 | +4.15 | 7.03 | [3.46, 4.89] | +2.34 |
| other words | 11,562 | +1.45 | 7.83 | [1.29, 1.62] | — |

Within-poet (>=5 tokens): after-det/prep +1.74 (9 of 10 poets positive); progressive and adjunct have too few qualifying poets (3 and 1) to say anything.

**Finding:** The -ing premium does not come from the -ing form itself. Progressive -ing, which the be-auxiliary makes predictable, sits at baseline (+0.07 matched). The premium sits in adjunct, gerund and other uses, where the participle opens a new phrase without an auxiliary to license it. This fits the earlier reading that GPT-2 underweights participial phrases as a poetic compression device, and it refines it: the surprise is about frame licensing, not morphology.

**Caveats:** Small cells (n=63 for adjunct, 78 for progressive). The frame is inferred from the previous token only, so "after det/prep" mixes gerunds with prenominal participles. Within-poet tests are underpowered. Progressive tokens may also differ in entropy (8.3), which the matching only partly handles.

**Next steps:** (1) Use spaCy dependency tags to separate absolute phrases from prenominal modifiers. (2) Test whether the same licensing logic explains the -ly adverb premium (adverb after a verb vs. sentence-initial). (3) Expand the corpus with poems rich in participial absolutes, such as Whitman and Hopkins, to power the within-poet test.
