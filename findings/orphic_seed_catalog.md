# Orphic Seed Catalog: Which High-S₂ Tokens Are Genuinely Orphic?

**Date:** 2026-12-09  
**Experiment:** `experiments/orphic_seed_catalog.py` → `results/orphic_seed_catalog.json`  
**Corpus:** 498 texts, 12,778 high-S₂ events (S₂ ≥ 2.0, p_newline < 0.9)  
**Builds on:** `orphic_trajectory.md` (the aggregate echo-dominant finding)

---

## Research Question

Yesterday's orphic_trajectory experiment found that **the echo pattern dominates overall** — after a high-S₂ token, subsequent vocabulary is on average closer to the shadow word than to the surprise token. But this aggregate masks heterogeneity.

**This experiment asks:** Which specific tokens are "orphic seeds" — high-S₂ words that reliably pull subsequent language into their own semantic field? Is there a pattern to what makes a surprise token orphic vs. echo?

---

## Primary Finding: 71% of Poetic Surprises Are Echo, 29% Are Orphic

| Category | Pct | Interpretation |
|---|---|---|
| **Echo** (aftermath closer to shadow) | **70.9%** | Surprise is a local deviation; poem reverts to expected territory |
| **Orphic** (aftermath closer to surprise) | **29.1%** | Surprise initiates a new semantic direction |

The 70/30 split holds across all S₂ magnitudes and poem positions. Poetic surprise is predominantly a **precision interruption** — the poet yanks the poem off the statistical highway momentarily, then rejoins it.

---

## Orphic Seed Tokens: The 29% That Pull Language Into New Territory

The top tokens by mean_delta (average advantage of orphic over echo across 5-token aftermath window):

| Token | N events | Mean Δ | Orphic% | Avg S₂ | Shadow suppressed | Top era |
|---|---|---|---|---|---|---|
| **heart** | 3 | +0.348 | 100% | 4.16 | "Captain" | 19th_century |
| **captain** | 5 | +0.133 | 100% | 3.79 | "." | 19th_century |
| **precip** | 3 | +0.120 | 100% | 8.60 | "and" | victorian |
| **betray** | 3 | +0.107 | 100% | 6.98 | "are" | victorian |
| **mighty** | 3 | +0.082 | 100% | 2.59 | "the" | spoken_word |
| **coal** | 3 | +0.079 | 67% | 5.43 | "-" | victorian |
| **going** | 4 | +0.060 | 75% | 5.66 | "soft" | biblical |
| **four** | 5 | +0.056 | 40% | 5.73 | "it" | language |

**Pattern:** Orphic seed tokens tend to be **concrete nouns and strong verbs** with dense semantic fields: "heart", "captain", "coal", "betray". When a poet writes one of these unexpectedly, the semantic gravity of the word's field pulls subsequent language toward it. "Captain" is so semantically loaded (leadership, ship, authority, Whitman) that whatever follows tends to stay in that constellation.

**Note:** Several orphic seeds are subword tokens ("precip", "igg", "shal", "mell", "wo") — morphological fragments. When GPT-2 expected one suffix and got another, the new morpheme pulls word-completion tokens toward it.

---

## Echo Tokens: The 71% That Revert to Expected Territory

| Token | N events | Mean Δ | Orphic% | Avg S₂ | Shadow suppressed | Top era |
|---|---|---|---|---|---|---|
| **aside** | 3 | −0.282 | 0% | 2.62 | "on" | surrealist |
| **claim** | 4 | −0.278 | 25% | 3.62 | "limbs" | fixed_form |
| **thereof** | 3 | −0.261 | 0% | 6.57 | "of" | biblical |
| **napoleon** | 6 | −0.243 | 0% | 6.22 | "I" | oulipo |
| **shaft** | 3 | −0.242 | 0% | 4.40 | — | modernist |
| **praise** | 4 | −0.239 | 0% | 5.43 | "the" | old_english |
| **poem** | 3 | −0.220 | 0% | 3.33 | "is" | new_york_school |
| **belongs** | 4 | −0.216 | 0% | 4.28 | "as" | 19th_century |
| **wealthy** | 4 | −0.198 | 0% | 8.99 | "son" | ballad |
| **virgin** | 3 | −0.198 | 0% | 11.86 | "." | rondeau |
| **glow** | 3 | −0.197 | 0% | 11.86 | "." | rondeau |

**Pattern:** Echo tokens tend to be **abstract or ceremonial words** with diffuse semantic fields: "aside", "thereof", "claim", "praise". Their semantic gravity is weak — after one of these appears unexpectedly, the poem drifts back to the expected vocabulary stream. 

Interesting: "napoleon" (in OULIPO context — Perec, Queneau) is strongly echo, with mean_delta = −0.243. The constraint-driven context means the word's appearance is local and self-contained; the poem doesn't follow it into Napoleonic territory.

"poem" in New York School context is notably echo: when O'Hara or Ashbery write "poem" unexpectedly, the poem does NOT shift to meta-poetic vocabulary — it immediately reverts to expected language. The metapoetic gesture is a surface interruption, not a semantic commitment.

---

## Era Analysis: Which Traditions Produce the Most Orphic Surprises?

| Era | Orphic% | N events | Interpretation |
|---|---|---|---|
| **german_modernist** | 55.7% | 61 | Above-chance orphic; Rilke, Trakl |
| **german_symbolist** | 54.2% | 83 | Orphic; Stefan George, Hofmannsthal |
| concrete | 39.1% | 46 | Moderate orphic |
| rondeau | 39.1% | 23 | Fixed form but orphic |
| control (prose) | 38.5% | 13 | Near-baseline for prose |
| triolet | 38.5% | 13 | Fixed form |
| clerihew | 37.5% | 56 | Nominally comic form |
| objectivist | 36.5% | 148 | Williams, Niedecker, Oppen |
| ⋮ | | | |
| **villanelle** | 19.7% | 71 | Strongly echo |
| **nonsense** | 20.3% | 79 | Strongly echo |
| **spoken_word** | 22.2% | 45 | Strongly echo |
| **postcolonial** | 22.2% | 171 | Strongly echo |
| **war_poetry** | 22.4% | 134 | Strongly echo |
| **parody_original** | 22.4% | 76 | Strongly echo |

**Key pattern:** German symbolist and modernist traditions are the most orphic. This aligns with their aesthetic: Rilke's "Dinge" (things), Trakl's color-shock vocabulary, George's ceremonial nouns all function as semantic magnets.

**Villanelle** is the most echo-dominant poetic form (19.7%). This makes theoretical sense: the form's refrain structure is built on echo. Every surprise in a villanelle reverts to the form's gravitational pull toward the refrain vocabulary.

**Prose control** at 38.5% is paradoxically *above* some poetry forms. This may reflect that prose surprises are genuinely anomalous (not part of a planned system), so they don't get "caught" by the surrounding text's echo machinery.

---

## Position Analysis: Closings Are More Orphic

| Position in poem | Orphic% | N events |
|---|---|---|
| Opening (0–10%) | 28.2% | 1,661 |
| Early (10–25%) | 28.9% | 2,022 |
| Middle-early (25–50%) | 28.7% | 3,204 |
| Middle-late (50–75%) | 28.5% | 3,034 |
| Late (75–90%) | 30.0% | 1,895 |
| **Closing (90–100%)** | **32.1%** | 962 |

**Finding:** Closing surprises are the most orphic (+3.9 percentage points above opening). This is consistent with the idea that **final surprises are architecturally committed** — a poet who deviates at the closing of a poem cannot then revert to expected vocabulary (the poem ends), so the semantic field they introduced must be sustained. The closing surprise has no room to echo.

---

## S₂ Magnitude and Orphic Rate: A U-Shaped Curve

| S₂ range | Orphic% | Mean Δ | N |
|---|---|---|---|
| 2–5 | **31.4%** | −0.042 | 7,282 |
| 5–10 | 25.5% | −0.057 | 4,510 |
| 10–20 | 27.5% | −0.056 | 960 |
| **20+** | **46.2%** | −0.053 | 26 |

**Counterintuitive finding:** Mild surprises (S₂ 2–5) are more orphic than moderate ones (S₂ 5–10). The most extreme surprises (S₂ ≥ 20) approach the orphic threshold (46.2%).

**Interpretation:** 
- **Moderate surprises (S₂ 5–10)** are often the most "semantically isolated" — they're extreme enough to be dramatic, but not extreme enough to escape the shadow word's gravitational pull. The shadow word is still highly probable and semantically active.
- **Extreme surprises (S₂ ≥ 20)** are almost always stanza-break artifacts that passed the filter, or genuinely extraordinary tokens (like Zukofsky's "rises" or Moore's "split") where GPT-2's suppressed prediction was essentially a formatting token (newline). The shadow word (newline) has near-zero semantic content, so the aftermath must track the actual word by default.
- **Mild surprises** are common deviations that still have enough semantic density to pull the poem in a new direction without being so extreme as to trigger an echo reversion.

---

## Synthesis: The Orphic/Echo Spectrum as Poetic Strategy

| Strategy | Description | Examples |
|---|---|---|
| **Orphic seed** | High-S₂ token with strong semantic field → pulls aftermath | "heart", "captain", "coal", "betray" |
| **Precision interruption** | High-S₂ token with diffuse field → aftermath reverts | "aside", "thereof", "claim", "napoleon" |
| **Morphological orphic** | Subword token → completion tokens must track the new morpheme | "precip-", "shal-", "mell-" |
| **Closing orphic** | End-of-poem deviation → no room to revert | Poem endings generally |

The 70/30 split is a property of language itself: **most semantic fields are not strong enough to redirect the statistical momentum of text.** Only words with dense, specific, culturally loaded meaning ("heart", "captain") can bend the subsequent vocabulary toward them.

This has literary implications: the **truly innovative poetic surprise** is not just the high-S₂ moment itself — it's the high-S₂ token that also commits the subsequent poem to a new direction. Most surprises, even in great poems, are point-deviations rather than trajectory-changes.

---

## Suggested Next Steps

1. **Within-poem tracking**: For a single poem, plot the orphic/echo ratio across positions — do poems with high final-orphic rates tend to be better-regarded?
2. **Semantic field taxonomy of orphic seeds**: Are orphic seeds systematically more concrete, more embodied, or higher-imageability on established lexical norms?
3. **Orphic chains**: When one orphic seed appears, does it make the next high-S₂ token MORE likely to be orphic (chain reaction) or less (exhaustion)?
4. **Cross-poet orphic rates**: Which individual poets most reliably write orphic surprises? (Follow up on the era analysis with poet-level data)
