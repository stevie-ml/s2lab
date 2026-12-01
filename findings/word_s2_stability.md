# Word-Level S₂ Stability: The Lexical Topography of Poetic Convention

**Date:** 2026-12-01  
**Experiment:** `experiments/word_s2_stability.py`  
**Results:** `results/word_s2_stability.json`  
**Corpus:** 457 poems, 1,233 word types appearing in ≥5 different poems  

---

## Research Question

Previous S₂ analyses measured surprise at the poem or token level. Here we ask: **does a word's S₂ value depend primarily on its local context, or is there a word-inherent "surprise potential" that persists across contexts?**

For every word type appearing in ≥5 different poems (n=1,233), we compute its mean S₂ and standard deviation across all appearances. Words with low std are **context-independent** (always about as surprising or expected wherever they appear). Words with high std are **context-dependent** (the poem's local context determines whether the word surprises).

---

## Key Finding 1: The Poetic Cliché Is Empirically Measurable

GPT-2 has absorbed the poetic canon — and that absorption manifests as dramatically low, stable S₂ for specific words:

| Word | Poems | Mean S₂ | Std | Pos% |
|------|-------|---------|-----|------|
| soul | 24 | **−2.950** | 2.60 | 13% |
| heart | 40 | **−2.809** | 2.80 | 16% |
| world | 60 | **−2.749** | 2.83 | 10% |
| tree | 10 | **−2.701** | 1.84 | 10% |
| hand | 46 | **−2.403** | 2.56 | 15% |
| door | 22 | **−2.244** | 3.37 | 10% |
| eyes | 52 | **−2.171** | 3.54 | 19% |
| sky | 28 | **−1.773** | 2.77 | 23% |
| sun | 41 | **−1.683** | 3.26 | 31% |

**These are not random low-S₂ words: they are the canonical poetic vocabulary.** GPT-2 always expects "soul" and "heart" in poetry — not because they're syntactically predictable (they're content nouns), but because the training corpus has saturated the model with their poetic co-occurrences.

Compare to function words as a baseline:  
- Function word mean S₂: **−0.956**  
- Content word mean S₂: **+1.018**

That "heart" (−2.81) is far *below* the function word baseline (−0.96) means GPT-2 expects "heart" in poetry MORE than it expects "and" or "the" in relative terms. This is striking.

---

## Key Finding 2: A Gradient From Dead Zone to Live Zone

Sorting poetic clichés by mean S₂ reveals a **gradient of conventionalization**:

**Ultra-expected (mean S₂ < −2.0)**:  
soul, heart, world, tree, hand, door, eyes, sky, sun, man, night

**Semi-expected (−2.0 to −0.5)**:  
light, blood, love, rain, earth, day, life, fire, moon, dark, shadow, wind

**Near-neutral (−0.5 to +1.0)**:  
god, water, flower, rose, dream

**Consistently surprising (mean S₂ > 1.2)**:  
death (+1.22), tears (+1.57), silence (+1.60), star (+2.03), hope (+3.20), ocean (+4.44)

The gradient is not random. The **most expected** words (soul, heart, world) are the MOST conventional symbols of Romantic/Victorian poetry — the words that signal "this is a poem." The **most surprising** words (ocean, hope, silence, star) are emotionally intense but apparently *under-represented* in the poetry GPT-2 trained on relative to how poets actually use them.

**Key paradox:** "silence" and "hope" — universally recognized as poetic themes — are more surprising to GPT-2 than "tree" or "hand." This suggests GPT-2's model of poetry is 19th-century-centric: it has absorbed the "canonical" Romantic-Victorian vocabulary but hasn't fully normalized words that become more prominent in 20th-century poetry.

---

## Key Finding 3: The Anti-Cliché Vocabulary

Filtering for content words that are **consistently and reliably surprising** (mean S₂ > 3.0, std < 3.5, in ≥6 poems):

| Word | Poems | Mean S₂ | Std |
|------|-------|---------|-----|
| everywhere | 7 | 5.13 | 2.99 |
| beneath | 14 | **4.49** | 2.61 |
| stiff | 6 | **4.08** | 1.85 |
| none | 6 | **3.99** | 1.26 |
| fish | 7 | **3.97** | 2.09 |
| having | 7 | **3.67** | 2.38 |
| plain | 8 | **4.96** | 3.02 |
| fast | 7 | **4.71** | 2.62 |
| steady | 7 | **4.49** | 3.28 |
| beyond | 6 | **4.37** | 2.79 |
| close | 6 | **4.19** | 1.95 |

These are not exotic vocabulary items. "Fish," "stiff," "plain," "fast," "none," "close" are ordinary English words — but they are **consistently defamiliarizing** in poetry. GPT-2 never expects them, in any context.

This is a potential empirical lexicon of **anti-clichés**: words that resist conventionalization in the poetic register. Poets like Marianne Moore, William Carlos Williams, and Frank O'Hara — famous for introducing "plain" and "ordinary" vocabulary — are likely drawing on exactly this anti-cliché effect.

The standout case is "none" (mean S₂ 3.99, std 1.25) — the lowest variance of any consistently surprising content word. "None" is *reliably* surprising in poetry, possibly because it negates the very vocabulary GPT-2 expects.

---

## Key Finding 4: Context-Dependent Words (The Ambiguous Middle)

Words with high S₂ variance are those whose surprise value depends heavily on context:

| Word | Poems | Mean S₂ | Std |
|------|-------|---------|-----|
| glass | 12 | 3.83 | **7.78** |
| fresh | 10 | 5.87 | **6.87** |
| broken | 13 | 2.43 | **5.90** |
| above | 14 | 3.49 | **5.96** |
| always | 16 | 1.63 | **5.01** |
| lost | 10 | −0.30 | **5.03** |
| write | 13 | 0.37 | **6.19** |
| coming | 10 | 1.86 | **6.12** |

"Glass," "broken," "always," and "lost" are dual-natured: sometimes they're the expected choice (in a context that established the right semantic field), sometimes they're surprising. These words exist at the boundary of the poetic canon — close enough to be sometimes expected, fresh enough to sometimes surprise.

---

## Key Finding 5: Frequency Does Not Predict Stability

One might expect frequent words to have more stable (lower std) S₂ — the model would have more "practice" expecting them. But Pearson r(frequency, std_S₂) = **−0.092** — essentially zero.

Stability is not driven by frequency but by **semantic constraint**: syntactic function words are stable-low because their role is grammatically determined; "canonical poetry words" (soul, heart) are stable-low because they're culturally over-indexed in training data; "anti-clichés" (fish, none, stiff) are stable-high because they never enter the expected poetic register regardless of local context.

---

## Synthesis: A Three-Tier Model of Poetic Diction

| Tier | Examples | Mean S₂ | Mechanism |
|------|---------|---------|-----------|
| **Dead Zone** | soul, heart, world, eyes, sky | < −1.5 | GPT-2 "poetry vocabulary" = fully expected |
| **Contested Ground** | glass, broken, lost, moon, dark | −0.5 to +2.0 | Context-dependent; ambiguous register |
| **Live Zone** | fish, none, stiff, beneath, beyond | > 3.0 | Never canonized; always defamiliarizes |

The "Dead Zone" words are what a mediocre poet reaches for. The "Live Zone" words are what characterizes Imagism, Objectivism, and contemporary plain-speech poetics. The "Contested Ground" is where most poetry actually lives — negotiating between the familiar and the fresh.

---

## Follow-Up: Poet-Level Cliché Audit

Computing the fraction of each poet's content vocabulary falling in Dead, Contested, and Live Zones reveals striking patterns:

### Freshest Vocabulary (highest Live Zone %)

| Poet | n | Dead% | Live% |
|------|---|-------|-------|
| Francis Thompson | 104 | 9.6% | **19.2%** |
| John Ashbery | 345 | 9.6% | **18.8%** |
| Isaac Watts | 66 | 6.1% | **18.2%** |
| Barbara Guest | 61 | 6.6% | **18.0%** |
| Marianne Moore | 146 | 8.9% | **17.1%** |
| Gerard Manley Hopkins | 313 | 9.9% | **16.0%** |
| Christian Bök | 57 | 3.5% | **15.8%** |
| Robinson Jeffers | 53 | 5.7% | **15.1%** |
| Walt Whitman | 534 | 10.7% | **13.7%** |
| Wallace Stevens | 65 | 3.1% | **13.8%** |

Ashbery, Moore, Hopkins, and Bök are unsurprising — all known for unusual diction. Whitman appears fresher than expected (13.7%), confirming his role in expanding the poetic vocabulary.

### Most Conventional Vocabulary (highest Dead Zone %)

| Poet | n | Dead% | Live% |
|------|---|-------|-------|
| Stefan George (German Symbolist) | 96 | **31.2%** | 5.2% |
| Georg Trakl (German Expressionist) | 80 | **30.0%** | 3.8% |
| Killarney Clary | 58 | **22.4%** | 5.2% |
| Sappho | 69 | **20.3%** | 14.5% |
| George Oppen | 105 | **17.1%** | 2.9% |
| Emily Dickinson | 155 | **12.9%** | 9.7% |
| Pablo Neruda | 75 | **16.0%** | 9.3% |
| Poe | 237 | **12.7%** | 6.8% |

**Key surprises:**
- George and Trakl lead the Dead Zone — but both are in English translation, suggesting a **translation artifact**: translators reach for conventional poetic equivalents.
- **George Oppen** (Objectivist, champion of plain speech) at 17.1% dead zone seems contradictory, but on inspection, Oppen's "plain" vocabulary is precisely the most conventionalized: "world" (20 appearances), "hand," "day," "man" — his plainness is a plain that GPT-2 always expects.
- **Sappho** (20.3% dead, 14.5% live) is unusually bimodal — both the most dead-zone-heavy AND significantly live-zone. Her vocabulary spans extremes.

### The Counter-Conventional Poets: Near-Zero Dead Zone

| Poet | n | Dead% | Live% |
|------|---|-------|-------|
| Edwin Arlington Robinson | 79 | **0.0%** | 12.7% |
| Gertrude Stein | 127 | **1.6%** | 6.3% |
| Hart Crane | 106 | **1.9%** | 9.4% |
| Christian Bök | 57 | **3.5%** | 15.8% |
| Wallace Stevens | 65 | **3.1%** | 13.8% |

Robinson at 0.0% dead zone is remarkable — none of his content vocabulary falls in the cliché zone. Stein's near-zero is explained differently: she uses function words repeatedly but her content words are sparse and unusual. Hart Crane's vocabulary (1.9% dead zone) confirms his status as an anti-conventional modernist.

---

## Suggested Next Steps

1. **Poet-level cliché audit**: For each poet in the corpus, what fraction of their content words fall in Dead Zone vs Live Zone? Hypothesis: Dickinson and Whitman are Dead Zone heavy (they *created* many canonical poetry words); Williams and Moore are Live Zone heavy.

2. **Historical trajectory**: Do Dead Zone words become more common over literary history (clichés accumulate), or does each era introduce new Dead Zone words?

3. **Dead Zone exploitation**: Are there cases where a poet uses a Dead Zone word (like "heart") in a high-S₂ context (mean S₂ > 2.0 for that specific appearance)? These would be cases where the poet *reactivates* a cliché — a rare and interesting event.

4. **Anti-cliché density by era**: Hypothesis: Modernist and Objectivist poetry (Williams, Moore, Oppen) has the highest Live Zone word density; Victorian and Romantic poetry has the highest Dead Zone density.
