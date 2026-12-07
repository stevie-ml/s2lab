# Riddle Poetry and S2: Information-Withholding as Poetic Strategy

**Date:** 2026-12-07
**New corpus category:** `riddle_poetry` (8 poems)

## Hypothesis

Riddle poems must describe their subject without naming it. This circumnavigation
forces poets away from expected vocabulary, potentially creating systematically
higher S2 — the 'Straussian gap' is literalized as the gap between GPT-2's most
likely predictions (normal naming) and the riddle's oblique description.

We also predict the **anti-lexicon effect**: at high-S2 moments, GPT-2's top
predictions should cluster around or near the riddle's answer (the suppressed word).

## Riddle Poems Added

New era: `riddle_poetry` (8 poems):
- Exeter Book Riddle 7 — The Swan (Old English, ~975 CE, modern trans.)
- Exeter Book Riddle 29 — The Moon and Sun
- Exeter Book Riddle 33 — Iceberg
- Exeter Book Riddle 47 — The Bookworm
- Exeter Book Riddle 60 — Reed/Pen
- Catherine Fanshawe — "A Riddle (The Shadow)" (1823)
- Christina Rossetti — "The Riddler" (1872)
- Percy Bysshe Shelley — "Riddle: The Wind" (1820)

## Era Comparison (Mean S₂)

Comparing riddle poems to 8 poems each from comparable eras:

| Era | n | Mean S₂ | Median S₂ | Std S₂ | Pos% | Mean Rank | Mean Surprisal | Mean Entropy |
|-----|---|---------|-----------|--------|------|-----------|---------------|-------------|
| victorian            | 8 | **-0.022** | -0.861 | 3.788 | 41% | 450.8 | 6.765 | 6.788 |
| 19th_century         | 8 | **-0.401** | -1.204 | 3.787 | 39% | 318.8 | 6.012 | 6.413 |
| romantic             | 8 | **-0.480** | -1.259 | 3.774 | 34% | 434.5 | 6.240 | 6.720 |
| riddle_poetry        | 8 | **-0.490** | -1.456 | 3.579 | 36% | 298.8 | 6.043 | 6.534 |
| imagist              | 8 | **-0.507** | -1.186 | 3.768 | 37% | 366.7 | 6.245 | 6.752 |

## Key Finding

Riddle poems ranked **#4** out of 5 eras by mean S₂
(-0.490 vs -0.353 average for comparison eras).

The hypothesis is **not straightforwardly supported**: riddle poems do not
show markedly higher S₂. This may indicate that riddle language, while circumnavigating
the solution-word, finds its own predictable descriptive register.

## Per-Riddle Top Surprise Moments (Anti-Lexicon Test)

For each riddle, what did GPT-2 most confidently expect at the highest-S2 tokens?
If GPT-2 is predicting words semantically related to the answer, it supports the
anti-lexicon hypothesis.

### Exeter Book Riddle 60 (Reed/Pen) (mean S₂ = +0.220)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `Few` | +8.0 | 6.0 | 522 | `I` / `The` |
| `across` | +7.9 | 4.8 | 177 | `of` / `to` / `.` |
| `mouth` | +7.8 | 8.4 | 2671 | `until` / `but` / `and` |
| `'s` | +6.6 | 3.8 | 58 | `,` / `.` / `and` |
| `fast` | +6.4 | 5.5 | 137 | `my` / `to` / `on` |

### Exeter Book Riddle 7 (The Swan) (mean S₂ = -0.048)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `Sometimes` | +11.3 | 1.8 | 144 | `I` / `And` |
| `feathers` | +10.9 | 6.3 | 3457 | `I` / `,` / `the` |
| `folk` | +9.6 | 4.5 | 440 | `the` / `my` / `them` |
| `seas` | +8.9 | 7.9 | 3670 | `needle` / `thread` / `threads` |
| `clear` | +7.6 | 8.2 | 2276 | `-` / `boots` / `hat` |

### A Riddle (The Shadow) (mean S₂ = -0.202)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `ill` | +15.3 | 0.1 | 28 | `as` / `a` / `is` |
| `whispered` | +12.1 | 7.7 | 15215 | `the` / `-` / `a` |
| `faintly` | +8.2 | 6.6 | 897 | `the` / `in` / `his` |
| `as` | +7.9 | 1.9 | 20 | `of` / `,` |
| `when` | +7.8 | 3.3 | 74 | `of` / `,` / `where` |

### Exeter Book Riddle 29 (The Moon and Sun) (mean S₂ = -0.404)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `boldly` | +12.0 | 4.0 | 738 | `,` / `.` |
| `Its` | +9.0 | 3.0 | 131 | `And` / `'` |
| `silence` | +7.5 | 3.5 | 75 | `its` / `the` / `her` |
| `wonder` | +7.2 | 9.1 | 4853 | `lot` / `guy` / `man` |
| `I` | +5.0 | 2.5 | 10 | `One` / `It` |

### Exeter Book Riddle 47 (The Bookworm) (mean S₂ = -0.621)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `words` | +12.4 | 5.8 | 4445 | `a` / `the` / `up` |
| `wonder` | +8.2 | 7.7 | 3368 | `,` / `the` / `it` |
| `curious` | +7.2 | 4.5 | 120 | `was` / `would` / `might` |
| `moth` | +6.6 | 11.7 | 29223 | `.` / `,` |
| `` | +5.9 | 5.6 | 94 | `the` / `that` / `it` |

### Exeter Book Riddle 33 (Iceberg) (mean S₂ = -0.710)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `break` | +12.7 | 5.9 | 5517 | `,` / `and` / `the` |
| `beauty` | +6.0 | 5.8 | 167 | `her` / `me` / `him` |
| `:` | +4.5 | 5.4 | 68 | `,` / `.` / `and` |
| `over` | +3.8 | 7.3 | 158 | `she` / `the` / `her` |
| `bore` | +3.3 | 8.1 | 313 | `was` / `had` / `looked` |

### The Riddler (What am I?) (mean S₂ = -0.942)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `hangs` | +6.0 | 4.2 | 67 | `is` / `will` / `shall` |
| `Half` | +5.5 | 6.7 | 262 | `And` / `You` / `The` |
| `` | +3.8 | 5.8 | 56 | `and` / `but` / `a` |
| `without` | +3.8 | 7.6 | 224 | `of` / `on` / `start` |
| `:` | +3.6 | 3.3 | 7 | `,` / `.` |

### Riddle: The Wind (mean S₂ = -1.073)

| Token | S₂ | H | Rank | GPT-2 Top 3 Predicted |
|-------|----|----|------|----------------------|
| `pav` | +6.9 | 10.3 | 7534 | `sun` / `water` / `sky` |
| `Build` | +6.8 | 6.8 | 576 | `And` / `I` / `The` |
| `with` | +6.7 | 5.2 | 147 | `the` / `I` / `it` |
| `nurs` | +6.2 | 9.9 | 4515 | `daughter` / `mother` / `Lord` |
| `never` | +6.1 | 8.0 | 1178 | `the` / `my` / `me` |

## Spotlight: The Swan's "Seas" (Best Anti-Lexicon Moment)

Riddle 7 (Swan), token `seas` (S2=+8.9, rank 3670):

> *"My garment is silent as I thread the **seas**"*

GPT-2's top-3 predictions at this position: **`needle` / `thread` / `threads`**

This is the purest possible anti-lexicon moment. The model has just seen "as I thread the" and
confidently predicts the standard sewing completion — needle, thread — because "thread" is
overwhelmingly used as a noun in GPT-2's training data. The riddle exploits "thread" as a 
*navigation verb* ("to thread through"), so "seas" is contextually shocking.

The poem's subject (swan/bird) is describing flight over water using a textile metaphor that the
model cannot parse as navigation. GPT-2's failure here is exactly the riddle's success: the
poem has tricked the language model just as it tricks the human reader, using the same mechanism
of semantic ambiguity.

This may be the most elegant demonstration in the corpus of S₂ as measuring not just stylistic
deviation but *rhetorical mechanism* — the high-S₂ token is precisely where the riddle's 
concealment strategy operates.

## Interpretation: The Literalized Straussian Gap

In ordinary poetry, the 'Straussian gap' is the space between conventional language
and the poet's choice. In riddle poetry, this gap becomes the poem's *subject*:
the whole poem is about the suppressed word (the answer). GPT-2's top predictions
at high-S2 moments thus become a computational oracle for what the riddle is "about."

If the anti-lexicon effect holds — if the model's top predictions at surprise moments
cluster around the answer — then S₂ analysis may function as an **unsupervised
riddle-solver**: the suppressed word is literally the most-predicted word that the
poet consistently avoided writing.

## Suggested Next Steps

1. Test anti-lexicon hypothesis more rigorously: for each riddle, do top predictions
   across all high-S2 tokens semantically cluster around the answer?
2. Compare riddle S2 profiles to procedural poetry (also description-without-naming)
3. Examine the Exeter Book riddles' S2 against their solutions to test whether
   "naming the answer" collapses S2 to near zero (the control would be to append
   the solution and see if that token has extremely low S2).
4. Cross-cultural comparison: do Arabic/Persian riddle poems show similar patterns?
