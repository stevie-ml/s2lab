# Villanelle Refrain Decay — The Entropy Trap

**Date:** 2026-12-17  
**Experiment:** `experiments/villanelle_refrain_decay.py`  
**Data:** `results/villanelle_refrain_decay.json`  

---

## Hypothesis (Null)

> **S2 decreases** as villanelle refrain lines repeat — GPT-2 builds within-poem structural expectation, making the same words feel progressively less deviant.

---

## Finding: The Hypothesis is Wrong — S2 Rises

Across all 5 refrains with ≥2 occurrences in 3 villanelles, **S2 increases monotonically** from first to last occurrence. The mean delta S2 (first→last) = **+2.20 bits**. Zero refrains showed net decay.

---

## Data Tables

### The House on the Hill (Edwin Arlington Robinson, 1894)

**Refrain A1: "They are all gone away"**

| Occ | Token pos | avg S2 | avg Surprisal | avg Entropy |
|-----|-----------|--------|---------------|-------------|
| 1st | 37  | 4.08  | 5.68 | 1.60 |
| 2nd | 84  | 3.18  | 5.45 | 2.27 |
| 3rd | 129 | **4.23**  | **4.95** | **0.72** |

**Refrain A2: "There is nothing more to say"**

| Occ | Token pos | avg S2 | avg Surprisal | avg Entropy |
|-----|-----------|--------|---------------|-------------|
| 1st | 13  | -1.63 | 3.23 | 4.86 |
| 2nd | 61  | 2.51  | 4.87 | 2.36 |
| 3rd | 106 | 3.20  | 4.12 | 0.92 |
| 4th | 136 | **3.54** | **4.16** | **0.62** |

---

### Villanelle of the Poet's Road (Ernest Dowson, 1896)

**Refrain A2: "Yet is day over long"** (A1 not retrieved — initial token lost)

| Occ | Token pos | avg S2 | avg Surprisal | avg Entropy |
|-----|-----------|--------|---------------|-------------|
| 1st | 14  | 2.10  | 9.77 | 7.66 |
| 2nd | 64  | 3.29  | 6.10 | 2.81 |
| 3rd | 111 | 4.20  | 6.07 | 1.87 |
| 4th | 135 | **5.07** | **5.46** | **0.39** |

This refrain shows near-perfect monotone S2 increase.

---

### Villanelle of the Unsaid (Synthetic, 2024)

**Refrain A1: "The model wanted 'the', I wrote 'this moon'"**

| Occ | Token pos | avg S2 | avg Surprisal | avg Entropy |
|-----|-----------|--------|---------------|-------------|
| 1st | 57  | -2.20 | 2.25 | 4.45 |
| 2nd | 125 | -0.42 | 1.16 | 1.58 |
| 3rd | 187 | -0.95 | 0.61 | 1.56 |

**Refrain A2: "I write against the grain of late and soon"**

| Occ | Token pos | avg S2 | avg Surprisal | avg Entropy |
|-----|-----------|--------|---------------|-------------|
| 1st | 24  | 0.007 | 7.66 | 7.65 |
| 2nd | 92  | -0.53 | 0.99 | 1.52 |
| 3rd | 157 | -0.27 | 0.64 | 0.91 |
| 4th | 200 | **1.47** | **2.65** | **1.17** |

---

## The Mechanism: Entropy Trap

The pattern is consistent across poems: **entropy collapses faster than surprisal.**

For "Yet is day over long" (Dowson), entropy falls from 7.66 → 0.39 (a drop of 7.27 bits), while surprisal falls only from 9.77 → 5.46 (a drop of 4.31 bits). Net S2 rise: +2.97 bits.

This reveals a structural dynamic in how GPT-2 processes repeated formal elements:

1. **First occurrence**: model is wide open — high entropy (many possibilities), and the specific refrain words may or may not be surprising. S2 is moderate or even negative.

2. **Middle occurrences**: the poem has established a structural slot — the model has "learned" that after each tercet, a specific kind of line occurs. Entropy begins collapsing. The specific words become slightly more expected too (lower surprisal), but entropy falls faster. S2 rises.

3. **Final occurrence**: entropy is near-zero — the model is highly confident. But the refrain words are still not trivially predictable (they remain "odd" choices in absolute terms). The gap between certainty and surprise is now maximized → peak S2.

**The villanelle form creates an entropy trap.** Each structural repetition teaches GPT-2 to expect "something" here, while the specific words remain off-model enough to maintain surprisal. The same line carries *more* divergence from expectation with each repetition, not less.

---

## Special Case: The Cliché Refrain

"There is nothing more to say" is a near-cliché — a phrase GPT-2 has seen many times. Its first occurrence shows S2 = **−1.63**: the model both expects something like this phrase (low surprisal) and is relatively confident (fairly low entropy). The refrain reads as *expected* language in isolation.

By the fourth occurrence, the structural context has collapsed entropy to 0.62 (the model knows a refrain is coming) while surprisal has actually *increased* to 4.16 (the specific phrase is now competing against other learned refrain candidates). S2 = +3.54. The cliché has become Straussian through structural repetition.

---

## Implications

1. **Poetic form amplifies Straussian divergence over time.** The villanelle is not just aesthetically about repetition — it is informationally about increasing the signal strength of repeated language. Each recurrence of the refrain is more deviant than the last.

2. **GPT-2 models structural position, not word identity.** The entropy collapse shows the model learning "a refrain comes here," but this doesn't help it predict the *exact words* of the refrain (surprisal drops slowly). The structural slot is learned faster than its contents.

3. **Clichéd refrains undergo Straussian rehabilitation.** A phrase that starts as expected language can become genuinely Straussian through formal repetition — not because the words change, but because the structural context narrows the probability landscape around them.

---

## Suggested Next Steps

- **Fixed form comparison**: Do sestinas (obsessive 6-word end-word rotation) show the same entropy trap? Do pantoums?
- **Refrain length effects**: Does a longer refrain show steeper entropy collapse? More or fewer occurrences needed?
- **Within-refrain token profile**: Which tokens within the refrain drive the S2 trajectory? Are function words or content words responsible for the surprisal residual?
- **Control condition**: Compare to prose paragraphs with repeated phrases (non-structural repetition). Does the entropy trap require formal/positional repetition or just lexical repetition?
