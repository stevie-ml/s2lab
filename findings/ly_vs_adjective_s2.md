# -ly adverbs vs adjectives: optionality or adverb-ness? (2026-12-23)

**Question:** Yesterday's finding (`ly_adverb_s2.md`) showed -ly adverbs at +4.1 bits S2. Hypothesis was "optional modifiers are suppressed by default". Adjectives are also optional modifiers, so they are the test.

**Method:** `experiments/ly_vs_adjective_s2.py`. Same filters as the -ly experiment. Adjectives = hand list of ~70 common adjectives + words >=6 letters ending -ous/-ful/-less/-ive/-ic/-ish/-ible/-able (heuristic, no POS tagger available). Entropy-matched differences use context-entropy bins.

| group | n | mean S2 | surprisal | entropy | 95% CI (poet bootstrap) |
|---|---|---|---|---|---|
| -ly adverbs | 147 | +4.12 | 11.15 | 7.04 | [3.56, 4.70] |
| adjectives | 1,418 | +0.73 | 8.92 | 8.18 | [0.48, 0.98] |
| other len>=4 | 19,247 | +0.93 | 8.49 | 7.56 | [0.80, 1.05] |

- Entropy-matched: **-ly minus adjective = +2.35 bits**; -ly minus other = +2.93; **adjective minus other = -0.02** (i.e. none).
- Adjectives sit in higher-entropy slots (8.18 vs 7.56) but are no more surprising than other words once matched. They do have a slight premium at low entropy (3-5 bin: +4.6 vs +2.1) and a deficit at high entropy (9+ bins: -0.7, -1.1).
- Within-poet -ly minus adjective: +2.92, but only 2 poets qualify (>=5 -ly tokens) — weak.

**Finding:** The optionality explanation is not supported. Adjectives, equally optional, have no S2 premium; the -ly premium is specific to adverbs (+2.4 bits over adjectives at matched entropy). More likely GPT-2 has a strong prior against manner adverbs in verse positions (mass concentrated on nouns/punctuation), so a poet's adverb is a low-prior move regardless of slot.

**Caveats:** Heuristic adjective list, no POS tagging; n=147 adverbs, 2 poets in within-poet test. The adjective class includes participial/predicate adjectives mixed in "other".

**Next steps:**
1. Install a POS tagger (spaCy/nltk) to compare adverbs (incl. non-suffix: *still, almost, quite*), adjectives, verbs properly.
2. Inspect GPT-2's top-1 at -ly positions: is the suppressed word a noun/punctuation (adverb "interrupts") or a different adverb?
3. Add more manner-adverb-rich poems (e.g. Romantic/Victorian narrative verse) to grow n.
