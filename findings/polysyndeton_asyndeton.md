# Polysyndeton vs. Asyndeton: S₂ Signatures of Conjunction Density
**Date:** 2026-12-05  
**Experiment:** `experiments/polysyndeton_asyndeton.py`  
**Corpus:** 469 poems, 63,703 clean tokens

## Question
Do different conjunction strategies — polysyndeton ("and this and that and those") vs. asyndeton ("earth, air, fire, water") — produce measurably different S₂ signatures? Does GPT-2's expectation of "and" after a comma create a Straussian gap at asyndetic moments?

---

## Results

### 1. Conjunctions are the most predictable tokens in poetry

| Token class | n | Mean S₂ | Median S₂ |
|---|---:|---:|---:|
| Conjunctions ("and/or/but/nor") | 2,020 | **−1.849** | −2.330 |
| Post-conjunction tokens | 2,020 | −0.374 | −0.946 |
| Baseline (all other tokens) | 61,683 | −0.380 | −1.163 |

Conjunctions are strongly expected by GPT-2, with mean S₂ nearly 1.5 units below the already-negative corpus baseline. The post-conjunction token is essentially indistinguishable from baseline — confirming that the conjunction itself, not the word it introduces, absorbs the conformity.

### 2. Asyndeton items are MORE predictable, not less

| List context | n | Mean S₂ | Median S₂ |
|---|---:|---:|---:|
| Asyndeton (after comma, no preceding conjunction) | 3,609 | **−1.068** | −1.923 |
| Polysyndeton (after "and" in list context) | 1,028 | −0.437 | −1.136 |

**This reverses the expected hypothesis.** The prediction was that asyndeton would create higher S₂ — the poet withholds the expected "and," so the next token surprises the model. Instead, asyndeton tokens have *lower* S₂ than polysyndeton tokens. Why?

The likely mechanism: GPT-2 has strong comma-completion tendencies from prose training. After `word,` it expects a small set of continuations (another clause, coordinating element, or newline). The *absence* of "and" doesn't free the slot — it constrains it to an even more predictable follow-on. Polysyndeton, by contrast, inserts "and" mid-list where GPT-2 may not have expected it, then introduces a genuinely novel noun, creating slightly higher S₂.

### 3. High conjunction density predicts lower average S₂

| Quartile | n | Avg S₂ |
|---|---:|---:|
| Lowest conjunction density | 117 | −0.292 |
| Highest conjunction density | 118 | **−0.493** |
| Δ | | −0.201 |

Polysyndetic poems (highest quartile) have on average 0.20 units lower S₂ than asyndetic poems. This matches the per-token finding: "and" is cheap, low-S₂, and dragging it throughout a poem pulls the whole profile toward conformity.

### 4. Era ranking by conjunction density

The most asyndetic movements:
| Era | Avg Conj% | n |
|---|---:|---:|
| concrete | 0.0% | 5 |
| german_symbolist | 0.5% | 3 |
| language | 0.6% | 6 |
| german_modernist | 1.3% | 2 |
| mid_century | 1.2% | 6 |

The most polysyndetic:
| Era | Avg Conj% | n |
|---|---:|---:|
| villanelle | 6.3% | 3 |
| triolet | 5.9% | 2 |
| metaphysical | 5.0% | 8 |
| cliche_control | 4.7% | 4 |
| oulipo | 4.5% | 13 |

Language poetry (Hejinian, Silliman, Andrews) has historically avoided connective tissue between items — the data confirms this at the token level. Fixed forms (villanelle, triolet) rely heavily on syntactic binding, dragging their conjunction density up. The metaphysical poets (Donne, Herbert) use conjunction-heavy constructs for dialectical argument.

### 5. Highest-S₂ asyndeton moments: the Straussian gap in action

| S₂ | Chosen token | Expected | Context | Poem |
|---:|---:|---:|---:|---:|
| 17.38 | ' disguised' | '\n' | "by the secret ladder, **disguised**" | St. John of the Cross |
| 15.76 | ' rack' | ' and' | "We had dinner, **rack**" | Carolyn Forché |
| 14.92 | ' throat' | ' and' | "to be blessed, **throat**" | Anne Sexton |
| 14.18 | ' sprawling' | '\n' | "when I am formulated, **sprawling**" | T.S. Eliot (Prufrock) |
| 13.97 | ' sects' | ' they' | "Whenever the rebels meet, **sects**" | Christian Bök |
| 13.71 | ' robust' | '\n' | "a party of young fellows, **robust**" | Walt Whitman |
| 12.95 | ' O' | ' let' | "If we must die, **O**" | Claude McKay |
| 12.78 | ' Minnesota' | ' I' | "it is dusk; **Minnesota**" | Robert Bly |

The Carolyn Forché example deserves special attention. In "The Colonel," "We had dinner, rack of lamb, good wine" uses pure asyndeton to list objects that sit beside each other without grammatical sympathy. GPT-2 expected "and" — the grammatically normative connector — but Forché uses the comma to create horrific equipoise. The same experiment later yields a bag of human ears on the table. The asyndeton is not stylistic variation but rhetorical strategy: each item placed alongside the others without the comfort of connection.

The Prufrock example ("when I am formulated, sprawling") is equally striking: GPT-2 expected a line break (the stanza-break artifact), but Eliot uses asyndeton to pile the participle onto the clause without conjunction, creating syntactic sprawl enacting its own content.

---

## Findings

1. **Conjunctions are the cheapest tokens in poetry** (mean S₂ = −1.85), well below baseline (−0.38). Using many of them drags poem-level S₂ down.

2. **Asyndeton does not create Straussian surprises at the missing-conjunction position** — instead, the token after a bare comma is *more* predictable than baseline, not less. GPT-2's comma-completion heuristics are stronger than the "missing and" effect.

3. **At exceptional asyndetic moments, however, the S₂ spike is very high** (up to 17.38). The difference is between routine comma-continuation and rhetorically loaded list breaks where the expected item (a conjunction, a pronoun, a line break) is replaced with a structurally alien noun or participle.

4. **Language poetry's near-zero conjunction density** (0.6%) is confirmed at the token level as a movement-defining feature. Concrete poetry goes to 0%.

5. **Polysyndetic poems average 0.20 lower S₂** than asyndetic poems — a measurable cost of repetitive connective tissue.

---

## Suggested Next Steps

- **Measure the "and-cascade" in Whitman**: How fast does S₂ decay across repeated polysyndetic "and" structures in the catalogues? Does each additional "and" become *more* predictable or stabilize?
- **Isolate the specific Forché/Sexton asyndeton type**: There appear to be two kinds of high-S₂ asyndeton: (a) the missing conjunction leaves a noun gap (Forché), and (b) the missing break accumulates syntax (Prufrock). Can we classify these automatically?
- **Control for punctuation artifact**: The comma itself is a stanza-break-like trigger; some of the "asyndeton items" may be cases where GPT-2 expects `\n` not `and`. The expected tokens column in section 5 above shows this split already — worth quantifying.
