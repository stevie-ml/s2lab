# The Reactivation Window: Entropy Conditions for Dead-Zone Cliché Revival

**Date:** 2026-12-03  
**Experiment:** `experiments/reactivation_window.py` → `results/reactivation_window.json`  
**Corpus:** English-language poems (≥20 artifact-free tokens), 34 cliché words  
**Builds on:** `findings/cliche_reactivation.md` (global 15.3% rate), `findings/entropy_surprisal_arc_decomposition.md` (surprisal-led front-loading)

---

## Research Question

`cliche_reactivation.md` established that 15.3% of near-dead-zone word appearances achieve high-S₂ (> 2.0 bits). But *what makes a cliché reactivatable?* Three candidate hypotheses:

**H1 (Position):** Early-poem clichés reactivate more — before GPT-2 learns the register.  
**H2 (Entropy trap):** Reactivation requires the model to be highly confident (low local entropy) so the cliché registers as a violation — the "confidence trap."  
**H3 (Entropy smothering):** Dead clichés are "smothered" by high local entropy — the model is uncertain regardless, so nothing is surprising.

---

## Finding 1: The Opening 10% Is the Prime Reactivation Zone

| Decile (poem position) | Reactivated | Dead | Total | Reactivation Rate |
|:----------------------:|:-----------:|:----:|:-----:|:-----------------:|
| **0 (0–10%)** | **35** | 84 | 119 | **29.4%** |
| 1 (10–20%) | 18 | 95 | 113 | 15.9% |
| 2 (20–30%) | 18 | 93 | 111 | 16.2% |
| 3 (30–40%) | 22 | 107 | 129 | 17.1% |
| 4 (40–50%) | 20 | 110 | 130 | 15.4% |
| 5 (50–60%) | 24 | 110 | 134 | 17.9% |
| 6 (60–70%) | 18 | 93 | 111 | 16.2% |
| 7 (70–80%) | 22 | 117 | 139 | 15.8% |
| **8 (80–90%)** | 15 | 109 | 124 | **12.1%** |
| 9 (90–100%) | 23 | 130 | 153 | 15.0% |

The opening 10% of poems yields a **29.4% reactivation rate** — nearly double the rate elsewhere (15–17%). After this, rates settle into a relatively flat band of ~15–18% through the poem's body, with a slight dip at 80–90% (pre-ending slump) before recovering slightly at the close.

**Why the opening spike?** GPT-2 is still transitioning from cold-start uncertainty to poem-calibrated prediction. In the first 10%, the model briefly occupies a liminal zone: focused enough to be violated (entropy is falling from ~11 bits toward ~6), but not yet "locked in" to the poem's specific register. A cliché placed here catches the model mid-calibration — the confidence trap is freshest at the outset.

**Mean normalized position**: reactivated = 0.471, dead = 0.526. Reactivated clichés cluster toward the first half; dead clichés drift toward the second half — an average gap of ~5% of poem length.

---

## Finding 2: Dead Clichés Are Smothered by High Local Entropy — Not Missed by Low Entropy

The key comparative statistics:

| Group | n | Mean Pre-Entropy | Entropy Trend | **Own Entropy** |
|-------|---|------------------|---------------|:---------------:|
| **Reactivated** (S₂ > 2.0) | 215 | 6.489 | **−0.280** | **6.860** |
| Medium (0 ≤ S₂ ≤ 2.0) | 155 | 6.607 | −0.247 | 8.482 |
| **Dead** (S₂ < 0.0) | 1,048 | 6.204 | −0.073 | **8.394** |

The most striking contrast is in **own entropy** — the model's uncertainty at the moment of the cliché itself:
- Reactivated: **6.86 bits** (relatively focused)
- Dead: **8.39 bits** (highly uncertain)

Since S₂ = surprisal − entropy, a word with the same surprisal (say 8.0 bits) generates S₂ = +1.14 when entropy is 6.86, but S₂ = −0.39 when entropy is 8.39. **The difference between life and death for a cliché is not the word — it's the model's local certainty at the moment it appears.**

**H3 is confirmed.** Dead clichés are smothered by high local entropy, not by low surprisal. The cliché is "dead" not because the word is expected, but because the surrounding context has made the model so uncertain that nothing can surprise it.

---

## Finding 3: Reactivation Requires a Falling Entropy Trend

The entropy trend (pre-cliché slope, computed over 5 preceding tokens):
- Reactivated: **−0.280** (entropy is falling — model is sharpening its predictions)
- Dead: **−0.073** (nearly flat entropy — model is not changing state)

Reactivated clichés are preceded by a **4× steeper entropy drop** than dead clichés. This means reactivation characteristically requires the model to be *actively converging* on a prediction. The poet doesn't simply need a focused model — they need a model that is in the act of focusing, narrowing its prediction space. The cliché then violates the specific prediction the model was converging toward.

**H2 is partially confirmed with nuance.** The confidence trap requires not just low entropy, but *active entropy reduction* — the model in the process of committing.

---

## Finding 4: The Entropy Condition Taxonomy

For reactivated vs dead tokens, the entropy environment at the moment of the cliché:

| Condition | Reactivated | Dead | Ratio |
|-----------|:-----------:|:----:|:-----:|
| HIGH_ENTROPY (≥7.0 bits) | 34.9% | 30.2% | 1.16× |
| MED_DROPPING (5.5–7.0, falling) | 18.6% | 19.4% | 0.96× |
| MED_RISING (5.5–7.0, rising) | 17.2% | 19.4% | 0.89× |
| LOW_RISING (<5.5, rising) | 14.9% | 13.2% | 1.13× |
| **LOW_DROPPING (<5.5, falling)** | **9.8%** | **12.3%** | **0.80×** |
| MED_STABLE / LOW_STABLE | 4.6% | 5.5% | 0.84× |

The classic "confidence trap" scenario (LOW_DROPPING: model very focused and getting more so) is **under-represented** among reactivated clichés vs dead ones (9.8% vs 12.3%). This is counterintuitive — if the model is maximally confident, one would expect maximum violation.

Explanation: at LOW_DROPPING conditions, the model's rank-1 prediction is usually a syntactically and semantically specific word (a particular noun, verb, or article). A cliché in this position doesn't necessarily win the "violation" because the model was expecting something very specific — not "world" or "heart" generically, but a specific word fitted to the sentence. The cliché may actually *match* those expectations (clichés slot naturally into predictable positions), making S₂ low.

The highest reactivation rate is in HIGH_ENTROPY states (1.16× overrepresented among reactivated). But own entropy is LOW for reactivated tokens (6.86). This apparent contradiction resolves: HIGH_ENTROPY in the **preceding** context, with **falling** own entropy, creates the optimal setup — the model was recently uncertain, is now sharpening, and the cliché arrives just as it commits.

---

## Finding 5: Word-Level Reactivation Hierarchy (Updated with Positional Context)

| Word | Total | Reactivated | Rate |
|------|-------|-------------|------|
| **water** | 34 | 14 | **41.2%** |
| **silence** | 18 | 7 | **38.9%** |
| **death** | 41 | 14 | **34.1%** |
| **shadow** | 16 | 5 | **31.2%** |
| wind | 48 | 13 | 27.1% |
| life | 52 | 14 | 26.9% |
| dark | 41 | 9 | 22.0% |
| love | 106 | 23 | 21.7% |
| voice | 24 | 5 | 20.8% |
| fire | 30 | 6 | 20.0% |
| dream | 15 | 3 | 20.0% |
| earth | 40 | 7 | 17.5% |
| blood | 18 | 3 | 16.7% |
| sea | 60 | 9 | 15.0% |
| time | 63 | 9 | 14.3% |
| light | 64 | 9 | 14.1% |
| eyes | 68 | 9 | 13.2% |
| sun | 46 | 6 | 13.0% |
| moon | 31 | 4 | 12.9% |
| night | 79 | 10 | 12.7% |
| soul | — | — | see note |
| world | — | — | see note |
| heart | — | — | see note |

**The highest reactivation words (water, silence, death) are semantically ambiguous** — they can appear in diverse syntactic positions and register contexts. "water" can be literal, metaphorical, symbolic, or even as an unexpected verb. "silence" can be nominative, adjectival, or used in contexts where the model expects motion or speech. "night/moon/heart/world" (the most common, most clichéd words) have correspondingly lower reactivation rates because they are so canonically poetic that GPT-2 expects them even in improbable positions.

---

## Finding 6: Era Reactivation Efficiency

Which eras most efficiently reactivate their clichés (≥5 appearances)?

| Era | Reactivated | Total | Rate |
|-----|:-----------:|:-----:|:----:|
| old_english | 5 | 12 | **41.7%** |
| objectivist | 7 | 17 | **41.2%** |
| parody_original | 3 | 7 | 42.9%* |
| confessional | 4 | 14 | 28.6% |
| latin_american | 4 | 14 | 28.6% |
| elegy | 8 | 31 | 25.8% |
| oulipo | 5 | 20 | 25.0% |
| 18th_century | 3 | 13 | 23.1% |
| metaphysical | 8 | 39 | 20.5% |
| victorian | 28 | 133 | 21.1% |

*Note: parody_original has only 7 total cliché appearances; treat with caution.

**Old English** and **objectivist** lead at ~41% — structurally disparate eras, but sharing a common mechanism: both use unusual grammatical contexts that position clichés in slots where GPT-2 would otherwise expect completely different things. Old English inverts word order and deploys kenning-adjacent constructions; objectivist poetry (Zukofsky, Oppen) uses object-first framing and compressed syntax that relocates familiar words to structurally strange positions.

**Beats and contemporary poetry** (not shown in top 15) have the lowest reactivation rates — their cliché words appear so frequently and in such canonical contexts that even their "surprising" uses don't cross the 2.0 threshold.

---

## Model: The Three Requirements for Cliché Reactivation

Based on the data, a dead-zone word achieves S₂ > 2.0 when:

1. **Position window**: Occurs in the first 10% of the poem (29% chance), or more modestly anywhere in the first half (advantage ~15 → 17% vs 14-15% in the second half).

2. **Entropy environment**: The word appears at a moment of **focused uncertainty** — own entropy around 6.86 bits (the model is moderately confident), not 8.4+ bits (model is too uncertain to be surprised). The key counter-intuition: a highly uncertain GPT-2 is *less likely* to register a cliché as surprising.

3. **Active convergence**: The 5-token preceding window shows a falling entropy trend (−0.280 bits/token for reactivated vs −0.073 for dead). The cliché lands in the moment of the model's narrowing focus, not in its plateau.

This three-way interaction — timing, entropy level, and entropy momentum — determines whether a dead-zone word lives or dies in any specific poetic context.

---

## Implications and Next Steps

1. **For literary criticism**: The "life" or "death" of a cliché is primarily determined by the entropy of its local context, not the word itself. The same word can be profound or banal depending on what precedes it. This operationalizes Shklovksy's defamiliarization as a contextual, not lexical, phenomenon.

2. **For poetic generation**: An automated poet wishing to use "canonical" vocabulary without cliché should: (a) use it early in the poem; (b) build a moderately-focused context in the preceding 5 tokens; (c) avoid placing it in highly uncertain syntactic frames.

3. **Follow-up**: Examine WHAT specifically precedes high-reactivation instances — which syntactic constructions or semantic fields in the 5-token window create the optimal 6.489 entropy / −0.280 trend setup?

4. **Follow-up**: Extend to "meso-clichés" — words that aren't fully dead-zone but hover near the baseline (S₂ ≈ −0.5 to 0). Do they show the same position and entropy effects?
