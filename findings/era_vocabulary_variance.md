# The Vocabulary of Poetic Obsolescence: Which Words Have Become Clichés?

**Date:** 2026-12-12  
**Experiment:** `experiments/era_vocabulary_variance.py` → `results/era_vocabulary_variance.json`  
**Corpus:** 506 poems, 177 words with ≥3 tokens/era and ≥4 eras of coverage  
**Builds on:** `noun_taxonomy_s2.md` (body/nature/abstract nouns are informationally cheap), `temporal_evolution_s2.md`

---

## Research Question

Noun taxonomy analysis found that body parts (eye, heart, hand), nature words (light, sea, wind), and abstract concepts (love, death, hope) are the most informationally cheap noun categories — the statistical clichés of lyric poetry. But **when** did they become clichés? Were they always expected, or did they once function as genuine surprises that gradually became absorbed into the poetic baseline?

Conversely: which words have *maintained* consistent surprise value across all eras, and which words have *become more surprising* in modern poetry?

---

## Method

1. Extract all alpha tokens (≥3 chars, `p_newline < 0.90`) from all 506 poems
2. Compute mean S2 per (word, era) pair — requiring ≥3 occurrences per era for reliability
3. Retain only words appearing in ≥4 eras → 177 words with sufficient cross-era coverage
4. Compute variance (std), range, and temporal slope (early-era mean vs. late-era mean) across eras

---

## Finding 1: The Romantic Vocabulary Became Modern Cliché

The **descending words** — those with the steepest decline in S2 from early to late eras — tell the story of the Romantic legacy:

| Word | Trajectory Slope | Early-Era S2 | Late-Era S2 |
|------|-----------------|--------------|-------------|
| `soft` | **−2.96** | +4.25 | +1.29 |
| `air` | **−2.94** | +2.48 | −0.46 |
| `sea` | **−2.68** | (variable) | −3.91 (confessional) |
| `these` | **−2.64** | +1.97 | −0.67 |
| `ever` | **−2.60** | +0.75 | −1.84 |
| `sun` | **−2.57** | −0.04 | −3.62 (contemporary) |
| `first` | **−2.39** | +1.42 | −0.97 |
| `sweet` | **−2.28** | +1.27 | −1.01 |
| `hand` | **−2.26** | −1.40 | −3.65 |
| `leave` | **−2.26** | +3.16 | +0.91 |

**Interpretation**: "sea," "sun," "sweet," "air," and "soft" are quintessential Romantic/Victorian vocabulary. These words appear so frequently across the full corpus of poetry that GPT-2 now *expects* them — they have zero or negative surprise value in contemporary and confessional poetry. What was once a fresh sensory image in Keats and Shelley has become the statistical default of the lyric mode.

**The "sea" era profile is especially revealing:**

| Era | Mean S2 |
|-----|---------|
| Old English | +2.43 |
| Biblical | +1.51 |
| 19th century | +1.81 |
| Romantic | −1.97 |
| Victorian | −3.22 |
| Modernist | −1.23 |
| Surrealist | −3.32 |
| Confessional | **−3.91** |

"Sea" was *surprising* in Old English and Biblical contexts — it was not a default poetic word. But after the Romantics saturated poetry with the sea, it became so expected that by the confessional era, GPT-2 gives it an average S2 of −3.91.

---

## Finding 2: Ascending Words — Defamiliarized Through Modern Use

Some words have become **more** surprising in modern poetry:

| Word | Trajectory Slope | Early-Era S2 | Late-Era S2 |
|------|-----------------|--------------|-------------|
| `other` | **+3.18** | −6.19 (early_modern) | −0.39 (ekphrastic) |
| `among` | **+2.86** | +2.70 | +5.56 (contemporary) |
| `earth` | **+2.64** | −4.13 (romantic) | +0.95 (riddle/plague) |
| `young` | **+2.49** | −1.76 | +0.73 |
| `wind` | **+2.48** | −1.10 | +1.38 |
| `fire` | **+2.31** | −4.38 (romantic) | +0.36 |
| `tell` | **+2.10** | −1.91 | +0.19 |
| `death` | **+1.75** | +1.05 | +2.81 |
| `god` | **+1.70** | −1.18 | +0.52 |

**Key observation for `other`**: In Early Modern poetry (Donne, Herbert, Marvell), "other" is extremely expected (S2 = −6.19): metaphysical poetry saturated its "other/another" framing so thoroughly that GPT-2 always predicts it. But in contemporary and ekphrastic poetry, "other" becomes moderately surprising (+1.00). The word has been partially *de-saturated* by moving into new poetic contexts.

**The `fire` trajectory**:  
Romantic poetry uses "fire" in highly predictable ways (love's fire, passionate fire, the fire of the soul) → S2 = −4.38. But plague poetry and contemporary writing use "fire" in unexpected, literal or defamiliarized contexts → S2 = +1.53. The Romantic metaphor exhausted "fire's" surprise value; modern poetry rediscovered it through literal use.

**`death` becomes more surprising in modern poetry**:  
The word "death" has an overall high mean S2 (+1.93) but is becoming *more* surprising over time (+1.75 slope). Modernist poetry normalized "death" (Eliot's "I had not thought death had undone so many" → S2 ≈ 0.01), but contemporary poetry deploys "death" in more unexpected contexts, pushing its S2 back up.

---

## Finding 3: Universal Clichés — Never Surprising Across Any Era

Some words have **consistently low S2** across all eras — they are the permanent lexical defaults of English poetry:

| Word | Mean S2 | Std S2 | Eras covered |
|------|---------|--------|--------------|
| `heart` | **−3.31** | 1.14 | 8 eras |
| `soul` | **−3.07** | 0.68 | 5 eras |
| `world` | **−2.83** | 1.20 | 8 eras |
| `eyes` | **−2.65** | 1.55 | 9 eras |
| `die` | **−2.63** | 0.98 | 7 eras |
| `hand` | **−2.52** | 1.30 | 8 eras |

These are the **deep clichés** — words so thoroughly established in the poetic register across all periods that GPT-2 expects them virtually anywhere in a poem. The low variance (std < 1.5 for most) confirms they are stable across eras, not era-specific defaults.

**`soul`** shows the lowest variance (std = 0.68) — it has NEVER been surprising in any of the 5 eras it appears. It is the most universally "poetically expected" noun in the English language.

---

## Finding 4: Universal Surprises — Always Unexpected

Some words maintain **consistently high S2** across all eras:

| Word | Mean S2 | Std S2 | Eras | Note |
|------|---------|--------|------|------|
| `among` | **+4.42** | 2.31 | 5 | Preposition, creates unusual structure |
| `even` | **+3.05** | 1.82 | 6 | Adverbial modifier, unexpected grammar role |
| `round` | **+2.61** | 0.83 | 6 | Spatial/adverbial; lowest variance among expensive words |
| `again` | **+2.52** | 0.85 | 7 | Temporal return; also low variance |
| `upon` | **+1.64** | 1.47 | 9 | Archaic preposition; highest era coverage |

The **consistently expensive words are mostly function words** — prepositions, adverbs, particles. This extends the finding from `straussian_gap_taxonomy.md` (poets suppress function words most often) in a new direction: not only do poets SUPPRESS function words, but function words are also the ones that *remain surprising* when poets DO deploy them. A word like "among" or "again" at a surprising position always signals a deliberate syntactic move.

**`round` has the lowest variance of any high-S2 word** (std = 0.83 across 6 eras). Whether used by Shakespeare, Blake, or a confessional poet, "round" is consistently about as surprising as it ever was — a spatially displaced preposition/adverb that disrupts expected structure.

---

## Finding 5: The Highest-Variance Words — Era-Dependent Chameleons

The 177 words with multi-era coverage range enormously in their era-dependence:

| Word | Std S2 | Range | Eras | Interpretation |
|------|--------|-------|------|----------------|
| `done` | 3.13 | 6.69 | 4 | varies wildly by genre |
| `only` | 2.97 | 7.86 | 6 | emphasis particle; context-dependent |
| `death` | 2.93 | 7.80 | 6 | normalized in some eras, surprising in others |
| `days` | 2.88 | 5.95 | 4 | temporal word; use varies |
| `father` | 2.86 | 6.31 | 6 | very expected in dramatic monologue (−2.47) but surprising in surrealism |
| `their` | 2.73 | 11.97 | 17 | largest RANGE of any word (11.97 S2 units across 17 eras) |

**`their` is the most era-variable word by range** (11.97 S2 units across 17 eras). This common pronoun has an entirely different information value depending on the poetic mode — sometimes perfectly expected, sometimes highly surprising, suggesting it functions as a register marker: formal/impersonal registers expect it; intimate/lyric registers don't.

---

## Summary: A Model of Poetic Vocabulary Evolution

The data supports a three-part model of how vocabulary enters and exits the informational core of poetry:

```
STAGE 1 (Innovative): Word is rare in poetic register → HIGH S2
STAGE 2 (Canonical): Word becomes associated with the form → MODERATE S2 or DECREASING
STAGE 3 (Clichéd): Word is so expected in poetry GPT-2 predicts it → LOW S2 (< −2.0)
```

**The Romantic pipeline**: Words like "sea," "sun," "sweet," "air," "fire" moved through this pipeline. They were ordinary (or innovative) pre-Romantic, became canonical Romantic signatures, and are now clichés.

**The permanent floor**: "heart," "soul," "eyes" have been in Stage 3 for so long that they may never have had a surprise era visible to this analysis. They are the bedrock clichés of lyric poetry.

**The modern escape hatch**: Words like "earth," "fire," and "death" are partially ascending — modern poets are defamiliarizing these Romantic clichés by deploying them in unexpected syntactic or semantic contexts, partially recovering their surprise value.

---

## Suggested Next Steps

1. **Zooming in on the transition epoch**: For each descending word, identify the specific era where S2 drops most sharply — which movement "consumed" that word's surprise?
2. **Within-era variation**: Do individual poets within a single era show different S2 for the same word? Can we identify poets who "resist" using expected vocabulary even within their era?
3. **Cross-language comparison**: Does the same cliché trajectory appear in translated poems (Persian, German, Chinese)?
4. **Vocabulary recovery**: Build a formal test of "defamiliarization" — do words with negative slopes show partial recovery in avant-garde or language poetry?
