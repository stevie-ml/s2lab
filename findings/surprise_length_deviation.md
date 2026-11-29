# Surprise Favors Elaboration: Length Deviation at High-S₂ Positions

**Date:** 2026-11-29  
**Experiment:** `experiments/surprise_length_deviation.py` → `results/surprise_length_deviation.json`  
**Corpus:** 54,849 artifact-filtered tokens (p_newline < 0.9) across 457 texts  
**Novel metric:** Length deviation = len(actual token) − len(GPT-2 top-1 prediction)  

---

## Research Question

When GPT-2 predicts token X with high confidence and the poet writes Y instead, is Y
typically *shorter* (compression, Anglo-Saxon directness) or *longer* (elaboration,
Latinate density) than X?

This question is distinct from the established finding that longer words have higher
surprisal (Zipf's law). It asks: *conditional on surprise occurring*, does poetic
surprise operate through compression or expansion?

---

## Key Finding: Poetic Surprise Is Asymmetrically Expansive

Overall (across all 54,849 clean tokens):

| Direction | % of tokens |
|-----------|-------------|
| Expansion (actual longer than predicted) | **35.9%** |
| Equal length | 42.3% |
| Compression (actual shorter than predicted) | 21.7% |

Mean length deviation: **+0.447 characters** — actual tokens are on average half a
character longer than the model's top prediction.

---

## Finding 1: Expansion Bias Grows with S₂

The expansion bias is not uniform; it scales monotonically with S₂:

| S₂ Bin | Mean Length Dev | % Expansion | % Compression | n |
|--------|----------------|-------------|---------------|---|
| Very negative (<−5) | −0.031 | 5.9% | 6.6% | 2,310 |
| Negative (−5 to −1) | +0.067 | 23.4% | 20.9% | 25,766 |
| Near zero (−1 to 1) | +0.373 | 37.5% | 23.8% | 11,658 |
| Positive (1 to 5) | +0.987 | 57.3% | 26.0% | 10,257 |
| High (5 to 10) | +1.667 | 67.2% | 20.3% | 4,039 |
| Very high (>10) | +2.044 | **70.0%** | 16.0% | 819 |

At very high S₂ (>10 bits), **70% of chosen tokens are longer than the model's prediction**.
At very negative S₂ (tokens where the model was deeply uncertain and was proven right),
the distribution is nearly balanced.

**Interpretation**: When poets are most deviant from the model's expectation, they nearly
always deviate upward in word length. The "Straussian gap" is primarily filled with
elaboration, not silence.

---

## Finding 2: Rank Zone Reveals a Near-Miss Exception

| Rank Zone | Mean Length Dev | % Expansion | % Compression | Mean S₂ |
|-----------|----------------|-------------|---------------|---------|
| Exact match (rank 1) | 0.000 | 0% | 0% | −2.95 |
| Near-miss (rank 2–5) | **−0.069** | 34.7% | **38.5%** | −2.12 |
| Moderate (rank 6–20) | +0.349 | 46.1% | 32.1% | −0.54 |
| Distant (rank 21–100) | +0.734 | 54.6% | 28.2% | +1.00 |
| Extreme (rank >100) | +1.496 | 65.7% | 21.0% | +4.30 |

The **near-miss zone (rank 2–5) is the only zone showing net compression** (−0.069
chars). This is consistent with the `near_miss_pairs.md` finding that near-miss choices
tend to be morphological variants (e.g., "streets" when "street" was predicted) — same
root, slightly different form.

The sharp transition: once a poet departs from the top-5 predictions, expansion becomes
dominant and grows with deviance.

---

## Finding 3: Era-Level Variation

Sorted by mean length deviation at high-S₂ positions (S₂ > 2 bits):

**Most compressive eras** (least expansion at surprise moments):
| Era | Mean Dev (high-S₂) | % Compression | n high-S₂ |
|-----|--------------------|---------------|-----------|
| triolet | −0.211 | 36.8% | 19 |
| german_symbolist | +0.659 | 30.7% | 88 |
| limerick | +0.694 | 29.2% | 72 |
| spoken_word | +0.714 | 30.6% | 49 |
| imagist | +0.846 | 30.8% | 65 |

**Most expansive eras** (strongest expansion at surprise moments):
| Era | Mean Dev (high-S₂) | % Compression | n high-S₂ |
|-----|--------------------|---------------|-----------|
| deep_image | +2.235 | 17.6% | 17 |
| ghazal | +2.014 | 20.5% | 73 |
| early_modern | +1.800 | 18.4% | 365 |
| old_english | +1.551 | 20.6% | 136 |
| dramatic_monologue | +1.494 | 18.0% | 1,011 |

The **imagist movement** (Pound, H.D., early Williams) is notably low-expansion — consistent
with Imagism's doctrine of precise, compressed language. The **deep image** and **ghazal**
traditions show the strongest expansive bias, perhaps reflecting their emphasis on
weighty, polysyllabic imagery.

---

## Finding 4: Poet Fingerprints — Compressors vs. Expanders

**Most compressive surprisers** (choosing shorter-than-predicted words at high-S₂ moments):

| Poet | Mean Dev (high-S₂) | % Compress | % Expand | n |
|------|--------------------|------------|----------|---|
| Langston Hughes | +0.128 | 51.3% | 41.0% | 39 |
| Edwin Arlington Robinson | +0.304 | 41.3% | 41.3% | 46 |
| Frank O'Hara | +0.351 | 39.2% | 36.5% | 74 |
| William Carlos Williams | +0.500 | 40.0% | 30.0% | 20 |
| Anne Carson | +0.529 | 41.2% | 47.1% | 17 |

**Most expansive surprisers** (choosing longer-than-predicted words at high-S₂ moments):

| Poet | Mean Dev (high-S₂) | % Compress | % Expand | n |
|------|--------------------|------------|----------|---|
| Louise Glück | +3.057 | 8.6% | 80.0% | 35 |
| Wisława Szymborska | +2.481 | 18.5% | 77.8% | 27 |
| Ada Limón | +2.556 | 11.1% | 72.2% | 18 |
| Barbara Guest | +2.400 | 12.0% | 86.0% | 50 |
| Barrett Watten | +2.429 | 7.1% | 85.7% | 14 |
| Pablo Neruda (trans. W.S. Merwin) | +2.409 | 18.2% | 72.7% | 22 |

**Notable contrast**: Frank O'Hara vs. Barbara Guest — both New York School poets, but
O'Hara is a compressive surpriser (+0.351) while Guest is strongly expansive (+2.400).
This may reflect O'Hara's conversational casualness vs. Guest's painterly diction.

Similarly: **William Carlos Williams** (+0.500) vs. **Louise Glück** (+3.057) — Williams'
"no ideas but in things" manifests as shorter, starker choices; Glück's psychological
density manifests as longer, Latinate abstractions.

---

## Finding 5: Extreme Examples

**Top compressive surprises** (high-S₂, actual much shorter than predicted):

| Actual | Predicted | Dev | S₂ | Poet |
|--------|-----------|-----|-----|------|
| "jar" | "wilderness" | −7 | 6.35 | Wallace Stevens |
| "—" | "yourself" | −7 | 5.51 | Claudia Rankine |
| "D" | "Francisco" | −8 | 7.89 | Kamau Brathwaite |

**Top expansive surprises** (high-S₂, actual much longer than predicted):

| Actual | Predicted | Dev | S₂ | Poet |
|--------|-----------|-----|-----|------|
| "interrogation" | "," | +12 | 7.18 | Philip Larkin |
| "consciousness" | "a" | +12 | 11.04 | Louise Glück |
| "extraordinary" | "my" | +11 | 5.96 | Baudelaire (trans.) |
| "consequences" | "a" | +11 | 18.88 | William Stafford |
| "understanding" | "'m" | +11 | 5.15 | Gregory Corso |

The expansion examples reveal the core mechanism: where the model expects a function word
("a," "my," ",") the poet writes a twelve-character Latinate noun. The *Straussian gap* is
most often bridged by density.

---

## Interpretation: The Latinate Elaboration Hypothesis

GPT-2 is trained predominantly on English internet text, which skews toward Germanic
short forms, function words, and common nouns. When a poet surprises GPT-2, they are
most often reaching into the Latinate/French stratum of English vocabulary — longer,
more abstract, more etymologically distant from the Germanic core that the model predicts.

This suggests that **poetic surprise is etymologically indexed**: the "unsaid" (what
GPT-2 predicted) tends to come from Anglo-Saxon/Germanic register; the "said" (the
poet's actual choice) tends to come from Latinate/Romance register. The Straussian gap
maps, with striking frequency, onto the register gap in English's dual etymology.

Exception: compressive surprisers (Williams, Hughes, O'Hara) may be poets who
deliberately inhabit the Germanic stratum — choosing Anglo-Saxon directness precisely
*against* the Latinate elaboration that dominates most surprise.

---

## Suggested Next Steps

1. **Etymology verification**: Tag tokens in the corpus by etymological origin
   (Anglo-Saxon vs. Latinate) and test whether the expansion bias tracks etymology
   directly, or whether length is a proxy for some other dimension.

2. **Psycholinguistic link**: Map the length-deviation axis onto word frequency
   (Zipf) and age-of-acquisition norms to see if the expansion bias is about
   frequency, syllabic weight, or concreteness.

3. **Near-miss compression as morphology**: Confirm that rank 2–5 compressions are
   predominantly morphological variants (singular/plural, tense inflections) rather
   than synonyms.

4. **Register as S₂ vector**: Build a composite "register deviation" metric combining
   length deviation, etymological register, and frequency rank. Does this predict
   aesthetic quality ratings of poems better than raw S₂?
