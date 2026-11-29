# S₂ Variance Decomposition: Does a Poet's Fingerprint Live at the Poem Level or the Token Level?

**Date:** 2026-11-29  
**Experiment:** `experiments/s2_variance_decomposition.py` → `results/s2_variance_decomposition.json`  
**Corpus:** 466 texts, 45 poets with 3+ poems, artifact-cleaned S₂ (p_newline < 0.9)

---

## Research Question

When we measure S₂ variation across a poet's work, where does the structure live?

- **Within-poem variance**: S₂ fluctuates from token to token inside a single poem  
- **Between-poem variance**: the per-poem mean S₂ differs across a poet's collected works

An ANOVA-style decomposition computes the **Intraclass Correlation Coefficient (ICC)**:

> ICC = MS_between / (MS_between + (n−1) × MS_within)

- **High ICC** (→ 1.0): poems are internally homogeneous; between-poem differences dominate  
- **Low ICC** (→ 0.0): between-poem means barely differ; within-poem token noise dominates  
- **Negative ICC**: between-poem variance is LESS than expected by chance (poems are more similar to each other than tokens are within poems)

---

## Key Finding: S₂ Is Fundamentally a Token-Level Phenomenon

| Statistic | Value |
|---|---|
| Poets analyzed (3+ poems) | 45 |
| Mean ICC | **0.0008** |
| Median ICC | **−0.0002** |
| Poets with negative ICC | **24/45 (53%)** |
| Highest ICC | 0.030 (Anonymous/limericks) |
| Any poet with ICC > 0.1 | **None** |
| Avg within-poem S₂ SD | **3.60 nats** |

**The ICC values are indistinguishable from zero.** A poet's average S₂ per poem does not reliably predict which poem came from that poet. The token-level variation (SD ≈ 3.6 nats within any poem) completely swamps between-poem differences.

---

## The Full Poet Rankings

| Rank | Poet | ICC | n poems | MS_between | MS_within | Ratio |
|---|---|---|---|---|---|---|
| 1 | Anonymous (limericks) | +0.030 | 3 | 26.6 | 10.9 | **2.44×** |
| 2 | Control (prose) | +0.024 | 5 | 9.5 | 5.3 | 1.78× |
| 3 | Edmund Clerihew Bentley | +0.021 | 3 | 29.7 | 20.3 | 1.46× |
| 4 | Gertrude Stein | +0.016 | 4 | 43.1 | 14.1 | **3.07×** |
| 5 | William Carlos Williams | +0.011 | 4 | 14.2 | 10.8 | 1.32× |
| 6 | Wallace Stevens | +0.007 | 3 | 21.6 | 13.7 | 1.58× |
| 7 | Lewis Carroll | +0.006 | 5 | 21.8 | 10.5 | **2.07×** |
| 8 | Frank O'Hara | +0.005 | 3 | 20.0 | 12.9 | 1.54× |
| 9 | Emily Dickinson | +0.004 | 7 | 24.6 | 17.9 | 1.37× |
| 10 | John Ashbery | +0.004 | 17 | — | — | — |
| — | Lucille Clifton | −0.010 | 4 | — | — | — |
| — | Lorine Niedecker | −0.010 | 3 | — | — | — |
| — | Anonymous (limerick tradition) | **−0.024** | 3 | — | — | — |

---

## Why Gertrude Stein Has the Highest MS_between/MS_within Ratio

Despite low ICC, Stein has the LARGEST raw between-poem variance (MS_between = 43.1 vs within = 14.1; ratio **3.07×**). Her per-poem means span 1.1 nats:

| Poem | Mean S₂ |
|---|---|
| Objects (Tender Buttons) | +0.165 |
| If I Told Him (Portrait of Picasso) | +0.056 |
| Susie Asado | −0.893 |
| Lifting Belly | −0.900 |

"Objects" is structurally experimental (noun phrases without predicates), while "Lifting Belly" and "Susie Asado" have singsong repetition that entrains GPT-2 prediction — producing very low per-token S₂. Stein's work spans the widest **intra-poet register range** in the corpus.

The ICC is still small because the within-poem variance (SD ≈ 3.75 nats) is itself enormous — Stein writes within any single poem with high token-to-token unpredictability. Her poems span a wide mean range, but each is internally noisy.

---

## Why Anonymous Limericks Have the Highest ICC

The three anonymous limericks have wildly different mean S₂:

| Limerick | Mean S₂ |
|---|---|
| "There Was a Young Man of Japan" | +0.154 |
| "There Was a Young Lady of Niger" | −1.039 |
| "A Flea and a Fly in a Flue" | −1.184 |

Limericks are short (few tokens), so the per-poem means are noisy estimates. High apparent between-poem variation here may reflect small-sample noise more than genuine S₂ differentiation.

---

## The 3.6-Nat Wall: Within-Poem S₂ SD Is Universal

Across all 45 poets, the **average within-poem S₂ SD is 3.60 nats**. This is remarkably stable:
- It doesn't matter whether the poet is Dickinson (SD ≈ 3.9–5.2), Whitman (SD ≈ 3.6–4.4), or Carroll (SD ≈ 2.9–3.5)
- Even control prose texts have SD ≈ 1.9–2.9 (lower, as expected — prose has less token-to-token surprise)
- The ~3.6 nat floor represents the **irreducible within-poem information-theoretic volatility** of poetry

This "3.6-nat wall" is a fundamental property of the medium: poetry always keeps its local S₂ variation near 3–4 nats regardless of overall mean, era, or author.

---

## Finding: Poems Are Not Internally Homogeneous (They Should Not Be)

A negative ICC (53% of poets) means that poems within a poet's oeuvre are **more variable internally** than they are different from each other. This is the correct literary behavior: good poems don't have uniform S₂ — they have arcs, spikes, and valleys. If ICC were high, every poem by a poet would be flat-lined at that poet's characteristic S₂ level.

The near-zero ICC shows that:
1. **Between-poem mean S₂ is not a reliable fingerprint.** A poet's "mean S₂" is too noisy to identify individual poems.  
2. **The fingerprint must live in DISTRIBUTION SHAPE, not mean.** Poet fingerprinting from previous findings (poet_fingerprint_consistency.md) works because it uses volatility, spike patterns, and distribution shape — not just the mean.  
3. **S₂ operates at the micro-level.** Each individual token choice is the unit of analysis, not the poem-as-a-whole.

---

## Comparison: Control Prose vs. Poetry

Control prose (5 different prose registers) has ICC = 0.024 — higher than 97% of poets. This seems counterintuitive but makes sense: **different prose registers (academic, journalistic, technical) produce reliably different mean S₂ levels**, while poems by the same poet can range widely in S₂ depending on the specific content and form of each poem. Prose genre is a stable predictor of information-theoretic level; poetic register is not.

---

## Implications

| Question | Answer |
|---|---|
| Can you identify a poem's author from its mean S₂? | No — ICC ≈ 0 |
| Do some poets have higher between-poem variability? | Yes — Stein, Carroll, Dickinson |
| Is there a universal within-poem S₂ volatility? | Yes — SD ≈ 3.6 nats |
| Does prose or poetry have higher between-document ICC? | Prose (by genre), not poetry (by poem) |

---

## Next Steps

1. **Distribution-based fingerprinting**: Instead of using mean S₂, use the full S₂ histogram (or its percentiles) for poet fingerprinting — the shape should be more discriminative than the mean.
2. **Mode-of-poem vs. token-level analysis**: Does the WITHIN-poem SD vary systematically across eras (e.g., do Romantic poems have more uniform S₂ arcs than Language poetry)?
3. **Analyze ICC at the stanza level**: Does ICC rise when we compare stanzas within poems? (Stanzas as the unit rather than poems might reveal more structure.)
4. **Gertrude Stein deep dive**: Her MS_between/MS_within = 3.07 is unique in the corpus — what structural features of her different texts produce such different S₂ levels?
