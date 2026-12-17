# Suspension Markers and S₂: Em-Dash and Ellipsis as Syntactic Withholding Devices

**Date:** 2026-12-17  
**Experiment:** `experiments/suspension_markers_s2.py`  
**Results:** `results/suspension_markers_s2.json`  
**Corpus:** 510 poems, 7,576 punctuation events (English)  
**Builds on:** `punctuation_vs_s2.md` (Sep 2026, 89 poems) — now with 6× the corpus

---

## Research Question

Do "suspension markers" — em-dashes (—) and ellipses (...) — create measurably higher S₂ in what follows, compared to ordinary punctuation? The hypothesis: these markers signal to the reader (and to GPT-2's prediction model) that something is being withheld, temporarily suspending syntactic closure and broadening the prediction space.

---

## Key Finding 1: Suspension Markers Do Elevate Post-Punctuation S₂

| Punctuation type | n events | Mean post-S₂ |
|---|---|---|
| Exclaim / question (`!`, `?`) | 514 | **+0.311** |
| Em-dash (`—`) | 422 | **+0.308** |
| Colon (`:`) | 340 | **+0.155** |
| Ellipsis (`...`) | 10 | +0.018 |
| Period (`.`) | 1,801 | −0.053 |
| Comma / semicolon (`,`, `;`) | 4,489 | −0.080 |

**Global suspension lift = +0.335**: post-suspension tokens (em-dash + ellipsis) average S₂ that is 0.335 above post-non-suspension tokens. This is a real and consistent effect.

The ranking reveals a hierarchy: **rhetorical completion markers** (!, ?) and **suspension markers** (—) both elevate subsequent S₂, while **separating markers** (,) and **terminal markers** (.) suppress it. The logic: a comma signals "more of the same syntactic structure" (reducing uncertainty), while a dash or exclamation mark signals "something is about to change."

---

## Key Finding 2: Mid-Line vs. Line-Final — The Position Split

The em-dash's effect depends critically on **where in the line it appears**:

| Em-dash position | n events | Mean post-S₂ |
|---|---|---|
| Mid-line (suspension) | 187 | **+0.717** |
| Line-final (enjambment) | 235 | **−0.018** |

Mid-line em-dash: +0.717. Line-final em-dash: −0.018.

**When the em-dash appears mid-line, the suspended word that follows is genuinely surprising.** The dash is holding the syntactic expectation open. When it appears at line-end, the enjambed word that opens the next line is at baseline — the structural pause neutralizes the information pressure.

This suggests two distinct uses of the em-dash:
1. **Information suspension** (mid-line): The dash creates a local syntactic interrupt. What follows must resolve the interrupted structure, creating prediction pressure and elevated S₂.
2. **Structural lineation** (line-final): The dash functions as a visual line-break marker, creating pause without semantic withholding. The next line starts fresh.

---

## Key Finding 3: The Dickinson Paradox

Emily Dickinson is famous for her em-dash. She uses **135 em-dash events** — by far the most of any poet in the corpus. Yet her **suspension lift is essentially zero** (−0.001).

| Measure | Dickinson |
|---|---|
| Total em-dash events | 135 |
| Post-em-dash mean S₂ | +1.015 |
| Baseline mean S₂ | +1.050 |
| Suspension lift | **−0.001** |

Her mid-line em-dashes do produce high S₂ (+2.749), but her line-final em-dashes are below baseline (−0.141). The key: **Dickinson's baseline is already so high (+1.050) that the em-dash cannot add further lift.** She is uniformly surprising throughout. Her em-dash does not signal "I am about to surprise you" — she is always about to surprise you.

This reframes Dickinson's dash. It is not an information-raising device (a signal of withholding) but a **metrical-prosodic marker** that punctuates an already-high-S₂ register. The dash is her commas and periods; it is not creating surprise so much as marking the boundaries of a continuously surprising language.

---

## Key Finding 4: Who Uses Suspension to Maximum Effect?

| Poet | n_susp | Susp. S₂ | Base S₂ | **Lift** |
|---|---|---|---|---|
| Gerard Manley Hopkins | 5 | +6.114 | +0.875 | **+5.239** |
| Thomas Hardy | 5 | +2.982 | +0.076 | **+2.906** |
| Omar Khayyam (FitzGerald trans.) | 6 | +1.497 | +0.146 | **+1.351** |
| Lewis Carroll | 11 | +0.661 | −0.520 | **+1.181** |
| Charles Reznikoff | 5 | +1.284 | +0.406 | **+0.879** |
| John Keats | 16 | +0.213 | −0.345 | **+0.558** |

At the bottom:
| Poet | n_susp | Susp. S₂ | Base S₂ | **Lift** |
|---|---|---|---|---|
| Marianne Moore | 7 | +0.176 | +1.649 | **−1.473** |
| Francis Thompson | 6 | −3.428 | +1.421 | **−4.849** |

**Hopkins gets +5.2 lift from his dashes** — his suspension markers genuinely introduce his most surprising moments. Hardy similarly gets +2.9 lift. These are poets where the em-dash is a *rhetorical escalation marker*.

Marianne Moore and Francis Thompson — both poets with high baseline complexity — see **negative lift**: their suspension markers actually precede more predictable words. For Thompson, the extreme negative (−4.849 on only 6 events) suggests his dashes appear before highly expected phrases.

---

## Key Finding 5: The Semantic Character of What Follows Dashes

| Token after em-dash | Count | Mean post-S₂ |
|---|---|---|
| "kindly" | 3 | **+7.33** |
| "only" | 4 | **+3.35** |
| "for" | 11 | **+1.84** |
| "he" | 10 | +0.81 |
| "and" | 29 | −2.63 |
| "the" | 22 | −2.62 |
| "i" | 17 | −3.09 |
| "a" | 16 | −3.58 |
| "then" | 3 | −4.17 |

The pattern is sharp: **function words after em-dash are highly predicted** (the dash is a syntactic continuation signal) but **specific content words are highly surprising**. "Kindly" (from Dickinson's "Because I could not stop for Death — / He kindly stopped for me") achieves +7.33 — GPT-2 strongly expected something adversarial (the dash feels like a pivot) but got a word of gentle civility.

The em-dash prediction space: GPT-2 expects either a function word (grammatical continuation) or an adversarial/contrastive word (rhetorical turn). When the poet writes something outside both categories — a qualitative adverb, a modal particle — the surprise is maximal.

---

## Key Finding 6: 19th Century Leads in Suspension Usage

| Era | Susp./1k tokens | Susp. S₂ | Lift |
|---|---|---|---|
| 19th_century | **39.7** | +0.742 | **+1.215** |
| haiku | 37.5 | +2.290 | +0.696 |
| double_dactyl | 20.2 | +1.254 | +0.214 |
| persian | 15.7 | +1.497 | +1.351 |
| black_arts | 12.2 | +4.966 | **+5.964** |

**19th century poetry uses suspension markers 39.7 times per 1,000 tokens** — by far the highest rate — and achieves a lift of +1.215. This is the Dickinson/Tennyson/Hardy era, when typographic suspension was a productive rhetorical device.

**Black arts poetry** (with only 3 events) shows the highest lift (+5.964), suggesting that when these poets use a dash, it marks a genuine rhetorical escalation.

**War poetry** shows negative lift (−1.542), suggesting that suspension in war poems precedes more predictable, conventional completions — perhaps the closing off of possibilities rather than their opening.

---

## Synthesis: Two Theories of the Em-Dash

| Theory | Prediction | Evidence |
|---|---|---|
| **Withholding/suspension**: The dash signals "I'm holding something back; resolve your prediction space" | Post-dash S₂ should be elevated, especially for content words | ✓ Mid-line em-dash: +0.717 lift |
| **Metrical/prosodic marker**: The dash marks rhythmic pause, not semantic withholding | Post-dash S₂ should match baseline | ✓ Dickinson: lift = −0.001; line-final dash: −0.018 |

Both theories are right, but for different populations of em-dashes. The **mid-line suspension dash** withholds information; the **line-final dash** (and Dickinson's stylized dash) is a metrical marker. The two functions were historically used together — but they create opposite information effects.

---

## Suggested Next Steps

1. **Dickinson deep-dive**: Classify all 135 Dickinson dashes by their metrical/syntactic function. Are her dashes consistently replacing commas (metrical) or introducing pivots (suspension)?
2. **Suspension chains**: Does a suspension marker create elevated S₂ for the *whole* following clause, or just the first token?
3. **Suspension and volta**: Do suspension markers mark the volta in sonnets? Do they correlate with the topic-change moments identified in `volta_and_s2.md`?
4. **Ellipsis vs. em-dash across genres**: The 10 ellipsis events are too few for strong conclusions. Find prose-poetry or dramatic monologue subsets with more ellipsis use.
