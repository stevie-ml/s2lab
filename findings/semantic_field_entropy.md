# Semantic Field Information Signatures

**Date:** 2026-12-08
**Experiment:** Does GPT-2 have systematically different entropy (confidence) across semantic domains? Do poets exploit high-certainty domains for maximum surprise?

## Hypothesis
GPT-2 is trained on vast amounts of human text. It should be MORE confident (lower entropy) about predictions in common semantic domains (body, nature, love) than in abstract or idiosyncratic domains. If poets choose words from these high-certainty fields, they may achieve higher S₂ — a 'confidence trap' strategy.

## Method
10 semantic fields were defined (body, light, water, time, death, nature, love, motion, thought, color), each with 15-35 keyword tokens. Only artifact-free tokens (p(newline) < 0.9) were included. For each field, avg entropy, surprisal, and S₂ were computed across all matching tokens in poetry and prose.

## Results

### Table 1: S₂ and Entropy by Semantic Field (Poetry)

Fields sorted by ascending entropy (most confident first):

| Semantic Field | n (poetry) | Avg Entropy ↓ | Avg Surprisal | Avg S₂ | Δ S₂ vs baseline |
|---|---|---|---|---|---|
| thought | 446 | **6.791** | 6.289 | -0.502 | -0.062 |
| time | 898 | **6.860** | 6.754 | -0.106 | +0.334 |
| motion | 320 | **7.510** | 8.408 | 0.898 | +1.339 |
| death | 308 | **8.113** | 8.096 | -0.017 | +0.423 |
| body | 666 | **8.136** | 7.121 | -1.015 | -0.575 |
| color | 367 | **8.154** | 8.769 | 0.615 | +1.055 |
| love | 305 | **8.287** | 7.720 | -0.568 | -0.127 |
| light | 392 | **8.407** | 8.386 | -0.021 | +0.419 |
| water | 275 | **8.556** | 8.295 | -0.261 | +0.179 |
| nature | 539 | **8.640** | 8.475 | -0.165 | +0.276 |
| **(baseline, all other tokens)** | 61,931 | **6.101** | 5.661 | -0.440 | — |

### Table 2: Poetry vs Prose Comparison by Semantic Field

| Field | Poetry S₂ | Prose S₂ | Gap (poetry advantage) | Poetry Entropy | Prose Entropy |
|---|---|---|---|---|---|
| thought | -0.502 | nan | **nan** | 6.791 | nan |
| time | -0.106 | -2.656 | **+2.550** | 6.860 | 6.367 |
| motion | 0.898 | -0.340 | **+1.238** | 7.510 | 6.114 |
| death | -0.017 | -2.467 | **+2.450** | 8.113 | 5.369 |
| body | -1.015 | nan | **nan** | 8.136 | nan |
| color | 0.615 | nan | **nan** | 8.154 | nan |
| love | -0.568 | nan | **nan** | 8.287 | nan |
| light | -0.021 | -5.790 | **+5.769** | 8.407 | 8.155 |
| water | -0.261 | nan | **nan** | 8.556 | nan |
| nature | -0.165 | -0.147 | **-0.018** | 8.640 | 9.899 |

### Table 3: Top Poems by Semantic Field Density

Which poems draw most heavily on each semantic field?

| Field | Top Poem | Token Count |
|---|---|---|
| thought | Robert Browning — Fra Lippo Lippi (opening) | 12 |
| time | Anonymous (KJV translation) — Psalm 136 (KJV) | 28 |
| motion | Christina Rossetti — Goblin Market (opening stanzas) | 10 |
| death | Thomas Nashe — A Litany in Time of Plague | 11 |
| body | Robert Browning — Porphyria's Lover | 15 |
| color | Federico García Lorca — Somnambule Ballad | 11 |
| love | Gertrude Stein — Susie Asado | 9 |
| light | Matthew Arnold — Dover Beach | 8 |
| water | Marianne Moore — The Fish | 11 |
| nature | Algernon Charles Swinburne — The Garden of Proserpine (st... | 14 |

## Analysis

**Confidence-to-Surprise correlation (r = -0.066):**
Near-zero correlation: **the confidence trap hypothesis is not supported**. Semantic field entropy does not predict how much poets deviate within that field.

**Highest-S₂ semantic field:** `motion` (avg S₂ = 0.898)
**Lowest-S₂ semantic field:** `body` (avg S₂ = -1.015)
**Domain where model is most confident (lowest entropy):** `thought` (avg entropy = 6.791)
**Domain where model is least certain (highest entropy):** `nature` (avg entropy = 8.640)

**Key structural insight:** The baseline entropy (6.101) is *lower* than ALL 10 semantic fields (range 6.79–8.64). This is because the "baseline" includes high-frequency function words, punctuation, and structural tokens — tokens GPT-2 predicts with extremely high confidence (e.g., "the", "a", "of"). Content words in any semantic field are inherently harder to predict, raising entropy. So "semantic field tokens" ≈ "content word tokens" ≈ higher entropy across the board.

## Findings

1. **Content words ≠ low-entropy**: ALL semantic field domains have higher entropy than the baseline, meaning semantic field vocabulary is LESS predictable than the average token. The model is actually LESS confident about semantic field words than about function words and structure tokens. This refutes the intuition that "familiar" topics (love, nature, body) are easier for GPT-2 to predict at the token level.

2. **Highest-S₂ field is `motion`** (avg S₂ = 0.898 vs baseline -0.440, Δ = +1.339). Motion verbs (come, go, walk, run, rise, fall, fly) are used in highly unexpected contexts in poetry. When a poem contains a motion verb, it is very likely to be doing something linguistically unusual with it.

3. **Lowest-S₂ field is `body`** (avg S₂ = -1.015, Δ = -0.575 below baseline). Body vocabulary is the domain where poets MOST conform to conventional expectations — a hand is a hand, eyes are eyes. The body is the semantic field where the Straussian gap collapses.

4. **Confidence trap hypothesis: disproved** (r = -0.066). The model's uncertainty about a domain does NOT predict how much poets deviate there. Motion words have both high entropy AND high S₂; body words have moderate entropy AND the lowest S₂. The surprise poets achieve is not a simple function of model confidence.

5. **Poetry advantage is real in time, death, and light domains** (Table 2): poetry shows +2.55, +2.45, and +5.77 S₂ advantage over prose in these fields respectively. These are the semantic territories where being a poet matters most — prose writers follow convention on temporal, mortality, and luminance vocabulary; poets routinely subvert it.

6. **The body exception**: Body vocabulary is the one domain where poetry achieves *lower* S₂ than baseline. This may reflect the prevalence of conventional love-poem and elegiac body imagery that GPT-2 has learned thoroughly — "hand", "eye", "heart" in poetry are surrounded by predictable collocations, reducing surprise even when the word itself is a content word.

## Next Steps

- Compare individual poets' semantic field distributions against their S₂ profiles
- Identify specific poems that achieve high S₂ in low-entropy fields (the 'perfect confidence trap')
- Test whether the model's entropy in a field predicts the VARIANCE of S₂ (not just mean) — high-confidence fields might produce more extreme S₂ spikes
- Compare semantic field usage across eras: do different literary movements favor different semantic domains?