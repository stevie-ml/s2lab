# -ing participles/gerunds: a verb-form S2 premium (2026-12-23)

**Question:** After the -ly adverb result (+4.1 bits) and the null for adjectives, do other open-class "optional" forms — -ing participles/gerunds and -ed forms — carry a premium?

**Method:** `experiments/ing_participle_s2.py` (results in `results/ing_participle_s2.json`). English non-control poems, word-initial tokens of >=5 letters, not line-final, not word fragments. -ing = >=6 letters ending -ing minus a stoplist of non-verbal words (morning, spring, king, ...); -ed = >=5 letters ending -ed; other = remaining >=5-letter words. No POS tagger, so this is a heuristic. Matching uses context-entropy bins; CI is a poet-level bootstrap.

| group | n | mean S2 | surprisal | entropy | 95% CI |
|---|---|---|---|---|---|
| -ing | 595 | +3.61 | 11.52 | 7.91 | [3.17, 4.11] |
| -ed | 739 | +2.94 | 10.60 | 7.66 | [2.53, 3.28] |
| other (>=5 letters) | 10,924 | +1.36 | 9.23 | 7.87 | [1.21, 1.53] |

- Entropy-matched: **-ing minus other = +2.24**, -ed minus other = +1.45, -ing minus -ed = +0.68. The premium is positive in every entropy bin for both forms.
- Within-poet (11 poets with >=10 -ing tokens): -ing minus other = **+2.08**, positive for 9 of 11.
- Per-word means (n>=8) range from "singing" -0.4 to "burning" +4.6 and "turning" +4.5. This is a small sample per word, so the spread should be read cautiously.

**Finding:** Verb-derived -ing and -ed forms carry a robust S2 premium over other content words (+2.2 and +1.5 bits matched), with -ing the larger. It is smaller than the -ly adverb premium (+2.9 matched vs. a broader base). Together with the adjective null, this suggests GPT-2's prior is strongest against non-finite and manner-modifying verb forms in verse slots, not against "optional modifiers" generally. A plausible reading is that the model expects finite verbs, nouns or function words and underweights participial phrases, which are a poetic compression device.

**Caveats:** Suffix heuristic (no POS tagging); "other" includes finite verbs, nouns and adjectives pooled, so this is not a clean verb-vs-verb test; only 11 poets qualify within-poet; the baseline (>=5-letter words) differs from the -ly study's baseline (>=4), so absolute numbers are not directly comparable.

**Next steps:** (1) Compare -ing against finite verbs using a POS tagger (spaCy) in a controlled design. (2) Separate absolute/adjunct participles ("..., burning") from progressive auxiliaries ("was burning"). (3) Test whether the premium is stronger in the poem's first quarter.
