# Irregular vs regular preterites (2026-12-25)

Question: the -ed preterite carries a +3.45 bit premium (frame licensing?). If the premium comes from committing the poem to a past-tense event, irregular preterites (went, saw, stood) should show it too. Do they?

Method: `experiments/irregular_preterite_s2.py`. Same filters as `ed_participle_s2` (English, non-control era, p_newline<0.9, whole words, len>=4). Irregular class = hand list of ~65 strong/irregular past forms; "after aux" = preceded by be/have/get. Poet-level bootstrap CIs, entropy-bin matching, within-poet paired difference.

| class | n | S2 | surprisal | entropy | 95% CI | entropy-matched diff | within-poet (poets +/total) |
|---|---|---|---|---|---|---|---|
| regular -ed preterite | 562 | +3.45 | 11.07 | 7.62 | 3.04..3.88 | +2.55 | +2.26 (31/32) |
| irregular preterite | 518 | +0.47 | 7.82 | 7.35 | 0.10..0.88 | -0.56 | -0.73 (8/33) |
| irregular after aux | 60 | 0.00 | 7.33 | 7.32 | -0.81..0.85 | -0.93 | too few poets |
| -ed participle after aux | 141 | +1.29 | 9.08 | 7.79 | 0.60..1.93 | - | - |
| other content | 19531 | +0.88 | 8.48 | 7.60 | 0.77..1.00 | - | - |

Per-word (irregular, n>=8): held +2.69, lost +2.51, kept +2.49, felt +2.38; said -1.31, went -1.42, knew -1.19, stood -1.03, came -0.85.

## Finding
The preterite premium does not carry over to irregular past forms. Irregular preterites sit at or just below baseline (+0.47 raw, -0.56 matched, only 8 of 33 poets above baseline), while regular -ed preterites are +2.55 matched in 31 of 32 poets. So the earlier reading, that a bare preterite is surprising because it commits the poem to a narrative frame, is at best incomplete. Tense commitment would apply equally to went/saw/stood. The premium tracks the -ed form. The strongest explanations are lexical: -ed forms are an open class where the poet picks a specific verb (followed, remembered), while irregulars are a closed set of very high-frequency verbs (said, went, came) that the model predicts easily. Even so, the model's entropy is similar across the two classes (7.35 vs 7.62), so the gap comes mostly from surprisal on the chosen word, not from how uncertain the context is.

Caveats: the irregular list is hand-built and its forms are ambiguous (left, read, lay, rose, found, hung can be noun or adjective). Irregular verbs are far more frequent, so token frequency, verb semantics and tokenization are all confounded with regularity. A frequency-matched comparison was not done. A few irregulars (held, lost, kept, felt) do show a premium of about +2.4, so semantics may matter more than morphology.

## Next steps
- Frequency-match: compare regular -ed verbs to irregulars of similar unigram frequency (e.g. using GPT-2 token rank).
- Restrict to regular -ed verbs that are high-frequency (looked, called, turned) to see whether the premium disappears there too (`looked` and `loved` were already negative).
- Check whether the -ed rank decay (preterite_priming) also holds for the irregular class, which would settle whether decay is about the frame or the lexical pool.
