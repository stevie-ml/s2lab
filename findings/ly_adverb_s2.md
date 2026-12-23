# -ly adverbs and S2 (2026-12-23)

**Question:** Do manner/degree adverbs (-ly) carry an S2 premium? (Not previously tested; the adverb gap in `findings/`.)

**Method:** `experiments/ly_adverb_s2.py`. English corpus, control era excluded, `p_newline >= 0.9` positions dropped (stanza-break artifact), split-word tokens dropped, alphabetic words len>=4. -ly set = words ending in -ly (len>=5) minus an exclusion list of non-adverbs (belly, early, lonely, lovely, reply, family, ...). Poet-level bootstrap CIs (1000 resamples).

| group | n | mean S2 | surprisal | entropy | 95% CI (poet bootstrap) |
|---|---|---|---|---|---|
| -ly adverbs | 147 | **+4.12** | 11.15 | 7.04 | [3.56, 4.70] |
| other len>=4 words | 20,665 | +0.92 | 8.52 | 7.60 | [0.80, 1.03] |

- Within-poet paired difference (6 poets with >=5 -ly and >=20 other tokens): **+3.73 bits** [3.02, 4.28], 6/6 poets positive.
- Entropy-matched (bins of context entropy, isolates surprisal): weighted difference **+2.91 bits**; per-bin -ly minus other: 0-3: +8.3, 3-5: +2.4, 5-7: +3.6, 7-9: +1.9, 9-11: +2.5. The premium is not simply "adverbs occur in high-entropy slots": it holds in every entropy bin.
- Position in poem (S2 by quartile): 5.34 / 3.73 / 3.42 / 4.06 (opening quartile highest).
- Most frequent: slowly (n=15, +2.71), probably (n=10, +2.86). Per-word n is too small for lexical claims.

**Finding / hypothesis:** -ly adverbs are among the most reliably "unexpected" word classes in the corpus (~+3 bits over matched content words). GPT-2 puts little mass on a manner modifier at a given slot, so poets inserting one are making a low-prior choice. Plausible reading: adverbs are optional modifiers, so the model's distribution rarely favours them (they are "suppressed by default"), and the premium reflects optionality rather than semantic daring.

**Caveats:** Only 147 tokens and 6 qualifying poets in the within-poet test; era breakdown had no era with >=30 -ly tokens. Exclusion list is hand-made. Entropy-matched comparison still pools adjectives, verbs and nouns as the control; a POS-matched control (e.g. other optional modifiers such as adjectives) is the right next test.

**Next steps:**
1. Compare -ly adverbs to adjectives (also optional modifiers) to separate "optionality" from "adverb-ness".
2. Expand the -ly sample using a POS tagger (non-suffix adverbs: *still, almost, quite*) so era and poet splits have power.
3. Check the suppressed top-1 at -ly positions: is it usually a punctuation/verb continuation (i.e., the adverb interrupts)?
