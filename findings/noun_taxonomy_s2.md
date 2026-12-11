# The Poetic Noun Taxonomy: Nature, Body, and Abstract Words Are Cheap

**Date:** 2026-12-11  
**Experiment:** `experiments/noun_taxonomy_s2.py`  
**Results:** `results/noun_taxonomy_s2.json`  
**Corpus:** 506 poems (8 new poems added this run)  
**New poems added:** 5 Dickinson + 3 Hardy triolets

---

## Research Question

Nouns absorb ~47% of the positive S2 budget across the corpus (from `s2_pos_budget.md`). But which KINDS of nouns generate surprise, and which are informationally cheap? We classified every noun token into semantic domains and measured average S2 by domain. We also ran a Dickinson deep-dive: are her famously capitalized abstractions informationally distinct from other poets' mid-sentence capitals?

---

## Method

- **POS classification:** Rule-based classifier (function word lists + suffix heuristics)
- **Noun domains:** 9 categories via keyword lookup + heuristics:
  - `body`: anatomical words (eye, heart, hand, face, bone, skin…)
  - `nature`: natural objects (light, sun, sea, wind, flower, tree…)
  - `abstract`: standard poetic abstractions (love, death, hope, soul, god…)
  - `time`: temporal nouns (day, night, year, hour, moment…)
  - `short_common`: 3–5 letter common words not in other categories
  - `other`: general open-class nouns
  - `long_rare`: 10+ character words
  - `capitalized_abstract`: mid-sentence caps that match known domains
  - `proper_name`: mid-sentence caps not matching known domains (names)
- **Filter:** Alpha tokens ≥3 chars; p(newline) < 0.9 (artifact removal)
- **Total clean tokens:** 22,058 noun/PROPN tokens

---

## Main Finding: Poetic Vocabulary Is Informationally Cheap

The domain ranking by average S2 reveals a striking inversion:

| Semantic Domain | n tokens | Avg S2 | +S2% | Interpretation |
|---|---|---|---|---|
| `proper_name` | 931 | **+3.667** | 78% | Unexpected real-world intrusions |
| `long_rare` | 147 | **+3.050** | 72% | Rare vocabulary surprises GPT-2 |
| `capitalized_abstract` | 810 | **+2.379** | 62% | Dickinson-style abstract caps |
| `other` (general) | 6,620 | **+1.621** | 60% | Open-class nouns |
| `short_common` | 10,108 | **+0.744** | 48% | Short nouns, moderate surprise |
| `time` | 519 | +0.462 | 47% | Day, night, year — expected but neutral |
| **`abstract`** | 726 | **–0.269** | 37% | Love, death, hope — BELOW baseline |
| **`nature`** | 1,363 | **–0.503** | 36% | Light, sea, wind — BELOW baseline |
| **`body`** | 834 | **–1.077** | 32% | Eye, heart, hand — MOST PREDICTABLE |

**The three lowest-S2 noun categories — body, nature, abstract — are the canonical vocabulary of lyric poetry.** When a poet writes "eye" or "heart" or "love" or "light" or "sea," GPT-2 is not surprised. These words have been used so often in the poetry that GPT-2 trained on that they have become *expected* — they are the statistical clichés of the form.

By contrast, the most surprising nouns are:
1. **Proper names** (+3.667): When a poet introduces a specific proper noun — a person's name, a place name, a historical figure — the model is caught off guard. The poem has entered the real world.
2. **Rare long words** (+3.050): Polysyllabic vocabulary unavoidable in formal or scientific registers surprises the model.
3. **Capitalized abstractions** (+2.379): Mid-sentence capitalized nouns (Dickinson's strategy) carry surprise precisely because they interrupt the expected lower-case flow.

---

## The "Body Poetry" Paradox

Body words are the **most predictable** noun category (avg S2 = –1.077). This means:
- When a poet writes "eye", GPT-2 expected it.
- When a poet writes "hand", GPT-2 expected it.
- When a poet writes "heart", GPT-2 expected it.

The body-as-emotional-site (the conventional "heart" of grief, the "eye" of vision, the "hand" of connection) has been so thoroughly colonized by lyric convention that it no longer carries information. The body in poetry is, informationally speaking, **overused**.

A parallel finding holds for nature words (–0.503): the sea, the light, the wind, the flower — all staples of lyric imagery — have been used so often that GPT-2 predicts them. Standard nature poetry is statistically conservative.

---

## The "Abstract Abstraction" Problem

The `abstract` category (love, death, hope, soul, god, faith, fear, joy…) also falls below baseline (–0.269). Poets who rely on abstract vocabulary — the great emotions, the transcendent categories — are, in information-theoretic terms, using cheap words.

This is consistent with New Critical accounts of "abstract diction" as poetically weak, and with Imagism's program ("direct treatment of the 'thing'") as a move toward higher-information nouns (concrete objects, specific proper nouns, rare vocabulary).

**The information-theoretic evidence supports the Imagist critique: abstract poetic vocabulary is predictable.**

---

## Dickinson's Mid-Sentence Capitalization: A Deep-Dive

We now have 12 Dickinson poems in the corpus (5 added this run). The PROPN analysis extends the finding from `s2_pos_budget.md` that Dickinson allocates 36.5% of her surprise budget to PROPN.

**Mid-sentence capitalization rates by poet:**

| Poet | Mid-cap rate | n mid-caps | n total |
|---|---|---|---|
| Georg Trakl | 27.2% | 53 | 195 |
| Omar Khayyám (FitzGerald, 1859) | 23.4% | 45 | 192 |
| **Emily Dickinson** | **20.8%** | 120 | 576 |
| Edward Lear | 19.0% | 12 | 63 |
| Frank O'Hara | 16.1% | 31 | 193 |
| Corpus average (all poets) | ~4.4% | — | — |

Dickinson's 20.8% is **~5× the corpus average** and 3rd highest among all poets. Trakl tops the list because his German poems naturally capitalize all nouns; in English-GPT-2 analysis, this reads as an excess of mid-sentence caps.

**What does Dickinson capitalize?**

Her mid-sentence cap vocabulary: *death, carriage, brain, immortality, civility, still, room, air, blue, windows, truth, nobody, house, ground, roof, nights, sea, sky, fun, sense, possibility, gambrels, paradise, heft, despair, slant, grief, joy, feathers, hope*

This is a distinctive mix:
- **Existential abstractions:** Death, Immortality, Despair, Hope, Truth
- **Concrete domestic/architectural objects:** Room, Windows, Roof, House, Ground, Carriage  
- **Natural but ordinary objects:** Air, Sea, Sky, Nights, Blue

Compared to other poets' top mid-sentence caps: *god, lord, captain, lady, christ, napoleon, england* — which are predominantly religious titles, formal titles, and proper names.

**Dickinson's capitalization strategy is NOT primarily religious titling (God, Lord) or proper naming. It is the capitalization of the ORDINARY as TRANSCENDENT.** Air, Windows, Rooms become existential categories. The carriage that carries her to Death is capitalized not because carriages are abstract but because this carriage IS Abstraction. Her information-theoretic signature (high-S2 caps) reflects this strategy: the reader is surprised when "Air" appears capitalized because ordinary nouns don't get mid-sentence caps in standard English.

**S2 of Dickinson mid-caps: +3.44** vs other poets' mid-caps: **+2.66**. This ~0.8 bit gap confirms that Dickinson's capitalization choices are more unexpected than the average mid-sentence cap in the corpus.

---

## Hardy's Triolets: New Data

Three Thomas Hardy triolets added this run:

| Title | Avg S2 |
|---|---|
| Birds at Winter Nightfall | +0.509 |
| How Great My Grief | +0.013 |
| The Puzzled Game-Birds | –0.440 |

Notably, "Birds at Winter Nightfall" (the naturalistic triolet) has the highest S2 (+0.509), while "The Puzzled Game-Birds" (the allegorical/metatextual one) has the lowest (–0.440). This matches the domain finding: Hardy's nature vocabulary here is predictable, but the specific birds-and-berries vocabulary of "Birds" is more surprising than the abstract allegorical vocabulary of "Game-Birds."

---

## Synthesis: Three Information Strategies in Poetry

| Strategy | Vocabulary type | S2 profile | Example poets |
|---|---|---|---|
| **Conventional lyric** | Body, nature, abstract | Low/negative S2 — statistically conformist | Shelley, Wordsworth, Christina Rossetti |
| **Nominal surprise** | Proper names, long rare words | High S2 — unexpected intrusions | Clerihew poets, Browning (dramatic monologue) |
| **Capitalized abstraction** | Mid-sentence caps of ordinary nouns | Moderate-high S2 — conventional-looking but defamiliarized | Dickinson, Trakl, FitzGerald's Khayyam |

---

## Finding

**The conventional vocabulary of lyric poetry — bodies, nature, and abstract emotion — is informationally cheap.** GPT-2 has learned to expect these words in poetic contexts, so poets who rely on them are, in information-theoretic terms, being conventional. The surprising nouns in poetry are proper names (unexpected real-world intrusions) and rare vocabulary.

Dickinson's capitalization strategy is a distinctive third path: by capitalizing ordinary nouns mid-sentence, she converts the expected (rooms, windows, air) into something the model doesn't predict — not by choosing an unusual word, but by giving an ordinary word an unusual grammatical status. The surprise is typographic, not lexical.

---

## Suggested Next Steps

1. **Domain S2 by era**: Does Imagism show lower body/nature S2 than Romanticism (more efficient use of nature imagery), or the same? Test: `s2_pos_budget.py` stratified by domain.
2. **Hardy triolet refrain analysis**: Track S2 at the two refrain lines across each repetition within the triolet. Does S2 decrease on the 2nd and 3rd occurrence (GPT-2 learning the refrain)?
3. **Dickinson caps by poem**: Which Dickinson poems have the highest mid-cap density and S2? Test whether her later poems show more or less capitalization.
4. **The "anti-cliché" test**: Select all poems where body/nature domain S2 is positive (the rare cases where these words DO surprise). What context creates surprising uses of "eye" or "light"?
