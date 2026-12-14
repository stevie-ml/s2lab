# Era Shadow Lexicons: What GPT-2 Expects at the Moment of Poetic Surprise

**Date:** 2026-12-14  
**Experiment:** `experiments/era_shadow_lexicons.py`  
**Results:** `results/era_shadow_lexicons.json`  
**Corpus:** 510 poems, 11 literary eras (≥6 poems each)  
**Method:** At each high-S2 token (S₂ ≥ 2.5, rank ≥ 50), collect GPT-2's top-5 alternatives. Aggregate by era. Compare shadow distributions to identify what each era *suppresses*.

---

## Research Question

The Straussian gap — the space between GPT-2's expectation and the poet's choice — is the central object of S₂ analysis. But we normally study it from the POET'S side: what did they choose? This experiment studies it from the MODEL'S side: **what did GPT-2 expect, and does that expectation differ systematically by era?**

If Romantic poets suppress archaic function words while Beat poets suppress colloquial vernacular, we can characterize each era not by what it *says* but by what it *refuses to say at the moment of maximum surprise.*

---

## 1. The Universal Shadow Lexicon

Across all eras, GPT-2's top alternatives at high-S₂ moments are overwhelmingly function words:

| Rank | Shadow word | Category |
|------|-------------|----------|
| 1 | the | function |
| 2 | and | function |
| 3 | a | function |
| 4 | in | function |
| 5 | i | pronoun |
| 6 | of | function |
| 7 | to | function |
| 8 | my | pronoun |
| 9 | is | function |
| 10 | that | function |

**The universal shadow is a list of English's most common words.** This confirms the fundamental finding of S₂ analysis: poetic surprise occurs precisely when the model is most confident — and that confidence is overwhelmingly confidence in structural/grammatical tokens, not content words.

Across all eras, **50–60% of shadow vocabulary** consists of function words. Poetry systematically refuses to be grammatically predictable at its most surprising moments.

---

## 2. S₂ Rate and Function-Shadow Rate by Era

| Era | Poems | S₂ Rate | Function Shadow % |
|-----|-------|---------|-------------------|
| **Beat** | 8 | **27.51%** | 53.3% |
| Modernist | 33 | 21.11% | 59.4% |
| Victorian | 37 | 19.00% | 56.6% |
| Confessional | 8 | 18.99% | 56.0% |
| Imagist | 8 | 17.92% | **45.3%** |
| Romantic | 25 | 17.75% | 59.7% |
| 19th Century | 26 | 17.68% | 53.7% |
| Harlem Renaissance | 8 | 17.59% | 59.0% |
| Contemporary | 25 | 16.86% | 54.1% |
| New York School | 26 | 15.00% | 56.8% |
| **Language Poetry** | 6 | **14.78%** | **50.4%** |

### Key Finding 1: Beat Poetry Surprises Most Frequently (27.5%)

Beat poetry has an S₂ rate nearly **double** that of Language Poetry (14.78%). Despite Beat poetry's reputation for accessibility and vernacular speech, it surprises GPT-2 at almost every 4th token. This paradox resolves when we examine what Beat poets are suppressing: the model expects standard declarative syntax ("the", "and", "I") and Beat poets refuse it via catalog, juxtaposition, and register collision.

### Key Finding 2: Language Poetry Surprises Least Often — but Differently

Language Poetry's low S₂ rate (14.78%) is the inverse of what most readers would expect from the most formally radical movement. The explanation: Language Poetry works at the **surface-level syntactic layer** precisely where GPT-2 excels. By foregrounding grammar over semantics, Language Poetry *satisfies* GPT-2's structural expectations even as it confounds human readers. When it does surprise, it suppresses content words (not function words): **50.4% function shadow**, the lowest of any era.

### Key Finding 3: The Function Shadow Rate Separates Two Regimes

- **High function-shadow eras** (Romantic 59.7%, Modernist 59.4%, Harlem Renaissance 59.0%): these eras surprise at the *grammatical* level — the model expected a structural token and the poet chose an unexpected one. Their surprises are architecturally transgressive.
- **Low function-shadow eras** (Imagist 45.3%, Language Poetry 50.4%): these eras surprise at the *content* level — the model expected a content word and the poet chose an unexpected one. Their surprises are semantically transgressive.

---

## 3. Era Divergence: What Each Era Over-Represents in Its Shadow

The most revealing analysis: for each era, which shadow words appear *more often* than the cross-era baseline? This tells us what GPT-2 *specifically predicts for that era's stylistic context* but doesn't get:

| Era | Over-represented in shadow (ratio vs baseline) | Interpretation |
|-----|------------------------------------------------|----------------|
| Romantic | thou (3.47×), thy (3.34×), o (3.23×) | GPT-2 "learns" archaic register, then the poet refuses to continue it |
| Victorian | green (2.7×), sea (1.54×), come (1.96×) | Model expects nature/imperative, poet departs |
| 19th Century | captain (7.2×), heart (2.5×), man (2.32×) | Whitman-driven motif shadow — model predicts the catalog |
| Modernist | water (2.37×), light (2.29×), good (2.90×) | Imagistic vocabulary as the modernist "expected" register |
| **Imagist** | flowers (6.05×), air (5.75×), sky (4.66×), love (4.42×) | Paradoxically, Imagists suppress *the very vocabulary most associated with them* |
| **Confessional** | black (6.15×), white (5.09×), hands (4.43×) | Color + body vocabulary as confessional's shadow |
| Beat | house (5.18×), sky (3.5×), your (3.91×) | Domestic/apostrophic shadow — model expects direct address |
| Contemporary | people (3.86×), first (2.25×), hand (1.84×) | Civic/ordinal vocabulary as contemporary's shadow |
| **Harlem Renaissance** | him (7.76×), make (4.89×), water (3.62×) | Third-person masculine + imperative shadow |
| **New York School** | new (3.64×), 'm (2.69×), at (2.66×), am (2.41×) | First-person present + locative as NYS's shadow |
| **Language Poetry** | same (9.8×), people (7.22×), thing (6.53×), only (5.71×) | Abstract meta-vocabulary as the Language Poetry shadow |

---

## 4. The Imagist Paradox: Suppressing Your Own Vocabulary

The most striking finding: **Imagist poetry suppresses its own characteristic vocabulary.** At high-S₂ moments in Imagist poems, GPT-2 expects `flowers` (6×), `air` (5.75×), `sky` (4.66×), `love` (4.42×) — the very words that define Imagism. The poets then refuse to deliver them.

This reveals a structural feature of Imagist composition: the **setup uses Imagist vocabulary** to prime expectation, then the **surprise token departs** from it. The natural world functions as a *trap* — GPT-2 (and the reader) expects more flowers, more air, more light — and the poet pivots. Imagism's most surprising moments are its anti-imagist moments.

---

## 5. What Each Era Actually Chooses at High-S₂ Moments

Compare the shadow (expected) to the actual (chosen):

| Era | Shadow top-5 | Actual chosen top-5 |
|-----|-------------|---------------------|
| Romantic | the, and, a, in, of | and, o, on, what, did |
| Victorian | the, and, a, i, in | and, —, of, fresh, down |
| 19th Century | the, and, i, a, in | —, for, but, while, my |
| Modernist | the, and, a, in, of | —, and, of, through, upon |
| Imagist | the, a, and, i, my | pattern, dead, slack, beats, against |
| Confessional | the, and, a, i, in | my, heavy, gray, brave, year |
| Beat | the, and, i, a, to | to, looking, angry, shopping, above |
| Contemporary | the, and, a, in, i | she, i, my, among, this |
| Harlem Ren. | the, and, a, that, in | and, like, or, deferred, dry |
| New York School | the, a, and, i, it | survey, one, thunder, painting, of |
| Language Poetry | the, it, a, and, i | time, surface, pause, rose, yellow |

**The gap between shadow and actual** is the Straussian gap incarnate:
- **Beat** goes from "the/and/i" (expected) to "looking/angry/shopping" (actual) — vernacular present-tense gerunds
- **Language Poetry** goes from "the/it/a" to "surface/pause/greeting" — metalinguistic nouns
- **Confessional** goes from "the/and/a" to "heavy/gray/brave" — emotional-somatic adjectives
- **Imagist** goes from "the/a/and" to "pattern/dead/slack/beats" — concrete-kinetic terms

Each era has a **characteristic lexical register of surprise** — a signature departure from the structural baseline.

---

## 6. The Harlem Renaissance: Third-Person Masculine and the Politics of Shadow

Harlem Renaissance poetry over-represents `him` (7.76×) and `make` (4.89×) in its shadow, while under-representing `to` (0.47×) and `my` (0.49×). 

Interpretation: HRR poems frequently invoke third-person male subjects in ways that build GPT-2's expectation toward more `him` continuations — then pivot. The poet refuses the passive/continued-object construction GPT-2 predicted and pivots to action, negation, or direct address. The shadow's third-person masculine is exactly what the poetry refuses to consolidate — opting instead for collective agency, lyricism, or direct challenge.

---

## 7. The Language Poetry Anti-Climax

Language Poetry's dominant shadow words — `same` (9.8×), `people` (7.22×), `thing` (6.53×), `only` (5.71×) — form an **abstract meta-vocabulary**. These are the words that describe discourse *about* language rather than language *about* the world. 

When Language Poetry surprises, GPT-2 expected more abstraction, more self-reference, more metalinguistic markers — and the poet pivoted to something more concrete (`time`, `surface`, `pause`, `rose`, `yellow`). The movement's high-S₂ moments represent a **retreat into the concrete** from an over-established abstract frame. This inverts the common perception of Language Poetry as difficult/abstract; at its most surprising, it reaches for sensory particularity.

---

## Summary: The Era Shadow Taxonomy

| Era | Primary surprise type | Characteristic shadow | Characteristic actual |
|-----|----------------------|-----------------------|-----------------------|
| Romantic | Archaic→Modern | thou/thy/o | concrete action verbs |
| Victorian | Expected nature | green/sea | punctuation/deixis |
| Modernist | Imagistic setup | water/light | prepositions/directions |
| Imagist | Anti-imagist pivot | flowers/sky/air | kinetic adjectives |
| Confessional | Structural departure | the/and/have | somatic adjectives |
| Beat | Syntactic refusal | the/and/i | gerunds/vernacular |
| Harlem Ren. | Agency pivot | him/make | collective/ironic |
| New York School | Present-tense refusal | 'm/am/can | proper nouns/surveys |
| Language | Concrete pivot | same/people/thing | sensory particulars |

---

## Suggested Next Steps

1. **Shadow similarity matrix**: Which pairs of eras have the most similar shadow lexicons (cosine similarity of shadow frequency vectors)? This would reveal hidden kinships in what movements collectively refused.

2. **Diachronic shadow shift**: Within a single movement (e.g., confessional poetry from 1950–1975), does the shadow vocabulary change over time? Do later poets suppress different things than earlier ones?

3. **Individual poet shadow fingerprints**: Within each era, do individual poets have distinctive shadow signatures (what they specifically suppress), or is the shadow homogeneous within an era?

4. **The productive shadow**: Are shadow words that appear in the top-100 most-common English words "structural" suppressions, while rare shadow words are "semantic" suppressions? Mapping this could reveal which eras work at which level of the grammar-semantics axis.
