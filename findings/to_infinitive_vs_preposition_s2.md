# "to": infinitive marker vs preposition — conformist form, next-token cost depends on what follows

**Date:** 2026-12-26
**Experiment:** `experiments/to_infinitive_vs_preposition_s2.py` → `results/to_infinitive_vs_preposition_s2.json`
**Corpus:** 510 poems (artifact-filtered, p_newline < 0.9); 700 occurrences of " to" followed by an alphabetic word, 173 poets.
**Method:** S2 premium = observed S2 minus mean S2 of all tokens in the same integer entropy bin. 95% token-bootstrap CIs. "poets+" = poets whose mean next-token premium > 0.

## Results

| Group | n | Form premium (on "to") | Next-token premium | poets+ (next) |
|---|---|---|---|---|
| to (all) | 700 | **-1.35** [-1.50,-1.17] | -0.16 [-0.42,+0.10] | 76/173 |
| to + determiner/pronoun (prepositional) | 192 | -0.96 [-1.33,-0.55] | **-2.29** [-2.67,-1.90] | 10/92 |
| to + listed base verb (infinitival) | 221 | **-1.60** [-1.85,-1.36] | -1.31 [-1.62,-1.01] | 18/90 |
| to + other (nouns, names, other verbs) | 287 | -1.41 [-1.64,-1.18] | **+2.15** [+1.74,+2.57] | 88/113 |
| prev = motion/direction word | 65 | -1.85 | -0.86 | 10/34 |
| prev = desire/aspect word | 71 | -1.90 | -0.55 | 13/37 |
| prev = other | 564 | -1.22 | -0.03 | 69/160 |
| "to be" | 44 | -1.90 | **-3.12** | 1/25 |
| to see/hear/feel/look/touch | 33 | -0.86 | -1.37 | 6/26 |
| to die/sleep/rest/fall/end/cease/burn | 15 | -1.97 | -0.65 [-2.0,+0.8] | 5/14 |

## Findings

1. **"to" is a strongly conformist token (-1.35 matched).** It is as predictable as the auxiliaries and possessive clitics already measured. Poets almost never spend surprise on the marker itself. It is most conformist after motion/desire words ("want to", "down to", "how to", "used to": -1.5 to -2.4), where the frame all but dictates it.
2. **The next token carries the cost, and the pattern splits by what follows.** After the marker, "be" is the most conformist continuation in the set (-3.12, only 1/25 poets positive). Determiner/pronoun objects are also strongly negative (-2.29). The "other" group is strongly positive (+2.15, 88/113 poets).
3. **Caveat, circularity:** the three groups are defined by the next word, which is the very token whose S2 is measured. A word on my closed lists (the, a, be, see...) is by construction a high-frequency, low-surprise continuation. The "other" bucket is "whatever is not on the lists", so a positive premium there is partly guaranteed. The result does not show that poets swerve after "to". It shows that the cost of a "to" phrase lies almost entirely in its content word. The non-circular parts are the form-premium results (1) and the prev-word splits, which depend only on context before "to".
4. **Mortality infinitives (die/sleep/rest/fall/end) are not special.** Their CI includes 0 (n=15), so no support for a "death verbs after to are surprising" reading.

## Suggested next steps
- Redo the next-token split non-circularly: classify by the model's top-1 prediction after "to" (verb vs determiner), then ask whether poets' actual choice matches the predicted class.
- Test whether "to" + noun-place ("to Paris", "to sea") vs "to" + abstract noun differ.
- Compare "to" form premium in prose-like vs lyric poems.
