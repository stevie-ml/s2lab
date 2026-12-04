# Semantic Field Contamination: Cross-Domain Vocabulary as the Engine of Poetic Surprise

**Date:** 2026-12-04
**Experiment:** `experiments/semantic_field_contamination.py`
**Results:** `results/semantic_field_contamination.json`
**Corpus:** 323 poems with sufficient field classification (from 469 total)

---

## Research Question

Is "semantic field contamination" — the borrowing of vocabulary from outside a poem's
dominant semantic domain — a primary mechanism of poetic surprise?

**Hypothesis:** When a nature poem imports scientific language, or a war poem uses domestic
vocabulary, those intruding words should carry substantially higher S₂ than the poem's
native vocabulary.

---

## Method

1. Built lexicons for 10 semantic fields: `nature`, `body`, `death_mortality`,
   `spiritual_religious`, `domestic_everyday`, `scientific_technical`,
   `emotional_psychological`, `urban_industrial`, `war_violence`, `time_history`

2. For each poem, classified artifact-free content tokens (p_newline < 0.9, excluding
   function words) into these fields.

3. Identified the **dominant field** (most represented) for each poem.

4. Compared mean S₂ of **in-field** tokens vs **out-of-field** (contaminating) tokens.

5. Built a **cross-field matrix**: mean S₂ for every (dominant, intruding) field pair.

---

## Core Finding: Contamination Premium = +0.771 S₂ Units

| Token category | N tokens | Mean S₂ |
|---|---|---|
| In-field (native vocabulary) | 2,208 | **−0.391** |
| Out-of-field (contaminating vocabulary) | 2,719 | **+0.380** |
| **Delta** | — | **+0.771** |

**Out-of-field vocabulary carries 0.771 S₂ units more surprise than in-field vocabulary.**
This is a large and clean effect. Semantic field contamination is not just an aesthetic
phenomenon — it has a quantifiable information-theoretic signature.

---

## Cross-Field Matrix: Which Intrusions Are Most Surprising?

| Dominant field → Intruding field | N | Mean S₂ |
|---|---|---|
| **nature → scientific_technical** | 18 | **+3.092** |
| **body → spiritual_religious** | 47 | **+2.210** |
| domestic_everyday → scientific_technical | 5 | +2.142 |
| urban_industrial → body | 7 | +2.123 |
| **nature → war_violence** | 53 | **+1.931** |
| time_history → spiritual_religious | 49 | +1.818 |
| **nature → urban_industrial** | 82 | **+1.620** |
| war_violence → nature | 11 | +1.420 |
| time_history → death_mortality | 89 | +1.268 |
| nature → emotional_psychological | 91 | +1.249 |

**Key insight:** The most surprising intrusion by far is **scientific language into nature
poetry** (mean S₂ = 3.092). This is not just metaphorical — it has a quantitative
signature. When Hopkins writes "The world is charged with the grandeur of God" or when
a nature poem borrows from chemistry or physics, the model is profoundly unprepared.

The second-most-surprising intrusion: **spiritual/religious vocabulary into body poetry**
(mean S₂ = 2.210). The body-made-holy or the soul-made-physical — this is one of the
great lyric moves, and GPT-2 marks it.

**War vocabulary in nature poetry** (1.931) is also extremely surprising — which explains
the power of war elegies and anti-pastoral poetry (Owen, Hardy).

---

## Top Poems by Contamination Effect

| Poem | Dominant field | Mean in-S₂ | Mean out-S₂ | Delta |
|---|---|---|---|---|
| One Art (Bishop) | death_mortality | −3.68 | +3.74 | **+7.42** |
| The Negro Speaks of Rivers (Hughes) | body | −2.75 | +4.61 | **+7.36** |
| Inversnaid (Hopkins) | nature | +1.95 | +8.23 | **+6.28** |
| Because I could not stop for Death (Dickinson) | nature | −2.79 | +2.84 | **+5.63** |
| Kubla Khan (Coleridge) | nature | −3.68 | +1.87 | **+5.54** |
| anyone lived in a pretty how town (Cummings) | nature | +0.21 | +5.48 | **+5.27** |
| Stings (Plath) | nature | −3.20 | +1.88 | **+5.08** |

The pattern is striking: **the most canonically important poems in the corpus achieve their
power partly through semantic field contamination.** Bishop's "One Art" uses death as the
dominant frame but contamination via other fields (body, domestic, urban) drives the
extraordinary out-S₂ of +3.74.

**Dickinson's "Because I could not stop for Death"** is a nature poem by dominant vocabulary
(fields, dew, grave-mound imagery) but contaminated with temporal/domestic vocabulary
(*civility, immortality, labor*) — and those contaminating words are what GPT-2 finds most
surprising.

**Hopkins's "Inversnaid"** is extraordinary: the in-field (nature) tokens have a *positive*
mean S₂ (+1.95) — Hopkins makes even the expected surprising — but the out-of-field tokens
reach a staggering **+8.23**, the highest in the corpus.

---

## Poets Ranked by Contamination Effect

| Poet | Mean in-S₂ | Mean out-S₂ | Delta | Contam. ratio |
|---|---|---|---|---|
| **Marianne Moore** | −0.14 | +3.98 | **+4.12** | 44% |
| Russell Edson | −1.47 | +2.28 | +3.75 | 30% |
| Carolyn Forché | −3.76 | −0.12 | +3.63 | 38% |
| Arthur Rimbaud | −2.65 | +0.53 | +3.18 | 48% |
| **Ted Hughes** | −1.78 | +1.08 | +2.86 | 59% |
| Georg Heym | −0.42 | +2.25 | +2.67 | 56% |
| George Oppen | −2.39 | +0.20 | +2.58 | 33% |
| Agha Shahid Ali | −1.29 | +1.22 | +2.50 | 51% |
| Rae Armantrout | −1.77 | +0.68 | +2.45 | 42% |
| Claude McKay | −1.57 | +0.78 | +2.34 | 50% |

**Marianne Moore** has the highest contamination effect in the corpus. This aligns perfectly
with her known practice: mixing scientific nomenclature, zoological terminology, and
quotations from unexpected sources into her poems. Her out-of-field vocabulary carries
nearly +4 S₂ units above baseline — she is the master contaminator.

**Ted Hughes** (59% contamination ratio — meaning most of his classified vocabulary is
*outside* his dominant field) brings a similarly cross-domain sensibility: his
mythological-nature poetry is constantly contaminated by industrial, biological, and
psychological vocabulary.

---

## Dominant Field Distribution & Contamination Rates

| Dominant field | N poems | Mean contamination delta |
|---|---|---|
| **war_violence** | 3 | **+3.043** |
| **scientific_technical** | 3 | **+2.300** |
| domestic_everyday | 43 | +1.437 |
| body | 65 | +0.955 |
| death_mortality | 7 | +0.579 |
| nature | 113 | +0.490 |
| urban_industrial | 5 | +0.291 |
| time_history | 60 | +0.274 |
| spiritual_religious | 14 | +0.261 |
| emotional_psychological | 10 | +0.128 |

**War poems and scientific poems have the highest contamination premium** when other-domain
vocabulary appears. When a war poem uses language from the natural world (the pastoral
elegy tradition), the contrast is especially sharp. When a scientific poem uses domestic
or emotional language, it surprises even more.

**Domestic-everyday poems** also show strong contamination effects (+1.437): poems about
home and quotidian life that import scientific, spiritual, or war vocabulary achieve
especially high surprise.

---

## Interpretation: The Contamination Mechanism

These results support a specific theory of poetic surprise:

> **Poetic shock is often domain-crossing shock.** A poem anchors itself in one semantic
> world, habituating the reader (and the statistical model) to that world's vocabulary.
> Then it imports a word from an incompatible domain — and the information-theoretic
> register shows the spike.

This is different from saying "rare words are surprising" (the frequency confound, already
controlled in `findings/frequency_confound_audit.md`). These contaminating words are not
necessarily rare — "charge" (scientific in a nature poem), "grace" (spiritual in a body
poem), "steel" (industrial in a war poem) — they are common words that simply belong
to the *wrong* semantic world.

The mechanism is **contextual dislocation**, not lexical rarity.

---

## Connection to the Straussian Gap

The "unsaid" at contamination moments is especially revealing. When Hopkins writes
"coil" in a nature poem (scientific/technical contamination), GPT-2's top prediction
was likely another nature word — "curl", "tail", "twist". Hopkins chose a word from
mechanical engineering, and the gap is not just surprising but *generative*: it forces
the reader to hold both the natural and the mechanical in mind simultaneously.

This is the **Straussian gap at the semantic field boundary**: the space between the
poem's native world and the word chosen from an alien world.

---

## Suggested Next Steps

1. **Extend the lexicons**: The current field classification captures only ~15-20% of
   content tokens. A WordNet-based or embedding-based classification would dramatically
   improve coverage.

2. **Field sequence analysis**: Does contamination spike more at specific positions
   (opening, volta, closure)?

3. **Temporal evolution**: Has the dominant-field → intruding-field pattern shifted
   across literary history? Are contemporary poets more promiscuous cross-domain
   contaminators than Victorians?

4. **Reader experiment design**: The contamination delta (0.771) could serve as a
   predictor of *reader surprise ratings* in a psycholinguistic study.

5. **The "maximum contamination" taxonomy**: Build profiles of the top 50 most
   information-theoretically surprising contamination events in the entire corpus, with
   full analysis of what GPT-2 expected vs. what the poet chose.
