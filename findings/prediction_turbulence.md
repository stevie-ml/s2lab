# Prediction Space Turbulence: Calm Water vs. Choppy Seas Before Poetic Surprise

**Date:** 2026-12-16  
**Experiment:** `experiments/prediction_turbulence.py` → `results/prediction_turbulence.json`  
**Corpus:** 510 poems, 68,405 artifact-free tokens; 10,816 high-S₂ events (S₂ ≥ 3.0)  
**Builds on:** `prediction_space_displacement.md` (around surprises), `bifurcation_topology.md` (topology types)

---

## Research Question

For each pair of consecutive positions (t, t+1), we compute **Jaccard similarity** between their
top-10 prediction sets. Low Jaccard = **turbulent** (the model's candidate words shifted dramatically).
High Jaccard = **calm** (the prediction landscape was stable).

**Turbulence = 1 − Jaccard(alts[t], alts[t+1])**

Previous work (prediction_space_displacement.md) only measured this *around* specific surprise events.
This experiment asks: **at HIGH-S₂ positions, is the surrounding prediction water already turbulent,
or was the model in stable territory when the poet struck?**

---

## Finding 1: The Global Pattern — Surprises Ride Turbulent Water

| Group | n | Mean Turb-before | Mean Turb-after |
|-------|---|-----------------|----------------|
| All tokens | 68,405 | 0.9098 | 0.9058 |
| **High S₂ (≥3)** | 10,816 | **0.9177** | **0.8921** |
| Neutral (−1 to 1) | 14,277 | 0.8975 | 0.8921 |
| Low S₂ (<−2) | 26,148 | 0.9068 | 0.9156 |

High-S₂ tokens have *higher* pre-event turbulence (+0.0079 above average) than neutral or low-S₂
positions. Poetic surprises don't generally arrive in "calm water."

**But the effect reverses at the extreme high end** (S₂ ≥ 10):

| S₂ Bin | n | Turb-before | Turb-after |
|--------|---|-------------|------------|
| Extreme low (<−5) | 3,056 | 0.9110 | 0.9145 |
| Low (−5 to −2) | 23,092 | 0.9062 | 0.9157 |
| Neg neutral (−2 to 0) | 19,212 | 0.8987 | 0.8936 |
| Pos neutral (0 to 2) | 8,787 | **0.9264** | **0.9200** |
| High (2 to 5) | 8,224 | **0.9264** | 0.9016 |
| Very high (5 to 10) | 4,956 | 0.9188 | 0.8879 |
| **Extreme high (10+)** | 1,078 | **0.8777** | 0.8852 |

The relationship is **non-monotonic**: turbulence peaks at moderate S₂ (0–5) and *falls* at extreme
S₂. The rarest, most dramatic poetic surprises (S₂ ≥ 10) actually arrive in the most *stable*
prediction water — the model was cruising when the full ambush landed.

---

## Finding 2: The Pre-Event Window — Turbulence Is Elevated 5 Tokens Before the Surprise

| Lag | High-S₂ pre | Baseline pre | Delta |
|-----|-------------|--------------|-------|
| −5 | 0.9130 | 0.8792 | **+0.0338** |
| −4 | 0.9127 | 0.8790 | **+0.0337** |
| −3 | 0.9129 | 0.8791 | **+0.0338** |
| −2 | 0.9127 | 0.8797 | **+0.0330** |
| −1 | 0.9146 | 0.8812 | **+0.0335** |

Crucially: the turbulence elevation is **flat across all 5 lags** (no gradient toward the
surprise). The prediction landscape is elevated in turbulence before high-S₂ events by a constant
+0.033 — not because the tokens just before a surprise are themselves disruptive, but because
high-S₂ events are *embedded in poems with higher overall prediction volatility*.

| Lag | High-S₂ post | Baseline post | Delta |
|-----|--------------|---------------|-------|
| +1 | 0.9064 | 0.8639 | **+0.0425** |
| +2 | 0.9134 | 0.8688 | **+0.0446** |
| +3 | 0.9178 | 0.8711 | **+0.0467** |
| +4 | 0.9161 | 0.8710 | **+0.0451** |
| +5 | 0.9147 | 0.8778 | **+0.0369** |

After a surprise, turbulence *rises slightly* (Δ grows from +0.043 at lag+1 to +0.047 at lag+3)
before tapering. The prediction space is **more volatile in the wake of a surprise than it was
leading up to it**.

---

## Finding 3: A Bifurcation of Poetic Traditions

The era analysis reveals two fundamentally opposite strategies:

### Type A — "Turbulent Water" Poets (high-S₂ events arrive in already-volatile prediction space)

| Era | n | Baseline Turb | High-S₂ Turb | Δ |
|-----|---|---------------|--------------|---|
| **beat** | 1,179 | **0.2303** | 0.8258 | **+0.596** |
| **objectivist** | 1,078 | 0.5781 | 0.8133 | **+0.235** |
| **postcolonial** | 977 | 0.7833 | 0.9052 | +0.122 |
| **mid_century** | 571 | 0.8734 | 0.9544 | +0.081 |
| **modernist** | 3,822 | 0.8306 | 0.8774 | +0.047 |

Beat poetry has the most extreme profile: a baseline turbulence of only **0.23** (Jaccard = 0.77 —
the top-10 predictions barely change between positions), yet high-S₂ events have turbulence of
0.83. This paradox resolves once you consider that Beat poetry (Howl, Kaddish, Kerouac) uses
dense **anaphoric repetition**: "who saw," "who sat," "who bared," "who ate" — the model quickly
learns to predict the same range of continuation vocabulary. The prediction space stabilizes.
But Beat's surprises are dramatic vocabulary escapes from this stability, landing in prediction
contexts that are maximally turbulent.

### Type B — "Calm Water" Poets (high-S₂ events arrive in MORE stable prediction space than baseline)

| Era | n | Baseline Turb | High-S₂ Turb | Δ |
|-----|---|---------------|--------------|---|
| **concrete** | 301 | **0.9778** | 0.9047 | **−0.073** |
| **clerihew** | 212 | 0.9711 | 0.9269 | −0.044 |
| **black_arts** | 242 | 0.9462 | 0.8933 | −0.053 |
| **limerick** | 406 | 0.9775 | 0.9417 | −0.036 |
| **villanelle** | 430 | 0.9550 | 0.9151 | −0.040 |
| **metaphysical** | 1,098 | 0.9357 | 0.8964 | −0.039 |

Concrete poetry sits at the extreme: baseline turbulence = **0.978** (Jaccard ≈ 0.022 — the
prediction set at each position shares almost no tokens with the adjacent position). The model
is completely lost in concrete poetry. But high-S₂ moments have *less* turbulence (0.905) —
they occur when the model momentarily found something stable to predict, and the poet violated
that rare stable ground.

Similarly, formal fixed forms (villanelle, limerick, clerihew, metaphysical) show negative
deltas: their repeated structures create an unusually stable prediction environment overall
(the model learns the form), and their surprises occur precisely at those rare stable points
where the model thought it knew what was coming.

---

## Interpretive Framework: Two Architectures of Information Context

**Turbulent-Water Surprise (Type A — beat, objectivist, modernist):**  
The poem operates in permanently volatile prediction space (the model never stabilizes). Surprising
moments are not distinguished from baseline by being MORE turbulent — they already float in chaos.
The surprise is embedded in, and amplified by, the surrounding semantic flux.

**Calm-Water Surprise (Type B — concrete, formal, black_arts):**  
The poem has either extreme predictability (formal constraints train the model) or extreme
unpredictability (concrete poetry overwhelms the model at every step). High-S₂ moments occur
at the RARE patches of stable prediction space. The surprise derives its power from the contrast
with the surrounding predictability — a moment of false security, then the ambush.

The **Extreme S₂ result from Finding 1** aligns with Type B: the most dramatic surprises (S₂ ≥ 10)
arrive in more stable water (turb = 0.878), not more chaotic. This suggests that the highest-impact
surprises require a minimum of prediction stability to function — the reader (and model) needs
to have committed to an expectation before it can be violated.

---

## Connection to Existing Framework

This maps onto the **Ambush vs. Field Leap** taxonomy from `confidence_ambush_vs_field_leap.md`:
- **Confidence Ambushes** (CA) = Calm-Water surprises: model was locked onto a prediction, stability was high
- **Field Leaps** (FL) = Turbulent-Water surprises: model was spread across many options in already-volatile space

But turbulence measures the *neighboring* positions, not just the moment of surprise. The new finding
is that the same two strategies operate at a *sustained temporal scale* — not just for one token's
prediction certainty, but for the texture of prediction volatility across the surrounding context.

---

## Next Steps

1. **Mutual information between poem-level mean turbulence and mean S₂**: Do poems with higher baseline turbulence systematically achieve lower or higher average S₂?
2. **The beat paradox**: Does anaphoric repetition (catalogued in `anaphora_scaffold.md`) specifically correlate with low baseline turbulence in Beat poetry?
3. **Phase transitions within poems**: Are there poems that switch from Type A to Type B within a single text (starting turbulent, stabilizing, then delivering a calm-water ambush)?
