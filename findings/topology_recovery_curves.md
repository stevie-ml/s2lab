# Topology Recovery Curves: The Aftershock of Poetic Surprise
**Date:** 2026-12-13  
**Experiment:** `experiments/topology_recovery_curves.py`  
**Corpus:** 431 texts, 72,376 tokens  
**Builds on:** `bifurcation_topology.md`, `entropy_after_surprise_liberation_vs_anchoring.md`

---

## Question

After a high-S₂ event classified by bifurcation topology, how does the model's entropy evolve across the **next 10 tokens**? Previous work (entropy_after_surprise) only looked at t+1. The bifurcation topology work (Dec 12) classified surprise types. This experiment combines them: **does each topology leave a distinctive "wake" shape in the model's subsequent uncertainty?**

Baseline mean entropy: **5.888 bits** (σ = 3.024).

---

## Recovery Curves by Topology (mean entropy delta from baseline)

| Lag | Ambush (n=1,000) | Binary Fork (n=1,847) | Semantic Fog (n=9,655) | Mixed (n=2,399) |
|-----|---:|---:|---:|---:|
| **At event** | 1.86 bits | 4.24 bits | 8.34 bits | 5.73 bits |
| **t+1** | +0.21 | +0.23 | +0.20 | +0.08 |
| **t+2** | +0.25 | **+0.55** | **+0.89** | **+0.66** |
| **t+3** | +0.33 | +0.32 | **+0.98** | +0.64 |
| **t+4** | +0.21 | +0.44 | +0.87 | +0.55 |
| **t+5** | +0.18 | +0.45 | +0.89 | +0.50 |
| **t+6** | +0.29 | +0.42 | +0.84 | +0.57 |
| **t+7** | +0.18 | +0.38 | +0.88 | +0.61 |
| **t+8** | +0.28 | +0.43 | +0.82 | +0.49 |
| **t+9** | +0.35 | +0.41 | +0.84 | +0.58 |
| **t+10** | +0.21 | +0.35 | +0.78 | +0.54 |
| **Mean Δ (t+1–10)** | **+0.25** | **+0.41** | **+0.86** | **+0.56** |

Recall the event-time S₂ hierarchy: Ambush > Binary Fork > Mixed > Fog.  
The aftermath hierarchy is **reversed**: Fog > Mixed > Binary Fork > Ambush.

---

## Finding 1: The Quietest Surprises Leave the Longest Wakes

The topology with the *lowest* average S₂ (Semantic Fog, 4.36 bits) creates the *largest* downstream entropy elevation: **+0.86 bits over 10 tokens**, more than three times Ambush's +0.25.

**Why?** An Ambush reverses a *confident* prediction — the model was locked onto one option and the poet chose something else. But the reversed expectation usually lands within a recognizable semantic field, so the model quickly re-establishes a frame. The aftermath of an ambush is liberated but legible.

A Fog surprise, by contrast, escapes from *already* open territory. The model couldn't focus before the surprise; after it, the unfocused probability mass doesn't reconverge. The poet has not just deviated — they have deepened the indeterminacy. The fog spreads.

---

## Finding 2: The t+1 Plateau and t+2 Surge Pattern

All topologies except Ambush show a characteristic **delayed surge**: a modest lift at t+1, then a larger spike at t+2 that holds for 10+ tokens.

| Topology | t+1 delta | t+2 delta | t+2/t+1 ratio |
|---|---:|---:|---:|
| Ambush | +0.21 | +0.25 | 1.2× |
| Binary Fork | +0.23 | **+0.55** | **2.4×** |
| Semantic Fog | +0.20 | **+0.89** | **4.6×** |
| Mixed | +0.08 | **+0.66** | **8.3×** |

Interpretation: **t+1 is syntactic, t+2 is semantic.** The token immediately following a surprise must still be grammatically continuous (a verb cannot usually follow another verb without connecting syntax) — syntactic constraints briefly mask the information-theoretic disruption. By t+2 the full semantic consequence unfolds: the model no longer has the frame it expected, and entropy surges.

The Ambush exception confirms this: low-entropy ambushes reverse a confident prediction but keep the syntactic context intact. The reframe is local.

---

## Finding 3: No Half-Life Within 10 Tokens

None of the four topologies shows decay to 50% of their initial delta within the 10-token window. All effects persist at approximately full strength:

| Topology | Initial delta (t+1) | Final delta (t+10) | Persistence |
|---|---:|---:|---:|
| Ambush | +0.21 | +0.21 | 100% |
| Binary Fork | +0.23 | +0.35 | >100% (grows) |
| Semantic Fog | +0.20 | +0.78 | >100% (grows) |
| Mixed | +0.08 | +0.54 | >100% (grows) |

**Poetic surprise effects are not transient.** At 10 tokens (~2–3 words beyond the event), no recovery has begun. The implication is that individual high-S₂ moments don't just spike and return — they recalibrate the model's uncertainty state for the remainder of the local context.

---

## Finding 4: The Extreme Ambush Exception

Ambush surprises by magnitude:

| Magnitude | S₂ range | t+1 delta | t+2 delta | Character |
|---|---|---:|---:|---|
| Moderate | 1.5 – 4.0 | +0.29 | +0.01 | Quick liberation, quick decay |
| High | 4.0 – 8.0 | **+0.41** | +0.02 | Strong liberation, quick decay |
| Extreme | > 8.0 | **−0.08** | +0.74 | **Brief anchoring, then surge** |

Extreme Ambushes — the rarest and most dramatic reversals (S₂ > 8 when entropy < 3) — show a unique **t+1 entropy decrease** (−0.08 bits), dropping briefly *below* baseline, before the t+2 surge (+0.74). No other topology/magnitude combination does this.

This is the "hard stop" pattern: the most violent reversals of confident expectation briefly *close down* the prediction space — perhaps by landing in a semantically narrow position — before the full semantic consequence expands. Bishop's `badly` (S₂ = 20.6 in *One Art*, reversing `glass`) is an extreme ambush: the word is grammatically singular and semantically jolting, forcing a brief anchoring before the poem's full devastating geometry takes over.

---

## Hierarchy of Downstream Disruption

Ranked by mean entropy elevation (t+1 through t+10):

```
Semantic Fog (+0.86 bits)  ████████████████████████
Mixed        (+0.56 bits)  ████████████████
Binary Fork  (+0.41 bits)  ████████████
Ambush       (+0.25 bits)  ███████
```

The inverse of the S₂ hierarchy: **the tokens that look least surprising by S₂ cause the most sustained downstream disruption.**

---

## Implications for Poetic Form

1. **Information accumulation over discretion**: High-fog poetry (Language poetry, late O'Hara) may accumulate a persistent high-entropy field across the whole poem — each surprise deepening rather than resolving ambiguity.

2. **Ambush as precision instrument**: The ambush topology (rare, high-S₂, low-impact wake) is a *surgical* device — maximum local deviation, minimum diffusion. It is the tool of poets who want to shock *and then* control.

3. **Fog poetry self-compounds**: Because fog surprises don't return to baseline, a poem that uses fog surprise repeatedly may enter an ever-escalating entropy state — a kind of information-theoretic destabilization that formal poetry avoids and experimental poetry courts.

---

## Suggested Next Steps

1. **Per-poet topology profiles**: Which poets favor which topology? Does Dickinson's compression correlate with Ambush? Does O'Hara's surface ease correlate with Fog?
2. **Recovery curves per poem position**: Do late-poem surprises have different recovery profiles than early-poem surprises?
3. **Extreme ambush catalog**: Collect all extreme ambush events (n ≈ 50?) and characterize the semantic fields they land in. Are they a consistent grammatical class?
4. **Fog accumulation gradient**: For poems with many fog surprises, does the cumulative entropy signal drift upward over the poem's length?
