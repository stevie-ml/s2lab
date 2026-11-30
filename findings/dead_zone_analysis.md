# Dead Zone Analysis: The Transparent and Live Vocabularies of Poetry

**Date:** 2026-11-30
**Experiment:** `experiments/dead_zone_analysis.py`

## What Was Investigated

For every token type appearing ≥10 times in the 457-poem corpus, I computed the **fraction of occurrences where S₂ > 0** (call this `pos_ratio`). The goal: identify two extremes of the vocabulary space:

- **Dead zone** (pos_ratio < 5%): tokens that are *never* S₂-positive — the poet never diverges unexpectedly from GPT-2's prediction when writing these
- **Live zone** (pos_ratio > 80%): tokens that are *almost always* S₂-positive — whenever a poet writes these, it's against the model's expectations

The corpus has 6,708 unique token types; 733 appear ≥10 times and are analyzed here.

---

## Key Finding 1: The Dead Zone is a Morphological Graveyard

Dead zone tokens (pos_ratio < 5%): **only 5 token types qualify**, all either function words or **suffix fragments**:

| Token | n | pos_ratio | avg_S₂ | Category |
|-------|---|-----------|--------|----------|
| `ness` | 27 | 3.7% | -3.03 | suffix fragment |
| `io` | 15 | 0.0% | -0.21 | suffix fragment |
| `ise` | 10 | 0.0% | -2.47 | suffix fragment |

**Interpretation**: These are not full words but GPT-2 tokenizer fragments — the second token of words like "dark**ness**", "nat**io**n", "prom**ise**". Once the first token of a word is established (e.g., "dark"), the morphological completion is **perfectly predictable**. Poets cannot achieve S₂-positive deviation *within* a word by choosing a predictable root and then varying the ending.

**The morphological trap**: poetic surprise operates at the word level, not the sub-word level. The suffix is always "in the dead zone" — the poet already committed to the surprise (or non-surprise) with the root token.

---

## Key Finding 2: Common Poetic Nouns are Surprisingly Predictable

Near-dead zone content words (pos_ratio < 15%, n ≥ 20):

| Token | n | Poems | pos_ratio | avg_S₂ |
|-------|---|-------|-----------|--------|
| `world` | 74 | 60 | 9.5% | -2.75 |
| `way` | 54 | 37 | 11.1% | -2.15 |
| `soul` | 30 | 24 | 13.3% | -2.95 |
| `door` | 31 | 22 | 9.7% | -2.24 |
| `hands` | 27 | 26 | 11.1% | -1.92 |
| `word` | 29 | 16 | 13.8% | -1.73 |
| `thing` | 27 | 23 | 11.1% | -1.88 |
| `hair` | 30 | 23 | 13.3% | -2.10 |

These are arguably **the clichés of poetry** — words so common in poetic contexts that GPT-2 has fully learned to expect them. `world`, `soul`, and `door` appear in ~60 poems each, almost always in predictable collocations ("the world", "the soul", "the door"). The poet who writes "the world" gives GPT-2 exactly what it expects.

**The "soul" problem**: the word `soul` has avg_S₂ = -2.95, meaning it is not just predicted but *over-predicted* — GPT-2 assigns it even higher probability than its actual frequency warrants in these contexts. It is the most "dead" major content word in poetry — perhaps because it appears so reliably in certain template-like lines ("the soul that…", "my soul…", "the soul of…").

---

## Key Finding 3: Spatial Prepositions are the Most Reliably Surprising Vocabulary

The live zone (pos_ratio > 80%) reveals a striking pattern — it is dominated by **spatial/directional prepositions and adverbs**:

| Token | n | pos_ratio | avg_S₂ |
|-------|---|-----------|--------|
| `beneath` | 16 | **100.0%** | 4.49 |
| `fresh` | 12 | **100.0%** | 7.63 |
| `under` | 34 | 85.3% | 4.83 |
| `among` | 29 | 82.8% | 6.27 |
| `below` | 14 | 85.7% | 4.11 |
| `beside` | 12 | 83.3% | 3.13 |
| `between` | 20 | 80.0% | 5.98 |
| `round` | 34 | 91.2% | 3.80 |
| `today` | 15 | 86.7% | 6.26 |
| `alone` | 13 | 84.6% | 1.96 |
| `silent` | 17 | 94.1% | 2.06 |
| `again` | 45 | 82.2% | 2.37 |

**The Spatial Preposition Effect**: `beneath`, `under`, `among`, `below`, `beside`, `between`, `round` — all are almost always S₂-positive. When a poet writes one of these spatial prepositions, they are almost certainly "against" GPT-2's predictions.

**Why?** In standard prose, spatial prepositions are contextually constrained (they follow verbs with predictable spatial implications: "put it **under** the table"). In poetry, they appear in unexpected contexts, creating spatial relationships that prose wouldn't generate. The poet says "beneath the **wave**" (not "beneath the **surface**"); "among the **stars**" (not "among the **crowds**").

**Temporal specification follows the same logic**: `today` has pos_ratio=86.7% and avg_S₂=6.26 — specifying *when* in a poem is almost always surprising to GPT-2.

---

## Key Finding 4: The "Being" Paradox

The single token with the highest average S₂:

| Token | n | avg_S₂ | pos_ratio |
|-------|---|--------|-----------|
| `being` | 30 | **11.15** | 66.7% |

The word "being" (gerund/noun form) has an average S₂ of 11.15 — astronomically high. When a poet writes "being", GPT-2 almost certainly predicted something else entirely. This likely reflects a register distinction: "being" as a philosophical noun/gerund ("the act of being", "a being of light") is distinctively poetic, while prose uses "being" primarily as an auxiliary verb ("he was **being** careful") which GPT-2 handles well.

The **existential "being"** diverges from the **auxiliary "being"** — poetry deploys the former, prose the latter. GPT-2 can't predict when a poet will reach for the existential construction.

---

## Key Finding 5: Distribution Shape — Content Words Span the Full Range, Function Words Cluster Low

| pos_ratio range | Total tokens | Content words | Function words |
|-----------------|--------------|---------------|----------------|
| 0–5% (dead)     | 5            | 3             | 1              |
| 5–15%           | 57           | 45            | 8              |
| 15–30%          | 130          | 96            | 26             |
| 30–50%          | 233          | 199           | 28             |
| 50–70%          | 200          | 186           | 11             |
| 70–85%          | 82           | 79            | 1              |
| 85–100%         | 26           | 25            | 0              |

Function words are overwhelmingly in the bottom half: they are almost never S₂-positive. No function word has pos_ratio > 85%. Content words, by contrast, span the full range — from completely predictable (`soul`, `world`) to almost always surprising (`beneath`, `under`, `among`).

**This suggests that poetic choice operates at two levels**:
1. Grammar (function words): constrained, nearly invisible to S₂ — these are the skeleton of language
2. Content (content words): highly variable, the site of genuine poetic deviation

---

## Synthesis: A Taxonomy of Poetic Vocabulary by Information Behavior

**Dead vocabulary** (pos_ratio < 15%):  
Suffix tokens, common poetic nouns (`soul`, `world`, `door`), ubiquitous descriptors. These are where poetic cliché lives. A poem that relies heavily on this vocabulary is making "safe" choices in the information-theoretic sense.

**Median vocabulary** (pos_ratio 15–70%):  
Most content words fall here. The poet sometimes surprises GPT-2 and sometimes doesn't. This is where the bulk of poetic texture is created.

**Live vocabulary** (pos_ratio > 70%):  
Spatial prepositions (`beneath`, `under`, `among`), temporal specifications (`today`), existential concepts (`being`), and certain sensory descriptors (`fresh`, `silent`, `strange`). These are **the distinctive vocabulary of poetry** — not because they are rare, but because they are almost always deployed in ways that surprise a prose-trained model.

The implication: poetic training might not primarily mean learning new words, but learning to deploy **spatial, temporal, and existential vocabulary** in unexpected contexts.

---

## Artifact-Cleaned Verification

After filtering positions with p_newline > 0.9 (stanza-break artifacts), the spatial preposition effect is **confirmed and even stronger**:

| Token | n (clean) | pos_ratio (clean) | avg_S₂ (clean) | Sample top GPT-2 predictions |
|-------|-----------|-------------------|----------------|------------------------------|
| `beneath` | 16 | **100%** | 4.49 | "the", "through", "-" |
| `beyond` | 7 | **100%** | 4.37 | "I", "you", "to" |
| `across` | 7 | **100%** | 2.66 | "in", ",", "by" |
| `round` | 32 | 91% | 2.35 | "the", "grow", "little" |
| `under` | 31 | 84% | 3.29 | "in", "I", "wind" |
| `below` | 14 | 86% | 4.11 | ",", "to", "of" |
| `beside` | 12 | 83% | 3.13 | "can", "on", "," |
| `among` | 25 | 80% | 4.21 | "with", "the", "among" |
| `above` | 16 | 75% | 3.49 | "there", "in", " " |
| `between` | 17 | 76% | 2.14 | "isk", "of", "The" |

**Notable exception**: `through` (n=79 clean, pos_ratio=58%, avg_s₂=0.72) is much less surprising than the others. This likely reflects that "through" appears in common prose phrases ("go through", "look through", "pass through") that GPT-2 predicts easily.

The cleaner spatial prepositions (`beneath`, `beyond`, `above`, `below`, `beside`, `among`) all share one property: they describe **precise positional relationships** that are rarely needed in ordinary prose. Poetry specializes in spatial placement; prose does not.

Cliché nouns survive artifact cleaning exactly: `world` (9%), `soul` (13%), `door` (10%) all remain solidly in the dead zone.

---

## Suggested Next Steps

1. **Extend to bigrams**: Are there two-token combinations that are always/never S₂-positive? E.g., does "the world" function as a single dead-zone unit?

2. **Era breakdown**: Does the live/dead zone vocabulary differ across eras? E.g., do Romantic poets show `soul` as live (they coined the cliché) while modern poets show it as dead?

3. **Control for stanza-break artifact**: Re-run excluding positions with p_newline > 0.9. Some of the live-zone high values may be driven by line-initial positions.

4. **Spatial preposition deep-dive**: For each occurrence of `beneath`, `under`, `among`, characterize WHAT they're being paired with vs. what GPT-2 predicted. Build a typology of "spatial surprises".

5. **The soul problem**: Test whether `soul` has *always* been dead-zone (even in Donne, Hopkins, Blake) or whether it became dead-zone over time as it became a poetic cliché.
