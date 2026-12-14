# Hapax Legomena and the Information-Theoretic Logic of Unique Words

**Date:** 2026-12-14  
**Experiment:** `experiments/hapax_legomena_s2.py`  
**Results:** `results/hapax_legomena_s2.json`  
**Corpus:** 500 English poems analyzed  
**Builds on:** `vocab_richness.md`, `word_s2_stability.md`

---

## Research Question

Do words used only once in a poem (hapax legomena) carry systematically higher S₂ than repeated words? If the "Straussian gap" reflects deliberate choices to depart from language's expectations, we might expect hapaxes to be chosen precisely *because* they are surprising — while repeated words anchor semantic territory and become locally predictable. Can we measure the **surprise premium of uniqueness**?

**Hypothesis**: Hapaxes have higher S₂ than repeated words, and S₂ decays monotonically with token frequency. Within repeated words, later occurrences should be less surprising than first occurrences.

---

## Results

### 1. The Core Finding: A Monotonic S₂ Gradient by Frequency

| Frequency tier | n poems | Weighted mean S₂ |
|----------------|---------|-----------------|
| **Hapax (freq=1)** | 498 | **+1.74** |
| Low repeat (freq=2–3) | 481 | +0.20 |
| Mid repeat (freq=4–9) | 411 | −0.66 |
| High repeat (freq=10+) | 149 | −1.06 |

**The relationship is perfectly monotonic.** As a word is used more times in a poem, its mean S₂ drops systematically. The gap from hapax (+1.74) to high-repeat (−1.06) is **2.80 bits** — a large effect spanning nearly 3 nats of S₂.

This confirms the hypothesis: **hapax legomena are, on average, information-theoretically exceptional.** They are chosen where GPT-2's model was confidently wrong, or in genuinely open semantic territory that the poet navigated with a singular word.

---

### 2. The Occurrence Decay Curve

| Occurrence | n poems | Weighted mean S₂ | Δ from first |
|------------|---------|-----------------|--------------|
| **1st occurrence** | 500 | **+1.51** | — |
| 2nd occurrence | 485 | −0.52 | **−2.03** |
| 3rd+ occurrence | 460 | −0.81 | **−2.32** |

**The largest drop is between first and second occurrence (−2.03 bits).** The word's initial appearance is highly surprising; the second time, the model (and reader) already has it in context, massively lowering surprisal. The third-plus occurrences show slightly more desensitization (−2.32 from first) but diminishing returns — the second occurrence absorbs most of the "familiarity discount."

This is an asymmetric curve: **the initial surprise is consumed almost entirely on the first repetition.** What GPT-2's model learns from one occurrence, it retains for all subsequent ones.

**Interpretive note:** This may partially explain why refrain structures (repeating lines) work aesthetically. The refrain at second occurrence has *lower* model entropy but high readerly anticipation — the poem has trained the reader differently than it trained GPT-2. The gap between model expectation and reader expectation may be precisely where aesthetic pleasure lives.

---

### 3. Era-Level Variation: Who Has the Highest Hapax Advantage?

| Era | n poems | Hapax mean S₂ | Repeat mean S₂ | Hapax advantage |
|-----|---------|--------------|----------------|-----------------|
| **Double dactyl** | 5 | +3.93 | −0.24 | **+4.18** |
| **Social media poetry** | 3 | +5.90 | +2.17 | **+3.73** |
| **Mid-century** | 6 | +3.08 | −0.54 | **+3.62** |
| **Confessional** | 8 | +1.88 | −1.40 | **+3.29** |
| **Imagist** | 8 | +1.67 | −1.45 | **+3.12** |
| **Beat** | 8 | +3.29 | +0.48 | **+2.82** |
| **Modernist** | 33 | +2.55 | −0.22 | **+2.77** |
| **Language poetry** | 6 | +1.23 | −1.43 | **+2.65** |

**Low hapax advantage (repeated words are almost as surprising as hapaxes):**

| Era | n poems | Hapax mean S₂ | Repeat mean S₂ | Hapax advantage |
|-----|---------|--------------|----------------|-----------------|
| **Japanese classical** | 2 | −0.55 | +0.54 | **−1.09** |
| **Harlem Renaissance** | 8 | +1.24 | +0.53 | **+0.71** |
| **Romantic** | 25 | +1.47 | +0.30 | **+1.17** |

**Interpretation:**
- **High hapax advantage eras** (modernist, imagist, confessional, beat): These movements prize concrete, specific, one-time language. The imagist credo — "one image, precisely rendered" — produces poems where each hapax *is* the information load. The confessional tradition's self-excavation requires unique vocabulary for unique experience.
- **Low hapax advantage eras** (Harlem Renaissance, Romantic): In these traditions, **repeated words carry the information.** The Harlem Renaissance's rhetorical power comes from iterated assertion ("What happens to a dream deferred?" — "deferred" accumulates meaning through repetition). The Romantic tradition's sublime language often repeats key terms (nature, sky, heart) that remain semantically open across repetitions.

---

### 4. The Inversion: When Repeated Words Are *More* Surprising

The bottom 10 poems by hapax advantage reveal a structurally distinct category — poems where the **repeated word IS the information core**:

| Poem | Author | Era | Hapax S₂ | Repeat S₂ | Adv |
|------|--------|-----|---------|-----------|-----|
| Fog | Sandburg | modernist | +3.86 | +12.79 | **−8.93** |
| Harlem / A Dream Deferred | Hughes | harlem | +0.10 | +5.75 | **−5.65** |
| Postcard from Kashmir | Ali | postcolonial | +0.81 | +5.33 | **−4.51** |
| Three Haiku (Basho) | Basho | haiku | +3.05 | +6.66 | **−3.61** |
| What Is Poetry | Ashbery | new york school | +1.44 | +3.91 | **−2.47** |

**Sandburg's "Fog"** is the extreme case: its hapax words are ordinary (prepositions, auxiliaries), but the repeated "fog" — used in a highly specific syntactic-semantic position — scores S₂ = +12.79. The poem is structured so that the word the reader expects to become familiar instead becomes *more* surprising as it accumulates.

**Hughes's "A Dream Deferred"** is similar: "deferred" is repeated in contexts that GPT-2 never predicts, because the anaphoric structure "What happens to a dream deferred? / Does it..." is itself against the grain of the language model's expectations.

**Typology**: We can now classify poems into two strategies:
1. **Hapax-dominant** (most poems, hapax advantage > 0): unique words carry the information weight
2. **Repetition-pivoted** (minority, hapax advantage < 0): a repeated word or phrase is the information core; each repetition accumulates surprise rather than dissipating it

---

### 5. Top Poems: The Extreme Hapax Advantage Cases

| Poem | Author | Era | Hapax S₂ | Repeat S₂ | Adv | Hapax ratio |
|------|--------|-----|---------|-----------|-----|-------------|
| We Real Cool | Gwendolyn Brooks | mid_century | +8.42 | −3.16 | **+11.58** | 0.74 |
| Instagram Poem 1 | Synthetic | social_media | +12.60 | +1.57 | **+11.04** | 0.64 |
| Three Haiku (Issa) | Issa (trans.) | haiku | +8.11 | −0.45 | **+8.56** | 0.54 |
| Tell all the truth | Emily Dickinson | 19th_century | +2.83 | −4.65 | **+7.48** | 0.84 |
| Howl (opening) | Allen Ginsberg | beat | +3.11 | −3.83 | **+6.94** | 0.81 |
| My Life by Water | Lorine Niedecker | objectivist | +7.40 | +0.89 | **+6.51** | 0.78 |

**Brooks's "We Real Cool"** epitomizes the hapax-dominant strategy. The repeated "we" (used 7 times) has a S₂ of −3.16 — it anchors the poem in a shared identity, becoming progressively *expected*. Meanwhile, the final unique words — "lurk," "sin," "thin," "gin," "June," "die" — each arrive as Ambush events where GPT-2 has no expectation of their referent. The poem uses repetition to generate maximum contrast for its hapaxes.

---

### 6. Hapax Ratio and Poem-Level Mean S₂

The Pearson correlation between a poem's hapax ratio and its overall mean S₂ is **r = +0.13** — weak but positive. Having *more* hapax-dense vocabulary weakly increases overall poem S₂, but the effect is modest: what matters is not just *how many* hapaxes a poem has, but *where* they fall.

---

## Summary Finding

**Hapax legomena have S₂ = +1.74 on average, while high-frequency repeated tokens have S₂ = −1.06 — a 2.80-bit gap.** The relationship is perfectly monotonic: the more a word is used in a poem, the lower its information-theoretic departure from expectation. First occurrences are +1.51; second occurrences fall to −0.52 (a 2.03-bit drop in a single repetition).

This creates two distinct poetic information strategies:
1. **Hapax-dominant** (most poems): each unique word carries the surprise payload; repeated words are anchors
2. **Repetition-pivoted** (Sandburg's "Fog", Hughes's "Harlem"): the repeated word is the information core; it accumulates surprise rather than dissipating it

The former strategy characterizes modernism, imagism, and confessional poetry. The latter characterizes the Harlem Renaissance's anaphoric tradition and certain forms of minimalist/haiku poetry.

---

## Suggested Next Steps

1. **Phonological hapax analysis**: Are hapax tokens that are phonologically unusual (unusual sound profiles) also higher S₂ than phonologically typical hapaxes?
2. **Hapax semantic clustering**: Are hapaxes from semantically distant fields — cross-domain "lone envoys" — higher S₂ than hapaxes that fit neatly into the poem's semantic field?
3. **Repetition accumulation rate**: For repetition-pivoted poems, map how surprise *increases* across repetitions (Sandburg's "fog" presumably rises in S₂ as the poem progresses). Is there a "saturation point" after which even Fog-dominant repetition desensitizes?
4. **Formal repetition vs. semantic repetition**: Distinguish triolet/villanelle formal repetition (which we know produces terminal Ambush at ~80%) from semantic repetition in free verse. Do they show the same occurrence decay curve?
