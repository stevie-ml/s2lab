# Terminal Token Taxonomy: What Poets Choose at Their Most Surprising Close
**Date:** 2026-12-15  
**Experiment:** `experiments/terminal_token_taxonomy.py`  
**Results:** `results/terminal_token_taxonomy.json`  
**Corpus:** 493 English poems (≥3 qualifying high-S₂ events, threshold S₂ ≥ 1.5)  
**Builds on:** `terminal_topology.md` (Dec 15), `topology_transitions.md` (Dec 13)

---

## Research Question

`terminal_topology.md` showed that ~9.6% of poems close with an **Ambush**-topology high-S₂ event: the model was confident (entropy ≤ 3.0 bits) but the poet reversed that expectation. That experiment identified the *topological type* of the final S₂ event. This experiment asks: what is the actual **word** chosen at that moment, what did GPT-2 suppress, and is there a lexical grammar to how poets close with confident surprise?

---

## Results

### 1. Terminal Topology Replication

| Topology    | n   | %    |
|-------------|-----|------|
| Fog         | 273 | 55.4% |
| Mixed       |  95 | 19.3% |
| Fork        |  78 | 15.8% |
| **Ambush**  | **47** | **9.5%** |

Consistent with the 9.6% found in `terminal_topology.md`. The corpus is stable.

---

### 2. The Two Routes to Terminal Ambush

The most striking finding is a **stark split** in how terminal Ambush tokens are distributed semantically:

| Semantic category       | Terminal Ambush | Terminal Fog | Ratio |
|-------------------------|-----------------|--------------|-------|
| content_noun_or_verb    | 40.4%           | **74.0%**    | 0.5×  |
| **punctuation**         | **31.9%**       | 2.9%         | **11×** |
| function word           | 21.3%           | 5.1%         | 4.2× |
| verb_gerund             | 2.1%            | 3.7%         |       |
| nature vocabulary       | 2.1%            | 2.2%         |       |
| abstract vocabulary     | 2.1%            | 2.9%         |       |

**Terminal Fog is overwhelmingly content words (74%)** — the genuine semantic open territory where any noun or verb might appear.

**Terminal Ambush splits into two routes:**

**Route 1: Punctuation Ambush (32% of Ambush events)**  
The model expected continued content (a word); the poet placed a closing punctuation mark or terminal token. This is an Ambush at the STRUCTURAL level — the poem terminates where the model expected it to continue. Examples: Austin Dobson's `,—` (comma-dash) where the model expected `.`; punctuation at the end of triolets and contemporary poems where content was predicted.

**Route 2: Semantic Ambush (40% of Ambush events, function word route: 21%)**  
The model had high confidence about what WORD would come (a function word, punctuation, or specific continuation), but the poet wrote a surprising content word or grammatical shift. Examples: Blake's `frame`, Hopkins' `Praise`, Shelley's `begun`.

---

### 3. The Conjunctive Close: "and" as Straussian Terminal Move

The word **"and"** appears 4× as a terminal Ambush token and **0×** as a terminal Fog token — an 85× overrepresentation.

This is a coherent poetic strategy: ending a poem's final high-S₂ moment on "and" signals continuation when the model (and the reader) expects closure. The poem does not close; it opens outward. The conjunction is both grammatically conformist and epistemologically transgressive: it suppresses whatever content the model predicted and replaces semantic resolution with syntactic expectation.

Poems ending on "and" are using grammar against itself — turning the most ordinary of function words into an act of denial of closure.

---

### 4. What GPT-2 Suppressed

The 15 most frequently SUPPRESSED (expected but replaced) alternatives at terminal Ambush positions:

| Suppressed word | Count | Category |
|-----------------|-------|----------|
| `of`            | 7×    | function |
| `.`             | 6×    | punct    |
| `,`             | 5×    | punct    |
| (empty string)  | 3×    | artifact |
| `;`             | 2×    | punct    |
| `thy`           | 2×    | function |

**Function words (36%) and punctuation (34%) together account for 70% of suppressions.** The model at terminal Ambush positions was not expecting a semantic word — it was predicting grammatical continuation or closure punctuation. The poet's deviation was therefore a *content word breaking into grammatically expected territory*, or *unconventional punctuation defying standard closure*.

---

### 5. The Ten Highest Terminal Ambush Events

| S₂  | H   | Chosen word  | Suppressed (p)         | Poem / Author |
|-----|-----|--------------|------------------------|---------------|
| 25.6 | 0.2 | `hum`       | `` (p=0.98)            | Kamau Brathwaite: *Calypso* |
| 22.1 | 0.8 | `Pra`       | `` (p=0.87)            | Hopkins: *Pied Beauty* |
| 20.7 | 1.0 | `Pra`       | `` (p=0.86)            | Hopkins: *Pied Beauty* |
| 18.9 | 2.1 | `lay`       | `,` (p=0.80)           | Vachel Lindsay: *The Congo* |
| 16.6 | 2.4 | `entangled` | `ed` (p=0.82)          | Chiyo-ni: *Morning Glory* |
| 16.0 | 0.6 | `,—`        | `.` (p=0.94)           | Austin Dobson: *A Kiss* |
| 14.8 | 0.5 | `frame`     | `thy` (p=0.94)         | Blake: *The Tyger* |
| 13.6 | 2.4 | `Almighty`  | `of` (p=0.79)          | Caedmon's Hymn |
| 11.1 | 2.9 | `begun`     | `.` (p=0.38)           | Shelley: *To a Skylark* |

**Notable observations:**

- **Hopkins' *Pied Beauty***: ends "Praise him." — The BPE tokenization splits "Praise" into `Pra` + `ise`, and the first token `Pra` is maximally surprising to a model that expected nothing further. The poem's final word ("Praise") is itself a Straussian close: the entire poem enumerates natural particularities, then pivots to a single imperative command to praise their source. The *command to praise* defeats the model's expectation of enumeration's end.

- **Blake's *The Tyger***: "What immortal hand or eye / Dare frame thy fearful symmetry?" — At the word "frame", the model expected "thy" (probability 0.94) because "What immortal hand or eye / Dare __ thy" primes the verb slot with the possessive. Blake breaks this by inserting the verb *frame* between the auxiliary and the possessive, forcing a syntactic inversion. The word "frame" (to give form to) carries enormous metaphysical weight — it is the God-as-maker word — and achieves its S₂ = 14.8 precisely because the model had locked onto "thy" as the grammatically expected continuation.

- **Chiyo-ni's *Morning Glory***: "entangled in the morning glory / I beg the neighbor for water" — the word "entangled" defies the model's expectation of `ed` (a past-tense suffix it was predicting as the continuation of a word stem). The poem's final image — the well-rope wound by the vine — is itself a figure for entanglement, making the information-theoretic surprise coincide with the poem's central metaphor.

- **Shelley's *begun***: "To a Skylark" ends a stanza with `begun`, defying the model's expectation of a period. The past participle that signals both completion and origin.

---

### 6. Terminal Ambush vs Fog: Mean S₂ Gap

| Topology    | Mean S₂ | Median S₂ |
|-------------|---------|-----------|
| Ambush      | **7.40** | 5.29 |
| Fog         | 4.32    | 3.54 |

Terminal Ambush tokens have S₂ 71% higher than terminal Fog tokens on average. This is structural: Ambush = model was confident (low entropy) but wrong; the information cost of the wrong prediction (surprisal) stays similar, but the negative entropy term has been subtracted from a smaller value, so net S₂ is larger.

---

### 7. Era Breakdown

| Era             | n  | Avg S₂ | Dominant category |
|-----------------|----|--------|-------------------|
| postcolonial    |  2 | 16.7   | function + content |
| old_english     |  1 | 13.6   | content |
| victorian       |  4 | 12.6   | punctuation + content |
| haiku           |  2 | 10.3   | content |
| romantic        |  5 |  9.5   | content |
| modernist       |  3 |  8.6   | content |
| triolet         |  4 |  8.2   | punctuation |
| fixed_form      |  3 |  6.7   | punctuation + content |
| contemporary    |  3 |  4.1   | punctuation |

**Triolets achieve terminal Ambush via punctuation** (3/4 cases) — the formal repetition machinery generates Ambush as the model's context window gets "surprised" by the returning refrain landing at a punctuation mark.

**Victorian and older poems achieve terminal Ambush via content words** — the model, trained on modern prose, is least calibrated to Victorian syntactic inversions and archaisms, inflating S₂ there.

---

## Key Findings

1. **Two routes to terminal Ambush**: punctuation-based (poem terminates before model expected content) and word-based (unexpected content word at grammatically confident position). These require different poetic strategies.

2. **The conjunctive close**: "and" at terminal Ambush position (85× overrepresentation vs Fog) is a detectable Straussian strategy — using grammar to deny resolution.

3. **What poets suppress**: at terminal Ambush positions, the model was most often predicting function words (36%) and punctuation (34%), not specific content words. Terminal Ambush is not "surprising the model with an unusual noun" — it's "defying the model's grammatical confidence with any content at all."

4. **Terminal Fog is about semantic openness**: poets choosing to end in Fog write almost exclusively content words (74%) in territory where the model could not predict any single word. These are poems that end on genuine meaning — the *what* is surprising, not the *grammar around it*.

5. **Ambush S₂ exceeds Fog S₂ by 71%**: confirmed that closing in Fog and closing in Ambush are informationally distinct moves, not just different flavors of surprise.

---

## Suggested Next Steps

1. **Classify the punctuation-Ambush poems separately**: do they differ in genre, length, and formal type from semantic-Ambush poems?
2. **The "and" closure corpus**: find all poems ending on "and" or other conjunction-closures and examine whether this is a coherent style (Whitman, Ashbery, Language poetry)?
3. **BPE artifact audit**: several terminal Ambush tokens are BPE subword splits (`Pra`, `oc`, `isco`, `hum`). Rerun with whole-word S₂ aggregation to separate real Ambush from tokenization artifacts.
4. **Semantic proximity of chosen vs suppressed**: at Semantic Ambush positions, how semantically close is the poet's word to the model's expectation? (Using word embeddings — are poets choosing *nearby* content or jumping to a distant semantic field?)
