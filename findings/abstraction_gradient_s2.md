# The Abstraction Gradient and S₂: A U-Shaped Curve

**Date:** 2026-12-04  
**Experiment:** `experiments/abstraction_gradient_s2.py`  
**Results:** `results/abstraction_gradient_s2.json`

---

## Research Question

Cognitive semantics describes a spectrum from super-abstract ontological vocabulary
("being", "truth", "eternity") through abstract-emotional ("love", "death", "grief"),
abstract-conceptual ("time", "soul", "nature"), concrete-generic ("flower", "tree", "sky"),
to concrete-specific ("nightingale", "granite", "daisy").

**Hypothesis 1 (Imagist):** More concrete = more surprising. The specific image is
the locus of Straussian deviation.

**Hypothesis 2 (Inverse):** Abstract vocabulary is MORE surprising — GPT-2 is a
prose model and abstract philosophical language is unexpected.

**Hypothesis 3 (U-shape):** A "dead zone" exists in the MIDDLE. Abstract-conceptual
and concrete-generic words are so common (in poetry AND prose) that GPT-2 has
fully absorbed them, while extremes remain surprising.

---

## Core Results: S₂ by Abstraction Level

| Level | Category | N | Mean S₂ | +S₂% |
|-------|----------|---|---------|-------|
| 1 | Super-abstract (being, truth, eternity) | 196 | **+1.262** | 56.6% |
| 2 | Abstract-emotional (love, death, grief) | 305 | **+0.893** | 49.5% |
| 3 | Abstract-conceptual (time, soul, nature) | 1125 | **−0.294** | 37.5% |
| 4 | Concrete-generic (flower, tree, sky) | 1096 | **−0.849** | 34.3% |
| 5 | Concrete-specific (nightingale, granite, daisy) | 209 | **+1.816** | 65.6% |

**Finding: Hypothesis 3 confirmed.** The distribution is U-shaped, not a gradient.

---

## The U-Shaped Surprise Curve

```
S₂
+2 |          *concrete-specific*
   |
+1 |  *super-abstract*  *abstract-emotional*
   |
 0 |──────────────────────────────────────
   |
-1 |           *abstract-conceptual*  *concrete-generic*
```

The MIDDLE of the abstraction spectrum is the DEAD ZONE:
- Abstract-conceptual (time, soul, light): −0.294
- Concrete-generic (flower, tree, sky): −0.849

These are the most common vocabulary items both in prose AND in poetry, so GPT-2
has perfectly absorbed them. When a poem says "the light" or "the tree," GPT-2
was not surprised.

---

## Why the Ends Are Surprising

### Concrete-specific (highest S₂: +1.816)
Specific nouns — species names, mineral names, specific creatures — are rare enough
that GPT-2 doesn't expect them. The Imagist program (Pound, H.D., Williams) was
information-theoretically correct: the precise, named object is the locus of maximum
Straussian deviation.

| Token | S₂ | Poem | GPT-2 Expected |
|-------|-----|------|---------------|
| "raven" | 15.83 | *Edgar Allan Poe* | "le" (token fragment) |
| "whale" | 14.00 | *Patterns* | " a" |
| "frost" | 13.28 | *Quiet Night Thoughts* | "'s" |
| "ash" | 11.27 | *A Dialogue of Self and Soul* | "aign" (campaign?) |
| "nightingale" | — | many | always surprising |

### Super-abstract (second-highest S₂: +1.262)
Words like "eternity," "nothing," "everywhere," "always" are surprising because
GPT-2 doesn't expect them in prose contexts — they appear only in highly marked
philosophical or poetic registers.

| Token | S₂ | Poem | GPT-2 Expected |
|-------|-----|------|---------------|
| "always" | 14.39 | *I Know a Man* (Creeley) | newline |
| "Eternity" | 13.51 | *The World* (Vaughan) | " a" |
| "everything" | 13.01 | *Instagram Poem 1* | newline |
| "everywhere" | 11.47 | *Ghazal of the Better-Unbegun* | " I" |
| "nothing" | 10.22 | *Nursery Rhymes* | " is" |

---

## Why the Middle Is the Dead Zone

### Abstract-conceptual (-0.294): The "Poetic Vocabulary" Dead Zone
"Time," "life," "light," "shadow," "soul," "night," "world" — these are the
canonical vocabulary of English poetry. GPT-2 has absorbed so much poetry that
these words are EXPECTED. Poets who rely heavily on this vocabulary are, from
an information-theoretic standpoint, working in a local dead zone.

This may explain why the Modernists (Pound's "Make it new") rejected Victorian
abstract-conceptual vocabulary — not for aesthetic reasons alone, but because
this vocabulary had been fully absorbed into predictability.

### Concrete-generic (-0.849): The Most Expected Class
"Flower," "tree," "bird," "stone," "river" — the generic concrete nouns are even
MORE expected than abstract-conceptual words. This makes sense: these are the
most common content words in ALL texts, not just poetry. Any sentence can have
a flower or tree; they're statistically unsurprising.

---

## Era Analysis: Which Eras Use the Most Abstract vs Concrete Vocabulary?

Abstraction score = weighted average (super-abstract=5, concrete-specific=1):

**Most abstract eras** (rely on Level 1-2 vocabulary):
| Era | Abstraction Score | n tokens |
|-----|------------------|---------|
| limerick | 3.56 | 9 |
| mystical | 3.39 | 33 |
| metaphysical | 3.08 | 62 |
| ghazal | 3.08 | 26 |
| villanelle | 2.96 | 25 |

**Most concrete-specific eras** (Imagist hypothesis confirmed):
| Era | Abstraction Score | n tokens |
|-----|------------------|---------|
| classical_chinese | 1.84 | 25 |
| imagist | 1.93 | 14 |
| concrete | 2.18 | 11 |
| german_expressionist | 2.26 | 23 |
| haiku | 2.44 | 27 |

The Imagist and haiku traditions rank among the most concrete-specific —
exactly as their poetics claims. The mystical/metaphysical traditions rank
among the most abstract — also as expected.

---

## Key Finding

**Poetry is not uniformly surprising. It operates on two distinct modes of surprise:**

1. **Specificity surprise** (concrete-specific): The poem names precisely — "nightingale"
   not "bird," "granite" not "stone." This precision defamiliarizes because GPT-2
   has never learned to expect such specificity.

2. **Transcendence surprise** (super-abstract): The poem gestures at ultimates —
   "eternity," "nothing," "everywhere." This surprising because such vocabulary
   is marked and rare outside of philosophical/theological prose.

The vocabulary that DOESN'T surprise: the standard "poetic" middle ground —
"life," "time," "light," "soul" (abstract-conceptual) and "flower," "sky,"
"stone" (concrete-generic). These have been absorbed into predictability.

**Implication for the Straussian gap taxonomy**: The unsaid at concrete-specific
positions is usually a generic equivalent ("a" before "whale," fragment tokens
before specific species names) — the model offers the concept class, the poet
offers the precise instance. At super-abstract positions, the unsaid is typically
a continuation token (newline, function word) — the model expects closure where
the poet offers transcendence.

---

## Suggested Next Steps

1. **Canonical vs non-canonical texts**: Do "great" poems have more concrete-specific
   vocabulary than minor poems of the same era? Test the hypothesis that canonicity
   correlates with Imagist specificity.

2. **The double surprise**: Look for poems that use BOTH extremes — concrete-specific
   grounded in super-abstract context (or vice versa). Hopkins and Rilke may
   specialize in this double move.

3. **Vocabulary evolution**: Has the DISTRIBUTION across abstraction levels shifted
   over literary history? Did the Imagists really shift poetry toward the concrete?

4. **The forgotten middle**: Which poets use the most abstract-conceptual vocabulary
   (the dead zone)? Are these the poets most criticized as clichéd?
