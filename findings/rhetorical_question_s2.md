# Rhetorical Questions and S₂: Apostrophic Address as the Real Signal

**Date:** 2026-12-16  
**Experiment:** `experiments/rhetorical_question_s2.py`  
**Results:** `results/rhetorical_question_s2.json`  
**Corpus:** 510 poems, 68,510 artifact-free tokens (English only)

---

## Question

Do interrogative sentences in poetry generate higher S₂ than declarative ones? Do question-opening words ("What," "Who," "Why") function as poetic deviations? And what happens to S₂ in the moments just before and after a question mark?

---

## Method

For each English-language poem, tokens were classified into **question sentences** (sentences ending in `?`) vs. **declarative sentences** (all others). We also tracked:
- Tokens immediately preceding and following `?` (gradient analysis)
- Question-opening words (What/Who/How/Why/Which/Where/When + modal inversions)
- **Apostrophic markers**: "O", "Oh", "Ah", "Alas", "Hark", "Lo", "Behold"
- Per-poet and per-era S₂ lift in question contexts

---

## Key Finding: Apostrophe, Not Interrogation, Is the Signal

**Global comparison:**

| Sentence type | n tokens | Mean S₂ | Std S₂ |
|---|---|---|---|
| Question | 5,037 | **−0.441** | 3.54 |
| Declarative | 63,473 | **−0.436** | 3.64 |
| **S₂ lift in questions** | — | **−0.005** | — |

The sentence-level finding is null: **questions don't elevate S₂ in aggregate.** This is itself informative — the interrogative *form* is not what creates surprise.

But the sub-structure tells a different story:

| Token class | n | Mean S₂ | vs. baseline |
|---|---|---|---|
| Apostrophic ("O", "Ah", "Alas"…) | 175 | **+0.996** | **+1.44 above declarative** |
| Question-opener words (What/Who/Why…) | 146 | **−1.425** | −0.99 below declarative |
| Non-opener sentence starts | 1,089 | **−1.322** | — |

**Apostrophic markers are the real anomaly.** The classic poetic apostrophe — *"O Death, where is thy sting?"* / *"Ah, Sunflower!"* — produces S₂ well above baseline (+0.996 mean), because:
1. GPT-2 is trained predominantly on prose, where "O" and "Alas" are essentially archaic
2. These tokens mark a rhetorical key-change that GPT-2's transitional model cannot anticipate
3. They often precede the most striking vocabulary in a poem

**Question-opener words** are actually *below* average S₂ (−1.43), because GPT-2 correctly predicts common question starters after sentence boundaries.

---

## Pre- and Post-Question-Mark Gradient

| Position | Mean S₂ | n |
|---|---|---|
| −5 (5 tokens before ?) | −0.338 | 271 |
| −4 | −0.486 | 281 |
| −3 | −0.296 | 290 |
| −2 | −0.420 | 294 |
| **−1 (immediately before ?)** | **−0.143** | 295 |
| **+1 (immediately after ?)** | **−1.697** | 244 |
| +2 | +0.136 | 160 |
| +3 | −0.737 | 278 |
| +4 | −0.576 | 278 |
| +5 | −0.416 | 273 |

Two patterns emerge:

1. **The question climax**: The token immediately before `?` is modestly elevated (−0.14) relative to the tokens further in the sentence (−0.34 to −0.49). This suggests a slight peak at the question's resolution — the specific word that closes the question.

2. **The post-'?' valley**: The token immediately following `?` has a dramatic mean S₂ of −1.70 — the deepest valley in the entire gradient. After questions, poems tend to drop into highly predictable continuations ("And," "The," "But," personal pronouns, article phrases). The question exhausts its information budget and relaxes.

---

## Highest-S₂ Question Climaxes

Tokens immediately before `?` with the highest S₂:

| Token | S₂ | Context | Poet |
|---|---|---|---|
| `Sicily` | +13.0 | "Dost thou remember Sicily?" | Oscar Wilde |
| `air` | +11.0 | "—with earth? air?" | Agha Shahid Ali |
| `envy` | +10.9 | "the state he should envy?" | Ben Jonson |
| `thee` | +10.3 | "Lamb, who made thee?" | William Blake |
| `division` | +10.1 | "but autumn wrought division?" | Thomas Hardy |
| `paint` | +9.9 | "Is, does he paint?" | Robert Browning |
| `suit` | +9.2 | "I be still in suit?" | George Herbert |
| `denied` | +8.8 | "labour, light denied?" | John Milton |
| `symmetry` | +7.2 | "Could frame thy fearful symmetry?" | William Blake |

These are definitionally **the riskiest bets in a question** — tokens where GPT-2 was most wrong about how the question resolved. "Fearful symmetry" (Blake), "labour, light denied" (Milton), "Sicily" (Wilde) are all canonical examples of surprising question-closures — the word that makes the question unforgettable.

---

## Era-Level S₂ Lift in Questions

| Era | Q-ratio | Q mean S₂ | D mean S₂ | Lift |
|---|---|---|---|---|
| postcolonial | 7.7% | +0.377 | −0.556 | **+0.933** |
| beat | 2.1% | +0.961 | +0.030 | **+0.931** |
| new_york_school | 2.8% | +0.143 | −0.606 | **+0.750** |
| early_modern | 6.3% | +0.295 | −0.395 | **+0.690** |
| mystical | 1.9% | −0.067 | −0.684 | **+0.618** |
| ballad | 18.4% | −0.179 | −0.476 | **+0.297** |
| romantic | — | — | — | — |
| victorian | — | — | — | — |

**Early modern poetry** (Donne, Jonson, Herbert, Marvell) shows strong S₂ lift in questions — consistent with the metaphysical conceit's rhetorical strategy of "arguing" through unexpected questions. **Beat poetry** shows the highest raw S₂ in questions, while **ballads** show the highest question frequency (18.4% of tokens in question sentences).

---

## Poet-Level S₂ Lift in Questions (poets with ≥20 tokens in questions)

| Poet | Q-ratio | Q mean S₂ | D mean S₂ | S₂ lift |
|---|---|---|---|---|
| Kenneth Koch | 9.4% | +2.33 | −0.35 | **+2.68** |
| Edwin Arlington Robinson | 11.0% | +0.80 | −0.35 | **+1.15** |
| Agha Shahid Ali | 23.5% | +0.60 | −0.44 | **+1.04** |
| Wilfred Owen | 4.8% | +0.46 | −0.46 | **+0.92** |
| Gregory Corso | 10.9% | +0.47 | −0.32 | **+0.79** |
| Robert Frost | 9.2% | +0.19 | −0.56 | **+0.75** |
| Ben Jonson | 16.8% | +0.30 | −0.36 | **+0.66** |

**Kenneth Koch** shows an extraordinary 2.68 S₂ lift in questions — consistent with his New York School style of deploying surreal questions as rhetorical engine. **Agha Shahid Ali** uses questions at the highest rate (23.5%) among major poets while still generating high lift, suggesting disciplined use. **Robert Frost** (9.2% question ratio, +0.75 lift) confirms the importance of his rhetorical-question strategy ("What was that whiteness?", "Whose woods these are I think I know" — though that's not a question, the interrogative mode runs deep).

---

## Interpretation

Three distinct mechanisms produce high S₂ in interrogative contexts:

1. **Apostrophe** ("O", "Ah", "Alas"): archaic register markers that GPT-2 cannot predict, mean S₂ = +1.0. These are essentially a register key-change signal.

2. **Unexpected question resolution**: the final token before `?` is modestly more surprising than the rest of the question — the word that *closes* the question carries extra risk. The highest of these (Wilde's "Sicily", Blake's "symmetry", Milton's "denied") are all critically celebrated moments.

3. **Post-question relaxation**: After `?`, poems drop into highly predictable tokens (mean S₂ = −1.7). This "question exhaust" pattern matches the general "entropy collapse after spike" finding from `entropy_after_surprise.md` — but is unusually sharp, suggesting that questions exhaust more information budget than any other spike type.

---

## Suggested Next Steps

- **Apostrophe taxonomy**: Build a full catalog of apostrophic address in the corpus — who/what is addressed, and how does S₂ at the addressed entity compare to the opener? ("O Death" → is "Death" more surprising than "O"?)
- **Rhetorical vs. genuine questions**: Compare poems where the question is answered (volta) vs. unanswered (Keats' "Beauty is truth" resolution) — does the resolution itself lower subsequent S₂?
- **Question frequency as genre marker**: Ballads (18.4%) and metaphysical poetry use questions structurally. Can Q-ratio be used as a genre discriminator alongside Q2/Q1 ratio?
- **Cross-era apostrophe decay**: Does apostrophic poetry (high apostrophic-S₂) decline after modernism, tracking the decline of the "O" construction?
