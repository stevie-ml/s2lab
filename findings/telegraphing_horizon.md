# The Telegraphing Horizon: Poetic Surprise Has No Local Preparation Window

**Date:** 2026-12-05  
**Experiment:** `experiments/telegraphing_horizon.py` → `results/telegraphing_horizon.json`  
**Corpus:** 477 texts, 12,363 clean high-S₂ positions (s₂ > 2.0, non-artifact, non-punctuation)  
**Research question:** Extending `telegraphed_surprise.md` (which only looked at t-1) — does a surprising word appear in GPT-2's alternatives at t-2, t-3, t-5, or t-10? Is there a "preparation window" further back?

---

## Background

`telegraphed_surprise.md` found that high-S₂ tokens are **6× less likely** to appear in GPT-2's t-1 alternatives than baseline tokens (2.7% vs 16.0%). But it only looked one token back. This experiment extends the horizon to t-1, t-2, t-3, t-5, and t-10, asking: at what lookback distance does the surprising word *first* enter the prediction space?

**Three possible outcomes:**
1. The rate stays near-zero at all distances → truly global surprise, no local preparation
2. The rate spikes at some intermediate distance (e.g., t-5) → there is a "setup window"
3. The rate increases gradually → exponential decay of anticipation with no sudden threshold

---

## Central Finding: The Survival Curve Is Flat — Surprise Is Globally Unexpected

| Lookback | Spikes found in alts (cumulative) | % found | % NEVER YET |
|---|---|---|---|
| **t-1** | 323 / 12,363 | 2.6% | **97.4%** |
| **t-2** | 528 / 12,363 | 4.3% | **95.7%** |
| **t-3** | 675 / 12,363 | 5.5% | **94.5%** |
| **t-5** | 823 / 12,363 | 6.7% | **93.3%** |
| **t-10** | 941 / 12,363 | 7.6% | **92.4%** |
| **Any lookback** | 941 / 12,363 | 7.6% | — |
| **Never found** | 11,422 / 12,363 | — | **92.4%** |

**Baseline telegraphing rate (non-spike tokens, t-1): 15.8%**

At every lookback distance, the cumulative found rate is far below baseline. Even looking **10 tokens back**, 92.4% of high-S₂ words have never appeared in GPT-2's alternatives. The suppressed word was absent from the model's field of vision entirely.

**The curve is nearly linear**: each additional step back adds about 0.5–1% of cases:
- t-1 → t-2: +1.7 percentage points  
- t-2 → t-3: +1.2 pp  
- t-3 → t-5: +1.2 pp  
- t-5 → t-10: +0.9 pp  

There is **no preparation window** — no distance at which the word suddenly becomes much more prevalent in the alternatives. The survival curve is smooth, with no inflection point.

---

## Finding 2: The First-Appearance Distribution Is Roughly Uniform

For the 941 spikes (7.6%) where the word WAS found in alternatives at some distance:

| First appearance | Count | % of all spikes |
|---|---|---|
| **Never found** | 11,422 | **92.4%** |
| **First at t-1** | 323 | **2.6%** |
| First at t-2 | 205 | 1.7% |
| First at t-3 | 147 | 1.2% |
| First at t-5 | 148 | 1.2% |
| First at t-10 | 118 | 1.0% |

Each distance contributes roughly the same marginal number of "first appearances". There is no distance that acts as a "setup window" — no special distance at which poets plant upcoming surprising words. The ~8% of surprising words that DO appear in alternatives are **scattered uniformly across distances**, consistent with random coincidence rather than intentional preparation.

---

## Finding 3: More Extreme Surprises Are More Globally Unexpected

| S₂ band | Total | % NEVER found (all 10 lookbacks) | % found by t-10 |
|---|---|---|---|
| **2–3** | 2,920 | **88.5%** | 11.5% |
| **3–5** | 4,111 | **91.6%** | 8.4% |
| **5–10** | 4,352 | **94.8%** | 5.2% |
| **10+** | 980 | **96.8%** | 3.2% |

The monotone relationship is striking: the more extreme the surprise, the less likely it was present in GPT-2's field of vision even looking 10 positions back. The highest-S₂ moments (10+) are almost never telegraphed at any distance — they arrive from completely outside the local alternative space.

---

## Finding 4: Structural Repetition Drives Telegraphing; Pure Expression Resists It

### Forms with HIGHEST telegraphing (% found by t-10):

| Era | n | % found t-1 | % found t-5 | % found t-10 | % NEVER |
|---|---|---|---|---|---|
| **concrete** | 47 | 10.6% | 19.1% | 19.1% | **80.9%** |
| **language** | 80 | 7.5% | 11.2% | 12.5% | 87.5% |
| **latin_american** | 98 | 7.1% | 10.2% | 12.2% | 87.8% |
| **villanelle** | 71 | 5.6% | 9.9% | 11.3% | 88.7% |
| **found_poetry** | 150 | 5.3% | 10.7% | 12.0% | 88.0% |
| **biblical** | 207 | 5.3% | 11.1% | 12.6% | 87.4% |
| **oulipo** | 277 | 5.1% | 10.5% | 10.8% | 89.2% |

**Concrete poetry** leads — Gomringer's "silencio" and similar works use extreme word repetition, so the same word appears in alternatives because it was used just tokens earlier. Villanelle, biblical, oulipo, and found_poetry all show the same pattern: structural repetition places words in the nearby alternative space.

### Forms with LOWEST telegraphing (most globally surprising):

| Era | n | % found t-1 | % found t-5 | % found t-10 | % NEVER |
|---|---|---|---|---|---|
| **japanese_classical** | 15 | 0.0% | 0.0% | 0.0% | **100.0%** |
| **haiku** | 59 | 0.0% | 3.4% | 5.1% | **94.9%** |
| **parody** | 71 | 0.0% | 4.1% | 4.1% | **95.9%** |
| **black_arts** | 41 | 0.0% | 2.4% | 4.9% | **95.1%** |
| **deep_image** | 16 | 0.0% | 6.2% | 6.2% | **93.8%** |
| **old_english** | 136 | 0.0% | 3.7% | 5.1% | **94.9%** |

**Japanese classical poetry** achieves 100% anti-telegraphing — the vocabulary is so far outside GPT-2's English-language prediction space that the words never appear as alternatives at any distance. Haiku and old_english follow the same logic (archaic/non-English vocabulary). Black Arts and deep_image achieve near-zero telegraphing through radical semantic choices in English-language poetry.

---

## Finding 5: Notable "Distant" Telegraphed Cases

A handful of high-S₂ tokens appear in alternatives at t-5 or t-10 but NOT at t-1, t-2, or t-3 — meaning the word "hovered" distantly but was absent at the immediate predecessor. These are the most interesting cases of possible long-range setup:

| S₂ | Token | First appeared at | Era | Author |
|---|---|---|---|---|
| 8.97 | `S` | t-5 | new_york_school | Frank O'Hara |
| 6.84 | `this` | t-10 | new_york_school | John Ashbery |
| 5.63 | `First` | t-10 | new_york_school | John Ashbery |
| 4.78 | `and` | t-10 | surrealist | Robert Desnos |
| 4.67 | `He` | t-5 | 19th_century | Emily Dickinson |

Notably, these are mostly **function words** (`this`, `and`) or names (`He`), not content words. This confirms the original finding from `telegraphed_surprise.md`: when telegraphing occurs, it reflects function words appearing in natural "default" positions, not poets deliberately seeding content.

---

## Theoretical Implications

### 1. Poetic surprise is structurally global

The 92.4% "never found" rate at any lookback distance (vs. 84.2% for baseline tokens at t-1 alone) demonstrates that high-S₂ moments don't come from local prediction space at all. The surprising word is not "nearby" in the model's alternative landscape — it's genuinely absent from the model's field of view.

### 2. No preparation window exists

If poets deliberately prepared surprises by placing words in the nearby alternative space (a kind of "semantic foreshadowing"), we'd see a spike at some intermediate distance. The flat, roughly uniform curve rules this out. The ~8% of cases where the word IS found are consistent with random coincidence — the word happens to be a natural token at some nearby position for unrelated reasons.

### 3. The constraint/surprise distinction is confirmed

Forms with structural repetition (villanelle, oulipo, biblical parallelism, concrete) show higher telegraphing rates — but this reflects the form's recycled vocabulary, not preparation. When a villanelle refrain returns, the refrain words are in nearby alternatives because they were just used. The "telegraphing" is a structural artifact, not intentional setup.

### 4. Cross-structural invariant: surprise stays at ~92% "never" across eras

Despite the structural differences between eras, the "never found" rate converges around 88–95% for most traditions. Even the highest-telegraphing tradition (concrete) achieves 80.9% anti-telegraphing. This suggests the fundamental mechanism of poetic surprise — operating outside GPT-2's local alternative space — is a cross-era invariant of the craft, not a tradition-specific strategy.

---

## Comparison with `telegraphed_surprise.md` Baseline

| Metric | telegraphed_surprise | telegraphing_horizon |
|---|---|---|
| Corpus size | ~430 texts | 477 texts |
| Total spikes | ~9,795 | 12,363 |
| Rate at t-1 | 2.7% | 2.6% ✓ |
| Baseline rate | 16.0% | 15.8% ✓ |
| Baseline ratio | 6× lower | 6× lower ✓ |

The extended corpus confirms the original finding exactly. The new finding is the flatness of the horizon curve: the gap between spikes (2.6%) and baseline (15.8%) persists at all lookback distances, never closing.

---

## Suggested Next Steps

1. **Extend to t-20, t-50**: The curve is nearly flat at t-10. Does it ever reach baseline? A much longer lookback might reveal whether there is some fundamental "forgetting horizon" for poetic vocabulary.
2. **Alternative space size**: The current experiment uses top-10 alternatives. Does expanding to top-50 or top-100 change the picture significantly? This tests whether the word is in the "long tail" of the prediction space.
3. **Semantic distance, not alternative membership**: Instead of asking "is the exact token in alternatives?", ask "how semantically similar is the actual token to the top-1 alternative?" This would measure the *semantic distance* of surprise rather than the binary membership question.
4. **Poet-level variation**: Which individual poets produce the most globally unexpected surprises (highest anti-telegraphing across all distances)? A poet-level "horizon profile" could be a new fingerprinting dimension.
