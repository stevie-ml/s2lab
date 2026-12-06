# Thematic Vocabulary S₂ Signatures: Do Poems About Death Surprise Differently Than Poems About Love?

**Date:** 2026-12-06
**Experiment:** `experiments/thematic_vocabulary_s2.py`
**Results:** `results/thematic_vocabulary_s2.json`
**Corpus:** 477 texts, English poetry only, control excluded

---

## Research Question

Poetry clusters around perennial subjects: death, love, nature, time, the body, the divine.
Do poems about *different* subjects have systematically different information-theoretic profiles?
And — crucially — when a poet uses a *death* word in a death poem, is that word
**more or less surprising** to GPT-2 than when the same death word appears in a love poem?

Two competing hypotheses:

**Saturation hypothesis**: thematic keywords in their home poems will have **lower S₂**
(GPT-2 is primed by the poem's accumulated context to expect that vocabulary class —
it still can't predict the exact word, but it narrows the field, lowering entropy and surprisal).

**Liberation hypothesis**: in a poem dense with one theme, the *specific* word chosen
from that theme becomes more unpredictable — the poet must work harder to avoid cliché,
selecting rarer or more unusual items from the thematic vocabulary, driving S₂ up.

---

## Method

1. Classify each English poem by dominant theme using keyword matching (≥3 hits required).
2. For six theme categories (death, love, nature, time, body, divine), compute overall poem S₂ statistics.
3. For each thematic keyword token, record S₂ when it appears in a **home poem** (same theme) vs. **away poem** (different theme).
4. Compare Δ(home − away) S₂ to test the home advantage vs. saturation hypotheses.

---

## 1. Poem-Level S₂ by Dominant Theme

*(Sorted by avg S₂, artifact-free tokens, control excluded)*

| Theme | n poems | n tokens | Avg S₂ | ±Std | Pos% | Max S₂ |
|-------|---------|----------|--------|------|------|--------|
| **love** | 3 | 401 | -0.152 | 3.77 | 35.2% | 12.66 |
| **death** | 10 | 1,981 | -0.274 | 3.63 | 37.0% | 20.98 |
| **divine** | 11 | 2,303 | -0.410 | 3.52 | 35.3% | 22.13 |
| **nature** | 65 | 12,453 | -0.476 | 3.60 | 33.1% | 25.80 |
| **body** | 50 | 10,669 | -0.481 | 3.50 | 34.0% | 20.64 |
| **time** | 26 | 5,786 | -0.513 | 3.56 | 33.4% | 22.13 |

**Finding 1**: `love` poems have the highest average S₂ (-0.152); `time` poems have the lowest (-0.513). Gap = 0.361 bits.

---

## 2. Home vs. Away: Does a Theme Word Surprise More In Its Home Poem?

*(Positive Δ = home poems have HIGHER S₂ for this theme's keywords → 'semantic liberation')*
*(Negative Δ = home poems have LOWER S₂ → 'semantic saturation': context primes GPT-2)*

| Theme | n home | Avg S₂ (home) | n away | Avg S₂ (away) | **Δ** | Verdict |
|-------|--------|--------------|--------|--------------|-------|---------|
| **love** | 13 | 0.868 | 248 | -0.746 | **+1.614** | Liberation |
| **body** | 259 | -1.294 | 327 | -1.283 | **-0.011** | Saturation |
| **death** | 59 | 0.207 | 189 | 0.304 | **-0.097** | Saturation |
| **time** | 122 | 0.479 | 409 | 0.672 | **-0.194** | Saturation |
| **nature** | 372 | -0.610 | 339 | -0.143 | **-0.468** | Saturation |
| **divine** | 48 | -1.123 | 192 | 0.781 | **-1.904** | Saturation |

**Finding 2**: Five of six themes show **saturation** (home < away S₂). One theme — love — shows **liberation** (home > away, Δ = +1.614). But caution: the love home sample is only n=13 tokens (3 classified love poems), making this the least robust finding.

The most robust saturation result is **nature** (n=372 home, n=339 away, Δ = −0.468):
in nature poems, nature vocabulary (flower, tree, river, moon, etc.) is reliably more predictable
than when it appears in other poem types. GPT-2 builds a working semantic model of the poem
and allocates probability mass to the established thematic field.

**The outstanding result is divine** (Δ = −1.904, n=48 home, n=192 away): divine/religious
vocabulary is dramatically more predictable within divine poems than in other contexts.
This aligns with what we know about religious language being highly formulaic — prayer, grace,
salvation, holy, blessed follow stereotyped patterns. Once GPT-2 is in a biblical or metaphysical
poem, it anticipates that vocabulary and assigns higher probability to it, compressing S₂.

If love shows genuine liberation, the mechanism may be the opposite: love poems must compete
against the cliché of love poetry, so poets choose unusual or defamiliarizing love vocabulary
(rare synonyms, unexpected collocations), keeping S₂ high even in a "primed" context.

---

## 3. Dominant Eras per Theme

- **body**: victorian (6), dramatic_monologue (5), romantic (4), new_york_school (3), surrealist (3)
- **death**: dramatic_monologue (2), surrealist (1), harlem_renaissance (1), contemporary (1), metaphysical (1)
- **divine**: metaphysical (3), 18th_century (3), romantic (2), biblical (1), old_english (1)
- **love**: biblical (1), beat (1), early_modern (1)
- **nature**: modernist (9), romantic (8), victorian (6), postcolonial (4), contemporary (4)
- **time**: victorian (2), parody_original (2), elegy (2), early_modern (2), new_york_school (2)

---

## Synthesis and Next Steps

The home-vs-away analysis introduces a new dimension to S₂ research: **context-conditioned
thematic priming**. Prior work (e.g., `semantic_priming_persistence.md`) measured priming
of individual repeated words. This experiment measures priming at the **whole-poem semantic
field level** — whether the established thematic gravity of a poem makes its own vocabulary
more predictable.

**Suggested next steps:**
1. Control for poem length and era to isolate the thematic effect from confounders.
2. Extend to multi-theme poems: do poems with TWO strong themes show additive saturation?
3. Test whether the saturation effect is stronger for poems with higher thematic keyword density
   (more thematic words → more GPT-2 priming → lower S₂ for each additional theme word).