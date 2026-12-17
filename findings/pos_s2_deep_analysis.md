# The POS Budget: Part-of-Speech and S₂ Distribution in Poetry

**Date:** 2026-12-17  
**Experiment:** `experiments/pos_s2_deep_analysis.py`  
**Results:** `results/pos_s2_deep_analysis.json`  
**Corpus:** 498 English poems + 4 control prose texts  
**Builds on:** basic syntactic-position finding from `researcher.py` (newly unblocked with NLTK)

---

## Research Question

Which parts of speech carry the most "Straussian weight" in poetry? The basic finding (from the core researcher.py) shows that ADJ > NOUN > VERB in poetry-vs-prose gap. This experiment asks three deeper questions:

1. Does the POS dominance pattern vary by era and form?
2. Is there a "POS budget" — do poets who maximize surprise on content words minimize it on function words, and vice versa?
3. Which specific adjectives and nouns are driving extreme S₂ in each era?

---

## Finding 1: The Content-Function Split Is Near-Universal

| POS | Poetry Avg S₂ | Prose Avg S₂ | Δ S₂ | n (poetry) |
|---|---|---|---|---|
| **ADJ** | **+0.879** | −2.376 | **+3.255** | 4,704 |
| **NOUN** | **+0.788** | −1.854 | **+2.642** | 17,698 |
| **VERB** | **+0.633** | −1.210 | **+1.843** | 8,970 |
| DET | −2.404 | −3.551 | +1.147 | 5,167 |
| PREP | −0.728 | −1.077 | +0.349 | 6,169 |
| **CONJ** | −1.966 | −1.978 | **+0.012** | 1,974 |
| **PUNCT** | −1.817 | −1.793 | **−0.024** | 7,969 |

**The key finding:** Poetic surprise is concentrated in **content words** (ADJ > NOUN > VERB), while **grammatical words** (CONJ, PUNCT) show essentially zero poetry-vs-prose gap. The Straussian gap is a property of *what poets choose to name and qualify*, not of how they link or punctuate.

This is the most important structural finding: poetry's information-theoretic distinctiveness lives almost entirely in its choice of adjectives, nouns, and verbs. The syntactic connective tissue (conjunctions, prepositions, punctuation) is largely indistinguishable from prose.

**Implication for poetic meaning-making:** Poets create surprise through *predication* and *qualification* (choosing unexpected things and their qualities), not through restructuring the grammatical frame.

---

## Finding 2: By Era — Beat Poetry Leads in Adjective Surprise

| Era | ADJ S₂ | NOUN S₂ | VERB S₂ |
|---|---|---|---|
| **Beat** | **+3.219** | +1.957 | +3.371 |
| **Spoken word** | +2.501 | +0.736 | +0.307 |
| **Classical Chinese** | +2.401 | −0.004 | +1.045 |
| **Language poetry** | +2.156 | +0.454 | +0.147 |
| **Latin American** | +1.725 | +0.789 | +1.048 |
| **Ghazal** | +1.606 | +0.214 | +0.358 |
| Victorian | +1.231 | +1.011 | +0.828 |
| Modernist | +1.219 | +0.943 | +1.011 |
| Romantic | +0.745 | +0.615 | +0.926 |
| Contemporary | +1.049 | +0.786 | +0.159 |
| New York School | +0.929 | +0.694 | +0.153 |
| **Song lyrics** | **−0.199** | **−0.087** | **+0.236** |
| **Nursery rhyme** | **−0.673** | **−0.534** | **−0.499** |

**Three surprising inversions:**

**A. Beat poetry leads in adjective surprise** (+3.219), above even the Victorian and Modernist peaks. Ginsberg's "naked", "hungry", "defiant" adjectives appear in highly confident slots (after nouns in catalogue constructions), creating maximal Straussian gaps. The anaphoric catalogue structure of "Howl" and "A Supermarket in California" sets up confident prediction contexts, making each unexpected adjective hit harder.

**B. Classical Chinese haiku has near-zero noun S₂** (−0.004) but very high ADJ S₂ (+2.401). This suggests that in translation, the nouns of classical Chinese poetry are conventional (cherry, moon, crane) but the qualifying adjectives are unexpected. The "surprising thing" in translated Chinese poetry is not what is named but how it is described.

**C. Song lyrics score NEGATIVE S₂ for adjectives and nouns** (−0.199, −0.087). This confirms the intuition that popular song lyrics operate in a register GPT-2 fully understands: the combinations of "you" + "love" + "heart" + "dream" are entirely within GPT-2's training distribution. Song lyrics are informationally *conventional* at the token level, whatever their emotional or structural complexity.

---

## Finding 3: The POS Budget — Content vs. Function Word Tradeoff

The "POS budget" question: do poets who maximize surprise on content words minimize it on function words? 

**Budget gap** = (content-word avg S₂) − (function-word avg S₂)

| Poet | Content S₂ | Function S₂ | Budget Gap |
|---|---|---|---|
| **Allen Ginsberg** | **+3.027** | −2.481 | **+5.508** |
| **Kamau Brathwaite** | +2.710 | −2.562 | **+5.272** |
| **Christian Bök** | +2.400 | −1.949 | **+4.350** |
| Lorine Niedecker | +2.443 | −1.620 | +4.063 |
| Hart Crane | +2.160 | −1.729 | +3.890 |
| Gerard Manley Hopkins | +1.526 | −1.620 | +3.146 |
| Emily Dickinson | +0.914 | −1.478 | +2.392 |
| T.S. Eliot | +0.920 | −1.721 | +2.641 |
| **Lawrence Ferlinghetti** | **+3.326** | **+2.390** | **+0.936** |
| **Marianne Moore** | **+1.919** | **+0.238** | **+1.682** |
| Gertrude Stein | +0.429 | −0.711 | +1.140 |
| John Ashbery | +0.810 | −1.763 | +2.573 |

**The two outliers with POSITIVE function-word S₂:**

**Lawrence Ferlinghetti** (content=+3.326, function=**+2.390**): His function words are as surprising as most poets' content words. This is the information-theoretic signature of his spoken-word colloquial style: in Ferlinghetti, even "and" and "but" and "the" are unexpected, because his syntax breaks convention at every level, not just in noun-phrase or predicate choices.

**Marianne Moore** (content=+1.919, function=**+0.238**): Moore's positive function-word S₂ reflects her notorious use of unexpected prepositions, determiners, and conjunctions in highly unusual syntactic positions. Her famous syllabic verse forces prepositions into slots where verbs or nouns are expected; the grammatical words themselves become the site of deviation.

**The standard pattern** (high content gap, strongly negative function): Most poets concentrate surprise in nouns/adjectives/verbs while keeping grammatical structure conventional. Ginsberg's budget gap (+5.508) is the extreme case of this strategy: maximal content deviation against a maximally conventional function-word frame.

---

## Finding 4: Highest-S₂ Adjectives by Era

Filtering for adjectives appearing ≥2 times and scoring highly (excluding artifact tokens):

| Era | Top High-S₂ Adjectives |
|---|---|
| **Modernist** | "spotlight" (+15.6), "defiant" (+13.0), "submerged" (+6.9), "spun" (+6.8) |
| **Contemporary** | "clean" (+6.5), "real" (+5.5), "early" (+4.8), "strong" (+4.4), "dark" (+4.1) |
| **New York School** | "outside" (+6.1), "green" (+4.5), "secret" (+2.2), "plain" (+1.8) |
| **Biblical** | "mine" (+5.3), "great" (+3.8), "right" (+2.0), "strong" (+0.9) |
| **Prose poetry** | "pet" (+5.9), "daily" (+4.2), "low" (+3.8), "black" (+2.6) |
| **Haiku** | "silent" (+5.0) |
| **Postcolonial** | "neat" (+3.8), "black" (+1.8) |
| **Romantic** | "curious" (+9.0), "warm" (+7.0) |

**The most revealing pattern**: 

The **Modernist** peak adjectives ("spotlight", "defiant", "submerged") are words that exist in a semantic register that GPT-2 would not predict at their positions — specific, visual, physical words in contexts where the model might predict a vague quality adjective.

The **Contemporary** peak adjectives ("clean", "real", "early") are **plain words** that score high S₂ because they appear after sophisticated setups — moments where the model predicts a complex word but the poet installs a simple one. This is the contemporary "plain style" surprise: not an exotic word but an unexpectedly direct one.

The **Biblical** peak adjectives ("mine", "great", "right") reflect the Psalms' structural emphasis: strong declarative possession in slots where adjectives are uncommon.

The **haiku** result (only "silent" qualifying) confirms the spare adjective economy of that form — very few repeated adjectives, but "silent" appearing in contexts where the model expected movement or activity words.

---

## Summary: The POS Hierarchy of Poetic Surprise

**Core law:** Poetry is surprise concentrated in content words, with grammar preserved.

**Era law:** The adjective S₂ gap is highest in Beat, spoken word, and Language poetry; lowest in song lyrics and nursery rhymes. The Romantic era shows *lower* adjective surprise than expected — Keats and Shelley's elevated adjectives ("melancholy", "immortal") were largely within GPT-2's elevated-register predictions for poetic contexts.

**Poet law:** The "POS budget gap" — content S₂ minus function S₂ — is the purest single metric for a poet's information strategy. Ginsberg (+5.5) uses maximally surprising content against maximally predictable grammar. Ferlinghetti (+0.9) surprises everywhere — grammar, noun, verb — with no structural distinction between content and function surprise.

**Implication for the Straussian framework:** The S₂ measure, applied to poetry, is predominantly measuring *what the poet chose to name and describe*, not *how they connected those descriptions*. Future work should probe whether the function-word boundary varies by form (sonnets vs. free verse) or by the pressure of formal constraint.

---

## Suggested Next Steps

1. **Form comparison**: Do formal constraints (sonnet, ghazal) change the POS budget? Sonnets might show higher function-word S₂ because metrical constraint forces unexpected prepositions.
2. **The "clean adjective" hypothesis**: Contemporary plain-style poets (Mary Oliver, Ross Gay) achieve high ADJ S₂ through simple words in complex contexts. Quantify this by comparing ADJ frequency × rarity vs. ADJ S₂.
3. **Verb vs. adjective tradeoff**: Beat poetry shows high S₂ for BOTH verbs (+3.371) and adjectives (+3.219). Do individual poems show a tradeoff (high-verb vs. high-adjective poems)?
4. **The function-word poets**: Profile Ferlinghetti and Moore in detail — which specific function words carry their S₂ load?
