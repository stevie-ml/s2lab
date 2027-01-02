# Punctuation Suppression: Running on Where the Model Expects a Pause
**Date:** 2027-01-02  
**Experiment:** `experiments/punct_suppression_s2.py` → `results/punct_suppression_s2.json`  
**Corpus:** English texts in `corpus_results.json`; newline tokens and p(newline) ≥ 0.9 positions excluded (stanza-break artifact filter applied).

## Question
At positions where GPT-2's top-1 prediction is punctuation (`, . ; : - ? —`) but the poet writes a word instead (a "run-on" / clause-extension), how much S2 is generated, and who does it most?

## Key numbers
- 4,818 suppression events = **7.82%** of scored tokens.
- Mean S2 at suppression events **+1.20** vs corpus mean **−0.28** (filtered).
- By expected mark: `:` +3.66 (n=25), `—` +1.91 (34), `.` +1.57 (826), `,` +1.11 (3,477), `-` +0.90 (359).
- Mean top-1 punctuation probability is only 0.20; when the model is confident (p>0.5, n=202) S2 = **+4.40** vs +1.06 for weak expectation (n=4,616). Most of the premium is carried by the confident minority.
- What the poet writes instead: and (340), of (183), in (169), to (129), the (107), on (76), 's (73), with (64) — i.e. mostly function-word clause extension, not exotic diction.
- Poem-level correlation of suppression rate with poem mean S2: r = **0.09** (negligible).

## Rate by era (%, n≥8 poems)
Highest: clerihew 11.7, imagist 10.9, haiku 10.2, early_modern 9.9, elegy 9.7, confessional 9.5, romantic 9.4, victorian 9.2.  
Lowest: found_poetry 2.4, limerick 3.4, biblical 5.1, ghazal 5.7, new_york_school 5.3.
Poets (n≥4 poems): Hopkins 13.9, Pope 12.5, Bashō 11.0, Stein 10.7, Tennyson 10.4, Shelley 10.3 vs Dickinson 5.4, Ashbery 5.5, Carroll 5.6, W.C. Williams 5.1.

## Interpretation
1. Suppressing an expected pause is cheap on average (+1.2) but scales with model confidence: a confidently predicted full stop/colon that the poet overrides is a real Straussian gap (+3.7–4.4), while overriding a weak comma expectation is mostly ordinary syntax variation.
2. Rate is a *style* variable independent of poem-level surprise (r = 0.09): Hopkins and Pope (sprung/heroic-couplet compression) run on most; Dickinson (dash-and-pause poet) and Ashbery (long paratactic sentences that the model expects to keep going) least. The Dickinson/Ashbery low rates are notable because their S2 profiles differ sharply — the measure isolates *punctuation* deviation from lexical deviation.
3. Caveats: era groups with n=8 are noisy; "synthetic" test-case authors sit at both extremes of the author list and should be dropped from any publication-grade ranking; the top-1 alternative list is truncated, so "top is punctuation" is judged only from alternatives[0].

## Next steps
- Control for each poet's own punctuation density (expected-mark rate) to separate "poet omits punctuation" from "model over-expects it".
- Test whether suppression events cluster at enjambed line ends (pair with `weak_line_endings_s2`).
- Re-run the confident-override subset (p>0.5) as a per-poet signature, as n is too small per poet here.
