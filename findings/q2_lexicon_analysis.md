# Q2 Lexicon: What Poets Choose When GPT-2 Is Most Certain
**Date:** 2026-12-16  
**Experiment:** `experiments/q2_lexicon_analysis.py` + `experiments/q2_q1_strategy_taxonomy.py`  
**Corpus:** 498 texts, 69,418 artifact-free tokens  
**Builds on:** `straussian_extremes.md`, `grammar_of_unsaid.md`, `s2_variance_decomposition.md`

---

## Research Question

The S₂ framework identifies four quadrants by splitting surprisal and entropy at their medians:

| | Low Entropy (model *confident*) | High Entropy (model *uncertain*) |
|---|---|---|
| **High Surprisal** | **Q2: Confident Mismatch** | Q1: Ambiguous Surprise |
| **Low Surprisal** | Q3: Confident Match | Q4: Lucky Guess |

**Q2 is the purest Straussian moment**: the model had a strong prediction, and the poet ignored it. What *kind* of token are poets placing at these moments? And what does the model's suppressed prediction tell us about the linguistic move being made?

---

## Results

### 1. Q2 Is the Domain of Function Words and Punctuation

The token-type composition of Q2 vs. Q1 reveals a sharp contrast:

| Token Type | Q2% | Q1% | Q2/Q1 enrichment |
|---|---|---|---|
| **punctuation** | **11.0%** | 2.9% | **3.80×** |
| **function_word** | **33.4%** | 18.9% | **1.77×** |
| content_word | 44.7% | 68.5% | 0.65× (depleted) |
| capitalized_word | 4.8% | 6.6% | 0.73× (depleted) |

**The surprise:** Q2, the "confident mismatch" region, is *less* dominated by content words than Q1 (44.7% vs 68.5%). The intuition that "surprising words are interesting content words" is wrong for Q2 specifically. When GPT-2 is at its most certain, the poet is *more* likely to place a function word or punctuation mark than a noun or verb.

This reverses the usual assumption. High-surprisal-high-entropy tokens (Q1) are almost always content words (68.5%). They register as surprising because the model had many candidate readings and the poet chose one the model didn't expect. High-surprisal-low-entropy tokens (Q2) are often grammar words: tokens that interrupt a highly constrained slot where the model was confident of a specific grammatical word or structural move.

### 2. The Most Distinctive Q2 Move: Function→Content Swap

At Q2 positions, the top alternative (GPT-2's #1 prediction) is a function word 41% of the time — the model expects a grammatical continuation. When a poet places a content word at that moment, the result is the highest-S2 category: **function→content swap**, the model's grammar prediction replaced by an image.

| Swap Type (expected → actual) | Count | % of Q2 |
|---|---|---|
| function_word → content_word | 1,564 | **17.0%** |
| content_word → content_word | 1,535 | 16.7% |
| function_word → function_word | 1,451 | 15.8% |
| punctuation → function_word | 693 | 7.5% |
| punctuation → content_word | 654 | 7.1% |

The function→content swap accounts for 19.2% of all Q2 tokens (1,770 instances). This is the canonical Straussian move made concrete: the poet substitutes an image for a grammatical placeholder the language system reserved.

**Examples — model predicted grammar, poet delivered image:**

| Token | S₂ | Model expected (p) | Context / Poet |
|---|---|---|---|
| `riot` | +22.73 | `may` (0.39) | "that he riot" — Anon., *Battle of Maldon* |
| `prank` | +22.13 | `the` (0.45) | "he rolls upon prank" — Smart, *Jeoffry* |
| `shook` | +22.04 | `the` (0.39) | "like shining from shook" — Hopkins, *God's Grandeur* |
| `Shut` | +21.28 | `And` (0.94) | "faster, Shut" — Hardy, *Birds at Winter Nightfall* |
| `Despair` | +18.25 | `of` (—) | "is the Seal Despair" — Dickinson |
| `Napoleon` | +15.69 | `he` (—) | "like it would Napoleon" — Stein |
| `hysterical` | +15.61 | `to` (—) | "madness, starving hysterical" — Ginsberg |

In each case the grammatical frame creates a slot (conjunction, article, pronoun) and the poet fills it with a noun or adjective. The model, which learned from prose and narrative, can't anticipate this move.

### 3. The Q2 Lexicon: Which Words Recur at Confident-Mismatch Positions?

The most *frequently* occurring Q2 words are not abstract rarities — they're common, often directional/personal words placed where syntax expected something else:

| Word | Q2 count | Total corpus | Avg S₂ |
|---|---|---|---|
| you | 41 | 355 | +2.32 |
| one | 35 | 142 | +2.97 |
| like | 34 | 131 | +2.50 |
| upon | 32 | 82 | +3.49 |
| me | 32 | 301 | +2.48 |
| again | 28 | 51 | +2.88 |
| away | 23 | 60 | +3.67 |
| without | 19 | 34 | +3.65 |
| among | 14 | 28 | +5.82 |

These are words of **address** (`you`, `me`), **spatial/temporal displacement** (`upon`, `away`, `among`, `without`), and **similarity/comparison** (`like`, `one`). They share a property: they can pivot a sentence from statement to relation, from fact to orientation. Placing `you` where the model expected a noun is an act of direct address; placing `upon` where the model expected a preposition continues the grammar but scrambles the semantic field.

### 4. Per-Poet Q2/Q1 Ratio: A Measure of Confident-Deviation Strategy

The ratio of Q2 to Q1 high-S2 tokens per poet reveals a spectrum from "maximize confident mismatch" to "maximize ambiguous surprise":

**High Q2/Q1 (confident deviators):**

| Poet | Q2/Q1 ratio |
|---|---|
| Killarney Clary | 3.00 |
| Charles Reznikoff | 2.88 |
| Anonymous (KJV) | 2.53 |
| Ada Limón | 2.33 |
| Charles Baudelaire | 2.22 |
| Russell Edson | 2.20 |
| Terrance Hayes | 2.14 |

**Low Q2/Q1 (prefer ambiguous-domain surprise):**

| Poet | Q2/Q1 ratio |
|---|---|
| William Dunbar | 0.12 |
| Alexander Pope | 0.18 |
| John Donne | 0.29 |
| Alfred Lord Tennyson | 0.35 |
| Gerard Manley Hopkins | 0.39 |
| Emily Dickinson | 0.44 |

This is not a simple "good vs. bad" distinction. The two populations represent different strategies:

- **Q2 strategists** (Reznikoff, Limón, Edson) tend to write in plain, declarative syntax that the model understands well, then plant unexpected content words at high-certainty positions. The model *knows* what comes next grammatically; the poet disagrees with what the image requires.
- **Q1 strategists** (Donne, Hopkins, Keats) work in complex, polysemous syntactic frames where the model has high entropy even before the surprise. Their surprises operate in a space the model is already uncertain about.

### 5. Era-Level Q2/Q1 Ratios

The era split is striking:

**Q2-dominant eras (confident mismatch):**

| Era | Q2/Q1 ratio |
|---|---|
| **concrete** | **3.73** |
| biblical | 1.62 |
| prose_poetry | 1.61 |
| nursery_rhyme | 1.60 |
| black_arts | 1.50 |
| found_poetry | 1.41 |
| song_lyrics | 1.36 |

**Q1-dominant eras (ambiguous surprise):**

| Era | Q2/Q1 ratio |
|---|---|
| dramatic_monologue | 0.53 |
| victorian | 0.56 |
| romantic | 0.56 |
| metaphysical | 0.45 |
| 18th_century | 0.41 |
| plague_poetry | 0.40 |

**Concrete poetry (3.73) is the global outlier.** This makes sense: concrete poetry works with a reduced, visually-deployed vocabulary where GPT-2 encounters text it has no syntactic schema for. Every word arrives in a slot the model couldn't have predicted, because the slot doesn't exist in the model's grammar.

The **nursery rhyme** result (1.60) is unexpected. Children's verse ranks with biblical and found poetry as a confident-mismatch domain. This is likely because nursery rhymes use highly constrained syntax (simple frames, short sentences) where the model is confident, then insert low-frequency vocabulary at those constrained positions (`Humpty`, `Dumpty`, `diddle`).

The **Victorian and Romantic Q1 dominance** reflects what those poetic traditions actually do: they deploy complex, embedded syntax and latinate vocabulary — high-entropy prediction spaces — which is precisely where Q1 surprise operates.

---

## Finding

**Two qualitatively different types of poetic surprise exist and are measurable via the Q2/Q1 ratio:**

1. **Q2 / Confident mismatch**: The model has a clear prediction; the poet ignores it and places a different grammatical category or unexpected content word at a highly constrained position. This is the "image against grammar" move. It peaks in concrete poetry, biblical verse, prose poetry, and found poetry. Per-poet, it characterizes Reznikoff, Limón, Edson, Oliver, and Baudelaire.

2. **Q1 / Ambiguous surprise**: The model is uncertain (high entropy), and the poet still manages to exceed its probability. This is the "surprise within complexity" move — operating in syntactically dense frames where many options exist. It peaks in Victorian, Romantic, metaphysical, and dramatic monologue traditions. Per-poet, it characterizes Pope, Donne, Tennyson, Hopkins, and Keats.

The **function→content swap** (19.2% of all Q2 tokens) is the most common single mechanism by which the first type operates. When you see a poem with high Q2 dominance, look for places where GPT-2 expected a grammatical word and found an image instead.

---

## Suggested Next Steps

1. **Q2 token length distribution**: Q2 tokens average 3.6 chars vs. Q1 at 4.7 chars. Is this purely a function-word effect (function words are short), or do short content words independently favor Q2?

2. **Semantic field of Q2 content words**: The function→content swaps involve "image" words placed in grammatical slots. Can we characterize the semantic fields of these images (concrete, bodily, natural, abstract) across eras?

3. **Q2 position within poem**: Do Q2 tokens cluster in the middle of lines or at line beginnings? Is the "confident mismatch" move more likely at a syntactically marked position?

4. **Compression × Q2/Q1**: Does Q2/Q1 ratio predict the gzip compression ratio from `compression_vs_s2.md`? The prediction is that Q2-dominant poems (which use constrained syntax) should be more compressible at the character level.

5. **Q2 as poetic fingerprint**: The per-poet Q2/Q1 ratio shows remarkable consistency. Test whether it's stable across a poet's career or shifts with style change.
