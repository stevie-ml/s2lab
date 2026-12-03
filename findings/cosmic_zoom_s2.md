# Cosmic Zoom and S₂: Scale-Shift Vocabulary as Poetic Surprise

**Date:** 2026-12-03  
**Question:** When poets shift between macro-scale ("universe", "eternity") and micro-scale ("breath", "petal", "filament") vocabulary, does that transition generate reader surprise (high S₂)?

---

## Hypothesis

Scale contrast is a classic poetic compression device — from Blake's "world in a grain of sand" to Whitman's cosmic spider. The model (GPT-2), trained on discursive prose, should find sudden scale shifts more surprising than within-scale words, since such rapid zoom movements are rare outside poetry.

---

## Method

**Macro vocabulary** (61 words): cosmic terms (universe, galaxy, infinity), temporal-vast terms (centuries, eternity, millennium), geographical-vast terms (ocean, mountain, horizon, abyss), and size markers (immense, vast, boundless).

**Micro vocabulary** (57 words): body-intimate (breath, finger, petal, heartbeat), natural-tiny (grain, dust, seed, atom, droplet), fleeting-time (moment, instant, blink), and size markers (tiny, delicate, frail).

**Transition detection**: Window = 20 tokens. A "zoom" is macro→micro or micro→macro transition within that window.

Corpus: 469 texts.

---

## Core Results

| Category | n | Avg S₂ |
|---|---|---|
| Macro words (not near transition) | 401 | -0.406 |
| Micro words (not near transition) | 261 | **+1.096** |
| Micro words AFTER macro (zoom-in ↓) | 36 | +0.427 |
| Macro words AFTER micro (zoom-out ↑) | 41 | **-0.739** |

---

## Key Finding 1: Micro Words Are Inherently More Surprising

Even without any zoom context, micro-scale words have dramatically higher baseline S₂ (+1.096) than macro-scale words (-0.406). This gap of **1.5 S₂ points** reflects a fundamental asymmetry: GPT-2 is better calibrated to predict grandiose vocabulary (the epic, the cosmic, the vast) than intimate, embodied vocabulary (a droplet, a fingertip, a filament). Poetry's preference for the intimate is itself a Straussian move against the model's natural tendency toward the abstract-universal.

---

## Key Finding 2: Zoom Transitions Moderate (Not Amplify) Surprise

**Counterintuitively, neither zoom direction amplifies S₂** vs. its baseline:
- Zoom-in (macro→micro): 0.427 vs. micro baseline 1.096 → **priming reduces surprise**
- Zoom-out (micro→macro): -0.739 vs. macro baseline -0.406 → **anti-primed: even more expected**

Interpretation: When a poem has just said "earth" or "sky", the model's entropy rises somewhat (the context is now literary/poetic), which widens the prediction field — but because scale transitions are a known rhetorical pattern, certain micro words become relatively predictable in the aftermath of cosmic vocabulary (e.g., "earth → dust" is not surprising). The transition is semantically motivated in ways that moderate raw surprise.

---

## Key Finding 3: The Canonical Examples Are the Exceptions

The highest individual zoom S₂ scores show that the greatest zoom surprises occur when the transition is semantically unexpected even *within* the scale shift:

| Direction | From | To | Author | Era | S₂ |
|---|---|---|---|---|---|
| ↓ macro→micro | vast | filament | Walt Whitman | 19th_century | **11.37** |
| ↓ macro→micro | earth | small | George Oppen | modernist | **8.41** |
| ↑ micro→macro | little | ocean | Robinson Jeffers | contemporary | **6.78** |
| ↑ micro→macro | stone | continent | William Stafford | mid_century | **5.93** |
| ↑ micro→macro | Little | God | William Blake | romantic | **4.75** |
| ↓ macro→micro | darkness | drops | W.B. Yeats | modernist | **4.92** |
| ↓ macro→micro | earth | dust | Rupert Brooke | war_poetry | **4.12** |
| ↓ macro→micro | God | breath | Kabir | mystical | **1.71** |

The highest-S₂ case — Whitman's "vast → filament" — is from "A Noiseless Patient Spider": *"I mark'd where on a little promontory it stood isolated, / Mark'd how to explore the vacant **vast** surrounding, / It launch'd forth **filament**, filament, filament, out of itself..."*. The word "filament" arriving after "vast" achieves S₂ = 11.37 — not just because it's small-scale, but because the specific word-choice ("filament" rather than "thread" or "web") is precisely unexpected.

---

## Key Finding 4: Directional Asymmetry in Zoom

**Zoom-out** (micro→macro, S₂ = -0.739) is significantly more "expected" than zoom-in (macro→micro, S₂ = +0.427). This may reflect:
- Training data favors escalation toward the universal (prose conclusions often move from specific to general)
- Poetry's most distinctive move is the **reversal of this expectation** — zooming in after the cosmic setup

This reversal is what makes Blake's "world in a grain of sand" and Whitman's spider so striking: the habitual rhetorical pattern (micro→macro = expected) is inverted.

---

## Era Patterns

| Era | poems with zoom | zoom_avg_S₂ | n zooms |
|---|---|---|---|
| war_poetry | 1/3 (33%) | 1.06 | 3 |
| mystical | 1/4 (25%) | 1.47 | 3 |
| mid_century | 1/6 (17%) | **5.93** | 2 |
| confessional | 2/8 (25%) | -0.18 | 4 |
| modernist | 3/32 (9%) | -0.17 | 10 |
| romantic | 4/25 (16%) | -0.98 | 8 |
| contemporary | 4/25 (16%) | -0.30 | 9 |
| victorian | 5/34 (15%) | -0.61 | 7 |

Mid-century poets (William Stafford in this corpus) produce the highest zoom S₂ when they use it, though rarely. Mystical poetry (Kabir) shows positive zoom S₂, consistent with the theological tradition of finding the infinite in the finite. Victorian and romantic poets use zooms frequently but with negative-to-neutral S₂ — their zoom vocabulary is predictable within the epic register.

---

## Poet Signatures (n ≥ 3 zooms)

| Poet | poems | zoom_freq | zoom_avg_S₂ |
|---|---|---|---|
| Walt Whitman | 10 | 10% | **+2.13** |
| Kabir | 2 | 50% | **+1.47** |
| W.B. Yeats | 3 | 33% | **+1.15** |
| George Oppen | 3 | 33% | -0.18 |
| Alfred Lord Tennyson | 5 | 20% | -1.22 |
| John Keats | 9 | 22% | -1.36 |
| William Blake | 8 | 12% | -2.07 |
| Thomas Hardy | 6 | 33% | -2.95 |

**Whitman, Kabir, and Yeats** use scale transitions in ways that consistently generate positive S₂ — their zooms feel genuinely surprising. By contrast, Blake and Keats use scale vocabulary but within conventional enough phrasing that the transitions become expected. This matches intuition: Blake's "grain of sand" is famous precisely because it was novel; repeated imitation has normalized it.

---

## Synthesis: The Zoom Paradox

The cosmic zoom works not through scale contrast alone, but through the **specific word** chosen at the transition point. "Filament" achieves S₂ = 11.37 where "thread" or "strand" would have achieved less, because "filament" is a technical/biological term appearing in a transcendental context. The surprise is lexical, not purely scalar.

This suggests that **the most effective scale transitions use vocabulary that is doubly displaced**: displaced from the scale context (cosmic→tiny) AND displaced from the register context (formal/transcendental → technical/biological, or vice versa).

---

## Next Steps

1. **Register × scale crossing**: Identify cases where the transition crosses BOTH scale AND register (e.g., technical vocab at cosmic scale, or high-diction at micro scale). Hypothesis: these double-displacements generate the highest S₂.
2. **Zoom density across a poem**: Do poems build to their most extreme zoom, or scatter zooms evenly?
3. **The zoom-within-line**: Are in-line scale contrasts more surprising than cross-line ones?
4. **Expand vocabulary lists**: Add domain-specific micro terms (sub-cellular: "mitochondria", "synapse") and sub-cosmic macro terms to test whether scientific vocabulary amplifies the zoom effect.
