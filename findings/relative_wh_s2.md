# Relative pronouns and wh-words: S2 profile (2026-12-25)

**Question:** Do relative/subordinating wh-words carry a systematic S2 premium, and what happens to the token after them? (Experiment: `experiments/relative_wh_s2.py`, data: `results/relative_wh_s2.json`.)

Method: tokens with a leading space, p_newline < 0.9; premium = S2 minus mean S2 of tokens in the same integer-entropy bin ("matched"). Baseline S2 = -0.42 bits (N = 69,418). Bootstrap 95% CI on the next-token matched premium.

| wh-word | n | raw S2 | mean H | matched premium | next-token matched [95% CI] |
|---|---|---|---|---|---|
| who | 107 | -0.39 | 4.98 | -0.09 | -0.35 [-0.89, 0.24] |
| whose | 26 | +2.45 | 7.15 | **+2.98** | -0.46 [-1.49, 0.55] |
| which | 64 | +0.19 | 6.57 | +0.68 | -0.22 [-1.09, 0.64] |
| that | 338 | -0.76 | 6.01 | -0.28 | **+0.61 [0.22, 1.05]** (20/32 poets > 0) |
| where | 87 | +0.55 | 6.80 | +1.07 | -0.01 [-0.90, 1.05] |
| when | 69 | +0.15 | 6.36 | +0.66 | +0.03 [-0.97, 1.17] |
| what | 118 | -0.40 | 6.26 | +0.08 | -0.16 [-0.83, 0.54] |
| while | 21 | +1.19 | 6.93 | +1.70 | **-2.33 [-3.15, -1.47]** |

## Findings
1. **Not all relativizers are alike.** `who` and `what` sit at baseline; `whose` is a strong ambush (+2.98 matched): a possessive relative is rarely the model's pick, so using it is an act of syntactic choice (it also appears at high entropy, H = 7.15).
2. **`that` is conformist itself but "lends" surprise to the next token** (+0.61, CI excludes 0, 20/32 poets). This echoes the possessive-clitic result ('s conformist, next token +0.5): function words that open a new clause are cheap, and the content that follows pays the premium.
3. **`while` shows the reverse**: a +1.70 premium on the conjunction, then the continuation is strongly *predictable* (-2.33, CI well below 0). The poet spends the surprise on the frame and then collects it back.
4. `where`/`when`/`which` have mild positive own-token premia (+0.7 to +1.1) but CIs on the continuation include 0.

## Caveats
Small n for whose/while (26/21); per-poet counts are very thin for everything but `that`. Matched premium controls for entropy, not for position in line (clause-initial vs line-initial).

## Next steps
- Split `that` by role (complementizer vs relative vs demonstrative) with a POS tagger and see which one drives the +0.61 next-token premium.
- Test whether `while` continuation conformity is a general "frame-then-collect" pattern for subordinators (although, whereas, since, until).
- Compare line-initial vs mid-line wh-words.
