# Inner-life vocabulary and the S2 premium (2026-12-29)

**Question:** Do words naming the interior (soul, heart, dream, mind, memory, sight) carry a surprise premium, or are they the stock-in-trade of conventional poetic diction? S2 is entropy-matched (token S2 minus corpus mean S2 in the same integer-entropy bin); 95% bootstrap CIs. Script: `experiments/inner_life_vocab_s2.py`, data: `results/inner_life_vocab_s2.json`.

| Group | n | matched S2 | 95% CI |
|---|---|---|---|
| soul/spirit | 53 | -1.11 | [-1.98, -0.19] |
| heart/breast | 80 | -1.95 | [-2.57, -1.31] |
| dream/sleep | 85 | +1.04 | [+0.24, +1.94] |
| mind/thought | 106 | +0.31 | [-0.19, +0.87] |
| memory/forget | 72 | +1.30 | [+0.49, +2.25] |
| eye/seeing | 289 | -0.87 | [-1.23, -0.50] |
| all pooled | 685 | -0.37 | [-0.62, -0.10] |

Word level: soul -2.46, heart -2.40, eyes -1.87, see -1.35, mind -1.15 (conformist); spirit +1.69, remembered +4.18, thought +0.91, sleep +0.75 (surprising).

## Finding
The *emblems* of lyric interiority (heart, soul, eyes, see) are conformist: the model expects them, and poets supply them. The *processes* of interiority (dreaming, remembering, thinking) carry a positive premium, with "remembered" the strongest (+4.18). Same pattern as earlier lexicon studies: core nouns are predictable, peripheral/active words surprise. The pooled near-zero (-0.37) hides a split between noun-emblems and mental-activity words.

## Caveats
Small n per word (many <40); "remembered" n=9; lemma groups are hand-picked; "see/look" are function-like verbs.

## Next steps
- Test whether "heart/soul" conformity is driven by cliché phrases (my heart, the soul of).
- Compare mental-activity verbs by tense/person (remembered vs remember).
- Era split: is heart/soul conformity a Romantic-era effect?
